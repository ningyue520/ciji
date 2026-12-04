/* 开屏隔离渲染截图（不依赖 demo 按钮，靠自动播放）
   用法：node _shot_splash.js <url> <宽> <高> <out.png> <毫秒> [scale]
   会捕获 JS 异常并输出，便于确认集成后不崩 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = process.argv[2];
const W = parseInt(process.argv[3] || '360', 10);
const H = parseInt(process.argv[4] || '740', 10);
const OUT = path.resolve(process.argv[5] || '_splash.png');
const MS = parseInt(process.argv[6] || '900', 10);
const SCALE = parseFloat(process.argv[7] || '2');
const PORT = 9600 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_sp_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list || !list.some(t => t.type === 'page')) {
    console.error('无法连接 CDP'); try { proc.kill(); } catch (e) {} process.exit(1);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const logs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      logs.push('EXC: ' + ((d.exception && d.exception.description) || d.text));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: SCALE, mobile: true });
  await sleep(1800);   // 等自动播放跑起来（GLUE 在 DCL+30ms 触发）

  const expr = `(async()=>{
    var sp=document.getElementById('wnSplash');
    if(sp) sp.style.display='';
    var ink=document.getElementById('scrInk'), tech=document.getElementById('scrTech');
    var anims=document.getAnimations();
    anims.forEach(a=>{ try{ a.pause(); a.currentTime=${MS}; }catch(e){} });
    await new Promise(r=>setTimeout(r,160));
    function cls(el){return el?(el.className||''):'(null)';}
    return {animLen:anims.length,
      inkOn:ink?ink.classList.contains('on'):false,
      techOn:tech?tech.classList.contains('on'):false,
      inkPlay:ink?ink.classList.contains('play'):false,
      techPlay:tech?tech.classList.contains('play'):false,
      doorKids:(document.querySelector('.doorSvg')||{}).childElementCount||0,
      mechKids:(document.getElementById('mechSvg')||{}).childElementCount||0};
  })()`;
  try {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    console.log('eval:', JSON.stringify(r && r.result && r.result.value));
  } catch (e) { console.log('eval 失败:', e.message); }
  if (logs.length) console.log('JS异常:\n' + logs.join('\n')); else console.log('无JS异常');

  const clipEnv = (process.env.CLIP || '').split(',').map(Number);
  const shotOpts = { format: 'png', captureBeyondViewport: false };
  if (clipEnv.length === 4 && clipEnv.every(n => !isNaN(n))) {
    const s = parseFloat(process.env.CLIPSCALE || '6');
    shotOpts.clip = { x: clipEnv[0], y: clipEnv[1], width: clipEnv[2], height: clipEnv[3], scale: s };
  }
  const shot = await send('Page.captureScreenshot', shotOpts);
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT);
  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
