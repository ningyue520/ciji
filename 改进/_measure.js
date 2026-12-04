/* 通用：在真视口里跑一段 JS，把返回值打出来（做版式取证用）
   用法：node _measure.js <url> <宽> <高> [setup.js] [measure.js] [waitMs]
   setup.js 在页面加载后先跑一次；返回字符串 'reload' 就重载再等。
   measure.js 的返回值（对象/数组）会 JSON 打印。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = process.argv[2];
const W = parseInt(process.argv[3] || '360', 10);
const H = parseInt(process.argv[4] || '740', 10);
const SETUP = process.argv[5] && process.argv[5] !== '-' ? fs.readFileSync(process.argv[5], 'utf8') : '';
const MEAS = process.argv[6] && process.argv[6] !== '-' ? fs.readFileSync(process.argv[6], 'utf8') : '1';
const WAIT = parseInt(process.argv[7] || '1200', 10);
const PORT = 9600 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_ms_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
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
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(WAIT);

  if (SETUP) {
    const r = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true, awaitPromise: true });
    const v = r && r.result && r.result.value;
    console.log('setup:', JSON.stringify(v));
    if (v === 'reload') { await send('Page.reload', {}); await sleep(WAIT + 600); }
    else await sleep(400);
  }
  const r2 = await send('Runtime.evaluate', { expression: MEAS, returnByValue: true, awaitPromise: true });
  console.log(JSON.stringify(r2 && r2.result && (r2.result.value !== undefined ? r2.result.value : r2.result.description), null, 1));
  if (logs.length) console.log(logs.slice(0, 6).join('\n'));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
