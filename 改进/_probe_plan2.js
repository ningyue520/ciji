/* 学习计划页 / 设置页入口 · 两种模式各跑一遍（2026-11-01）
   用户要求：切到短语模式后「查看学习计划」这类入口不能消失，
   而且点进去看到的应该是短语，不是单词。
   用法：node 改进/_probe_plan2.js [宽] [高] [主题] [phrase|word] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'light';
const MODE = process.argv[5] || 'phrase';
const PORT = 9471;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){
  settings.theme=${JSON.stringify(THEME)}; applyTheme();
  settings.studyMode=${JSON.stringify(MODE)}; settings.dailyPhrase=10;
  phraseProgress={};
  saveData();
  location.hash="#/home"; renderHome();
  try{ ensurePhraseData(); }catch(e){}
  return {mode:settings.studyMode};
})()`;

/* 设置页：学习计划折叠块 + 「查看学习计划」按钮行 的可见性 */
const SETTINGS = `(function(){
  location.hash="#/settings"; if(window.renderSettings) renderSettings();
  var row=document.getElementById("rowPlanLink");
  var fold=document.getElementById("foldPlan");
  return {
    rowPlanDisplay: row?getComputedStyle(row).display:null,
    rowPlanText: row?row.innerText.replace(/\\n+/g," | "):null,
    foldPlanDisplay: fold?getComputedStyle(fold).display:null,
    dailyLabel:(document.getElementById("dailyLabel")||{}).textContent,
    dailyUnit:(document.getElementById("dailyUnit")||{}).textContent,
    planCount:(document.getElementById("planCount")||{}).textContent,
    modeSwOn:(function(){var s=document.querySelector("#modeSw .on");return s?s.dataset.m:null;})()
  };
})()`;

/* 学习计划页：说明文字 + 前几行 + 首行点进详情 */
const PLAN = `(function(){
  location.hash="#/plan";
  if(window.renderPlan) renderPlan();
  var d=document.getElementById("planDesc"), l=document.getElementById("planList");
  if(!d||!l) return {err:"没有 planDesc/planList"};
  var rows=[].slice.call(l.querySelectorAll(".word-row")).slice(0,3);
  return {
    hash:location.hash,
    desc:d.innerText.replace(/\\n+/g," "),
    rowN:l.querySelectorAll(".word-row").length,
    rows:rows.map(function(r){return r.innerText.replace(/\\n+/g," / ").slice(0,40);}),
    firstId:(rows[0]||{}).dataset ? rows[0].dataset.id : null,
    empty:!!l.querySelector(".empty")
  };
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_plan2_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900', HTML
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 3, mobile: true });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return { __ex: (r.exceptionDetails.exception || {}).description };
    return r.result && r.result.value;
  };
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const p = path.join(__dirname, name);
    fs.writeFileSync(p, Buffer.from(s.data, 'base64'));
    return p;
  };

  await sleep(5600);
  console.log('启动', JSON.stringify(await ev(SETUP)));
  await sleep(2600);

  console.log('\n=== 设置页（模式=' + MODE + '）===');
  console.log(JSON.stringify(await ev(SETTINGS), null, 1));
  await sleep(400);
  console.log('截图', await shot('_plan2_settings_' + MODE + '.png'));

  console.log('\n=== 学习计划页 ===');
  console.log(JSON.stringify(await ev(PLAN), null, 1));
  await sleep(500);
  console.log('截图', await shot('_plan2_plan_' + MODE + '.png'));

  console.log('\n=== 点第一行「›」进详情（应是同一套详情渲染）===');
  console.log(JSON.stringify(await ev(`(function(){
    var l=document.getElementById("planList");
    var r=l&&l.querySelector(".word-row .diff-btn");
    if(!r) return "no diff-btn";
    r.click();
    return location.hash;
  })()`)));
  await sleep(1000);
  console.log(JSON.stringify(await ev(`(function(){
    var v=document.getElementById("view-detail");
    return {hash:location.hash,
      head:(document.querySelector("#view-detail .dt2-word")||{}).textContent,
      secs:[].map.call(document.querySelectorAll("#view-detail .dt2-h"),function(x){return x.textContent;}),
      chips:[].map.call(document.querySelectorAll("#view-detail .dt2-chip"),function(x){return x.textContent;})};
  })()`), null, 1));
  console.log('截图', await shot('_plan2_detail_' + MODE + '.png'));

  ws.close(); proc.kill();
})();
