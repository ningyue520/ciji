/* 通用无头截图：node _shot.js <html绝对路径> <宽> <高> <输出png> [dpr] [full]
   full=1 时整页（captureBeyondViewport），否则只截视口。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const W = parseInt(process.argv[3] || '1820', 10);
const H = parseInt(process.argv[4] || '1000', 10);
const OUT = process.argv[5] || '_shot.png';
const DPR = parseInt(process.argv[6] || '2', 10);
const FULL = process.argv[7] === 'full';
const CLIP = process.argv[8] || '';   /* "x,y,w,h" 只截这一块 */
const PORT = 9470 + Math.floor(Math.random() * 20);

const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const url = 'file:///' + FILE.replace(/\\/g, '/');
  const udd = path.join(os.tmpdir(), 'edge_shot_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=' + DPR,
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + H, url
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(220);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id); pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
    }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: DPR, mobile: false });
  await sleep(1400);

  const met = await send('Runtime.evaluate', {
    expression: 'JSON.stringify({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight})',
    returnByValue: true
  });
  console.log('文档尺寸', met.result.value);

  const cap = { format: 'png', captureBeyondViewport: FULL };
  if (CLIP) {
    let cx, cy, cw, ch;
    if (CLIP.indexOf('@') === 0) {
      /* @sel:index —— 按元素定位，避免手算坐标 */
      const s2 = CLIP.slice(1).split(':');
      const sel = s2[0], idx = parseInt(s2[1] || '0', 10);
      const r = await send('Runtime.evaluate', {
        expression: 'JSON.stringify((function(){var e=document.querySelectorAll(' + JSON.stringify(sel) + ')[' + idx + '];if(!e)return null;var b=e.getBoundingClientRect();return {x:b.left,y:b.top,w:b.width,h:b.height};})())',
        returnByValue: true
      });
      const box = JSON.parse(r.result.value);
      if (!box) { console.error('找不到元素', CLIP); process.exit(1); }
      cx = box.x; cy = box.y; cw = box.w; ch = box.h;
      console.log('元素位置', JSON.stringify(box));
    } else {
      const a = CLIP.split(',').map(Number);
      cx = a[0]; cy = a[1]; cw = a[2]; ch = a[3];
    }
    cap.clip = { x: cx, y: cy, width: cw, height: ch, scale: 1 };
    cap.captureBeyondViewport = false;
  }
  const s = await send('Page.captureScreenshot', cap);
  const p = path.join(__dirname, OUT);
  fs.writeFileSync(p, Buffer.from(s.data, 'base64'));
  console.log('已存', p, fs.statSync(p).size, 'bytes');
  ws.close(); proc.kill();
  process.exit(0);
})();
