/* 卡片页改版 Demo 截图
   用法：node _shot_demo.js
   出图：
      _dm_lab.png        桌面全貌（手机 + 配色面板）
      _dm_celadon.png    单页 324 宽 · 青瓷
      _dm_salt.png       单页 · 海盐
      _dm_mist.png       单页 · 雾蓝
      _dm_clay.png       单页 · 陶土
      _dm_gold.png       单页 · 单金
      _dm_paper.png      单页 · 纸白
      _dm_orig.png       单页 · 原版配色
      _dm_multi.png      多义项
*/
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9400 + Math.floor(Math.random() * 400);
const FILE = 'file:///' + path.resolve(__dirname, '卡片页改版demo.html').replace(/\\/g, '/');
const OUT = __dirname;
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_dm_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=1180,980', FILE
  ], { stdio: 'ignore' });

  let list = [];
  for (let i = 0; i < 40; i++) {
    await sleep(300);
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      list = await r.json();
      if (list.some(t => t.type === 'page' && t.webSocketDebuggerUrl)) break;
    } catch (e) { }
  }
  const page = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
  if (!page) { console.log('连不上 CDP'); proc.kill(); process.exit(1); }

  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const pend = new Map();
  const send = (m, p) => new Promise(res => {
    const i = ++id; pend.set(i, res);
    ws.send(JSON.stringify({ id: i, method: m, params: p || {} }));
  });
  ws.addEventListener('message', ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); }
  });
  await new Promise(r => ws.addEventListener('open', r));
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(1400);

  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    return r.result && r.result.value;
  };
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(path.join(OUT, name), Buffer.from(s.data, 'base64'));
    console.log('  ✔', name);
  };

  // 1) 桌面全貌
  await send('Emulation.setDeviceMetricsOverride', { width: 1180, height: 980, deviceScaleFactor: 2, mobile: false });
  await sleep(600);
  await shot('_dm_lab.png');
  console.log(await ev('document.querySelectorAll(".preset").length + " 个方案 / " + document.querySelectorAll("input[type=color]").length + " 个可调项"'));

  // 2) 单页各方案：324×740
  await send('Emulation.setDeviceMetricsOverride', { width: 324, height: 740, deviceScaleFactor: 3, mobile: true });
  await ev('document.body.classList.add("pure")');
  await sleep(500);

  const list2 = ['orig', 'celadon', 'salt', 'mist', 'clay', 'gold', 'paper'];
  for (const k of list2) {
    await ev(`applyPreset('${k}')`);
    await sleep(260);
    await shot('_dm_' + k + '.png');
  }

  // 3) 多义项（用青瓷）
  await ev('applyPreset("celadon")');
  await ev('document.querySelectorAll("#samples button")[4].click()');
  await sleep(350);
  await shot('_dm_multi.png');

  // 4) 长单词 + 无音标，验缩字与空音标收起
  await ev('document.querySelectorAll("#samples button")[2].click()');
  await sleep(300);
  await shot('_dm_long.png');

  proc.kill();
  process.exit(0);
})();
