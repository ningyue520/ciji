/* 带注入的截图：node _shot_eval.js <html绝对路径> <宽> <高> <输出png> <dpr> <full|-> <选择器或-> <表达式文件>
   先等页面就绪，执行表达式文件里的 JS，再截图。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = [
  process.env.WN_BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  process.env.LOCALAPPDATA ? path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe') : '',
].find(p => p && fs.existsSync(p));
if (!EDGE) { console.error('找不到可用的 Edge/Chrome 浏览器'); process.exit(1); }
const FILE = process.argv[2];
const W = parseInt(process.argv[3] || '420', 10);
const H = parseInt(process.argv[4] || '900', 10);
const OUT = process.argv[5] || '_shot_eval.png';
const DPR = parseInt(process.argv[6] || '2', 10);
const FULL = process.argv[7] === 'full';
const CLIP = (process.argv[8] && process.argv[8] !== '-') ? process.argv[8] : '';
const EXPR_FILE = process.argv[9] || '';
const WAIT = parseInt(process.argv[10] || '2200', 10);
const PORT = 9510 + Math.floor(Math.random() * 30);

const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const url = 'file:///' + FILE.replace(/\\/g, '/');
  const udd = path.join(os.tmpdir(), 'edge_eval_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=' + DPR,
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + H, url
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 90; i++) {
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
  await sleep(WAIT);

  if (EXPR_FILE && fs.existsSync(EXPR_FILE)) {
    const code = fs.readFileSync(EXPR_FILE, 'utf8');
    const r = await send('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true });
    const out = r.exceptionDetails
      ? 'EXC ' + JSON.stringify(r.exceptionDetails.exception && r.exceptionDetails.exception.description || r.exceptionDetails.text)
      : JSON.stringify(r.result.value);
    console.log('注入结果', out);
    await sleep(700);
  }

  const cap = { format: 'png', captureBeyondViewport: FULL };
  if (CLIP) {
    let cx, cy, cw, ch;
    if (CLIP.indexOf('@') === 0) {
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
  if (OUT && OUT !== '-' && OUT !== 'none') {
    const s = await send('Page.captureScreenshot', cap);
    const p = path.isAbsolute(OUT) ? OUT : path.join(__dirname, OUT);
    fs.writeFileSync(p, Buffer.from(s.data, 'base64'));
    console.log('已存', p, fs.statSync(p).size, 'bytes');
  }
  ws.close(); proc.kill();
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
