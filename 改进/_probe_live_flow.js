/* 真机调试台 v3 · 端到端流程自检（跨 reload）
   1) 点场景「段一 1 天档」→ 页面 reload
   2) reload 后看首页：顶部调试条在不在、「开始复习 1」在不在
   3) 点「开始复习」→ 进真实会话
   4) 在会话页点「回炉」→ 走真实 forgetWord
   5) 读 __dbg_log：这个词应该变成 L3 / 明天 04:00 / 检验第1步
   跑法：node _probe_live_flow.js "<真机版 html 绝对路径>" */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FILE = process.argv[2];
const PORT = 9700 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const url = 'file:///' + FILE.replace(/\\/g, '/');
  const udd = path.join(os.tmpdir(), 'edge_live_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT, '--window-size=620,1000', url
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
  const ev = async (expr) => {
    try {
      const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
      if (r.exceptionDetails) return 'EXC ' + (r.exceptionDetails.exception && r.exceptionDetails.exception.description || r.exceptionDetails.text);
      return r.result.value;
    } catch (e) { return 'ERR ' + e.message; }
  };

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 620, height: 1000, deviceScaleFactor: 2, mobile: false });
  await sleep(3000);

  const out = {};

  /* 1. 有没有场景按钮（面板懒渲染，先点开） */
  out.hasBtn = await ev('!!document.getElementById("dlvBtn")');
  out.opened = await ev('(function(){var b=document.getElementById("dlvBtn");if(!b)return "no-btn";b.click();return "ok";})()');
  await sleep(400);
  out.sceneCount = await ev('document.querySelectorAll("[data-scene]").length');
  out.sceneIds = await ev('Array.prototype.map.call(document.querySelectorAll("[data-scene]"),function(b){return b.getAttribute("data-scene");})');

  /* 2. 点场景 → 触发 reload */
  out.clicked = await ev('(function(){var b=document.querySelector(\'[data-scene="seg1a"]\');if(!b)return "no-btn";b.click();return "ok";})()');
  await sleep(4500);
  try { await send('Runtime.enable'); } catch (e) {}

  /* 3. reload 后的真实首页 */
  out.afterReload = {};
  out.afterReload.stillAlive = await ev('typeof words !== "undefined"');
  out.afterReload.bar = await ev('(document.getElementById("dlvBar")||{}).textContent || ""');
  out.afterReload.nWords = await ev('words.length');
  out.afterReload.word0 = await ev('words[0] ? {w:words[0].word, stage:words[0].stage, insp:words[0].inspBase} : null');
  out.afterReload.reviewBtn = await ev('(document.getElementById("reviewNowBtn")||{}).textContent || ""');
  out.afterReload.homeTxt = await ev('(document.querySelector("#homeView")||document.body).innerText.slice(0,160)');

  /* 4. 点开始复习 */
  out.startClicked = await ev('(function(){var b=document.getElementById("spStart");if(!b)return "no-btn";b.click();return "ok";})()');
  await sleep(1200);

  /* 5. 会话页：当前是哪张卡、按钮在不在 */
  out.deck = {};
  out.deck.onDeck = await ev('!!document.querySelector(".btn2.forget")');
  out.deck.curWord = await ev('(function(){var t=document.querySelector(".card .word, .card .w");return t?t.textContent:"";})()');
  out.deck.forgetBtn = await ev('(document.querySelector(".btn2.forget")||{}).textContent || ""');

  /* 6. 点回炉 */
  out.forgetClicked = await ev('(function(){var b=document.querySelector(".btn2.forget");if(!b)return "no-btn";b.click();return "ok";})()');
  await sleep(1500);

  /* 7. 看记录 */
  out.log = await ev('JSON.parse(localStorage.getItem("__dbg_log")||"[]").slice(0,3)');
  out.afterForget = await ev('words.map(function(w){return {w:w.word,stage:w.stage,next:w.nextReviewAt,insp:w.inspBase,step:w.inspStep,fail:w.inspFail};})');

  await send('Page.captureScreenshot', { format: 'png' }).then(s => {
    const p = path.join(__dirname, '_r_live_flow.png');
    fs.writeFileSync(p, Buffer.from(s.data, 'base64'));
    out.shot = p;
  });

  console.log(JSON.stringify(out, null, 1));
  ws.close(); proc.kill();
  process.exit(0);
})();
