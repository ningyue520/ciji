/* 「今天没任务」空状态页 + 「今日任务完成」结算页 · 两种模式都能截（2026-11-01 结果页重做）
   为什么单独一个探针：空状态要求 total===0，正常数据下走不到，只能把今天全部标成"刚答过"。
   ⚠ 短语库异步加载：第一次 renderHome 只会出"正在准备短语"，必须等它加载完再操作。
   用法：node 改进/_probe_result2.js [宽] [高] [主题] [phrase|word] */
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
const PORT = 9477;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){
  settings.theme=${JSON.stringify(THEME)}; applyTheme();
  settings.studyMode=${JSON.stringify(MODE)};
  if(location.hash!=="#/home") location.hash="#/home";
  try{ ensurePhraseData(); }catch(e){}
  phraseProgress={};
  words.forEach(w=>{ w.learnedAt=0; w.nextReviewAt=0; w.stage=0; w.lastResultAt=0; });
  mSessionActive=false; mQueue=[]; mCursor=0; mLearned=0;
  saveData();
  renderHome();
  return {mode:settings.studyMode};
})()`;

/* 先正常发放今日新量，再把每一条都标成"刚答过、下一轮 1 小时后" → total 变 0。
   不能直接把每日数量压到 0：dailyVal() 有 DAILY_MIN=5 的下限。 */
const EMPTY = `(function(){
  renderHome();
  var now=Date.now();
  planAllWords().forEach(function(w){
    if(!w.learnedAt) return;
    w.lastResultAt=now; w.nextReviewAt=now+3600000; w.learnedAt=now-60000;
  });
  saveData();
  renderHome();
  var due=0, future=0;
  planAllWords().forEach(function(w){
    if(w.archived||!w.learnedAt||!w.nextReviewAt) return;
    if(w.nextReviewAt>Date.now()){ future++; } else { due++; }
  });
  return {all:planAllWords().length, future:future, due:due,
          num:(document.querySelector(".sp2-num")||{}).textContent||null};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_rs2_' + Date.now());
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
  await sleep(3600);                       /* 等短语库加载完 */
  console.log('压平', JSON.stringify(await ev(EMPTY)));
  await sleep(900);

  console.log('\n=== 空状态（模式=' + MODE + '）===');
  console.log(JSON.stringify(await ev(`(function(){
    var a=document.getElementById("deckArea");
    return {
      areaCls:a.className,
      badge:!!a.querySelector(".rs-badge"),
      title:(a.querySelector(".rs-title")||{}).textContent,
      sub:(a.querySelector(".rs-sub")||{}).textContent,
      mainBtn:(a.querySelector(".rs-main")||{}).textContent,
      secBtn:(a.querySelector(".rs-sec")||{}).textContent||null,
      foot:(a.querySelector(".sp2-foot")||{}).textContent||"",
      hasDeco:!!a.querySelector(".hf-deco"),
      docH:a.scrollHeight, clientH:a.clientHeight, overflow:a.scrollHeight>a.clientHeight+1
    };
  })()`), null, 1));
  console.log('截图', await shot('_rs2_empty_' + MODE + '_' + THEME + '.png'));

  console.log('\n=== 点主按钮「换模式」===');
  console.log(JSON.stringify(await ev(`(function(){
    var b=document.getElementById("spOther"); if(!b) return "no spOther";
    b.click();
    return {mode:settings.studyMode, hash:location.hash,
      num:(document.querySelector(".sp2-num")||{}).textContent||null,
      unit:(document.querySelector(".sp2-unit")||{}).textContent||null};
  })()`)));
  await sleep(600);
  console.log('截图', await shot('_rs2_switch_' + MODE + '_' + THEME + '.png'));

  ws.close(); proc.kill();
})();
