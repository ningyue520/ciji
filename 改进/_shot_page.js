/* 通用页面截图 + 求值（2026-10-27）
   用法：node _shot_page.js <file:///... 或 http://...> <宽> <高> <out.png> ["JS表达式"] [scale]
   例：  node _shot_page.js "file:///D:/.../首页版式调节器.html" 1200 900 _reg.png "1"
   注：表达式返回值会打印出来；同时输出页面 console 与异常。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = process.argv[2];
const W = parseInt(process.argv[3] || '1180', 10);
const H = parseInt(process.argv[4] || '900', 10);
const OUT = path.resolve(process.argv[5] || '_shot_page.png');
const EXPR = process.argv[6] || '1';
const SCALE = parseFloat(process.argv[7] || '2');
const PORT = 9433 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_shot_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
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
  let seq = 0; const pend = new Map();
  const logs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.consoleAPICalled') logs.push('console: ' + dd.params.args.map(a => a.value).join(' '));
    if (dd.method === 'Runtime.exceptionThrown') logs.push('EXC: ' + ((dd.params.exceptionDetails.exception && dd.params.exceptionDetails.exception.description) || dd.params.exceptionDetails.text));
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: SCALE, mobile: false });
  await sleep(1600);

  try {
    const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true, awaitPromise: true });
    console.log('eval:', JSON.stringify(r && r.result && r.result.value));
  } catch (e) { console.log('eval 失败:', e.message); }
  console.log(logs.length ? logs.join('\n') : '无 JS 报错');

  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT);

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
