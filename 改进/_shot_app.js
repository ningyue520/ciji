/* 试验页（真实首页 + 开屏）截图 / 取证
   用法：node _shot_app.js <url> <宽> <高> <out.png> <等待ms> [scale] [附加JS]
   点掉「轻触屏幕」，等 waitMs，然后截屏；附加 JS 的返回值会打印出来。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = process.argv[2];
const W = parseInt(process.argv[3] || '360', 10);
const H = parseInt(process.argv[4] || '740', 10);
const OUT = path.resolve(process.argv[5] || '_app.png');
const WAIT = parseInt(process.argv[6] || '4200', 10);
const SCALE = parseFloat(process.argv[7] || '2');
const EXTRA = process.argv[8] || '';
const PRE = process.argv[9] || '';
const FREEZE = parseInt(process.argv[10] || '-1', 10);
const PORT = 9600 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_app_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400),
    TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(250);
  }
  if (!list || !list.some(t => t.type === 'page')) {
    console.error('无法连接 CDP'); try { proc.kill(); } catch (e) {}
    process.exit(1);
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
    if (dd.method === 'Runtime.consoleAPICalled' && dd.params.type === 'error') {
      logs.push('CONSOLE: ' + dd.params.args.map(a => a.value || a.description).join(' '));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: SCALE, mobile: true });
  await sleep(1600);

  try {
    const r = await send('Runtime.evaluate', {
      expression: `(function(){var t=document.getElementById('tapStart'); if(t) t.click(); return 'tap';})()`,
      returnByValue: true
    });
    console.log('tap:', JSON.stringify(r && r.result && r.result.value));
  } catch (e) { console.log('tap 失败:', e.message); }

  if (PRE) {
    try {
      await send('Runtime.evaluate', { expression: PRE, returnByValue: true });
      console.log('pre ok');
    } catch (e) { console.log('pre 失败:', e.message); }
  }
  await sleep(WAIT);

  if (FREEZE >= 0) {
    try {
      await send('Runtime.evaluate', { expression: "document.getAnimations().forEach(function(a){try{a.pause();a.currentTime=" + FREEZE + ";}catch(e){}})", returnByValue: true });
      await sleep(180);
    } catch (e) { console.log('freeze 失败:', e.message); }
  }
  if (EXTRA) {
    try {
      const r = await send('Runtime.evaluate', { expression: EXTRA, returnByValue: true, awaitPromise: true });
      console.log('probe:', JSON.stringify(r && r.result && r.result.value, null, 1));
    } catch (e) { console.log('probe 失败:', e.message); }
  }
  if (logs.length) console.log(logs.slice(0, 8).join('\n'));

  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT);

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
