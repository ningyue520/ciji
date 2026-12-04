/* 短语模式复用单词流水线 · 全流程验证（2026-11-01）
   目标：短语模式必须和单词模式完全同一条路径 —— 同一个开始面板、同一张 .card、
   同一次翻面详情、同一套认识/回炉/撤回/收藏/手抄、同一个结算页。
   只换数据源（psettings.phraseProgress / WN_PH）。

   用法：node 改进/_probe_phrase2.js [宽] [高] [主题] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'light';
const MODE = process.argv[5] || 'phrase';   /* phrase | word */
const PORT = 9466;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){
  settings.theme=${JSON.stringify(THEME)}; applyTheme();
  settings.studyMode=${JSON.stringify(MODE)}; settings.dailyPhrase=10;
  phraseProgress={};
  saveData();
  location.hash="#/home"; renderHome();
  return {theme:settings.theme, mode:settings.studyMode, w:innerWidth, h:innerHeight};
})()`;

const LOAD_PH = `(function(){ try{ ensurePhraseData(); return "ignited"; }catch(e){ return "err:"+e.message; } })()`;

const PANEL = `(function(){
  renderHome();
  var a=document.getElementById("deckArea");
  if(!a) return {err:"没有 deckArea"};
  return {
    areaCls:a.className,
    clsSp2:!!a.querySelector(".sp2"),
    unit:(a.querySelector(".sp2-unit")||{}).textContent||null,
    num:(a.querySelector(".sp2-num")||{}).textContent||null,
    rows:[].map.call(a.querySelectorAll(".sp2-item"),function(x){return x.innerText.replace(/\\n/g," ");}),
    rowsClickable:a.querySelectorAll(".sp2-item.tap").length,
    hasStart:!!document.getElementById("spStart"),
    hasEarly:!!document.getElementById("spEarly"),
    text:a.innerText.replace(/\\n+/g," | ").slice(0,220)
  };
})()`;

const START = `(function(){
  var b=document.getElementById("spStart"); if(!b) return "no spStart";
  b.click(); return "clicked";
})()`;

const CARD = `(function(){
  var a=document.getElementById("deckArea");
  var c=a.querySelector(".card");
  if(!c) return {err:"没有卡片", text:a.innerText.slice(0,180)};
  var el=c.querySelector(".word");
  var r=c.getBoundingClientRect();
  return {
    cls:c.className, id:c.dataset.id,
    word:el?el.textContent:null,
    fs:el?getComputedStyle(el).fontSize:null,
    wordOverflow: el? (el.scrollWidth>el.clientWidth+1) : null,
    cardW:Math.round(r.width), cardH:Math.round(r.height),
    hasHead:!!c.querySelector(".card-head"),
    hasTrack:!!c.querySelector(".track-box"),
    hasMean:!!c.querySelector(".mean"),
    tools:[].map.call(c.querySelectorAll(".tool"),function(x){return x.innerText.trim();}),
    btns:[].map.call(c.querySelectorAll(".btn2"),function(x){return x.innerText.trim();}),
    cardCount:a.querySelectorAll(".card").length
  };
})()`;

const REVEAL = `(function(){
  var c=document.querySelector("#deckArea .card .mean"); if(!c) return "no mean";
  c.click();
  var m=document.querySelector("#deckArea .card .mean");
  return {senses:m.querySelectorAll(".sense").length,
          text:m.innerText.replace(/\\n/g," | "),
          single:m.classList.contains("single"),
          overflow:m.scrollHeight>m.clientHeight+1};
})()`;

const OPEN_DT = `(function(){
  var b=document.querySelector('#deckArea .card .tool[data-act="detail"]');
  if(!b) return "no detail btn";
  b.click(); return "clicked";
})()`;

const DT = `(function(){
  var c=document.querySelector("#deckArea .card");
  if(!c) return {err:"卡片没了"};
  var d=c.querySelector(".dtc");
  if(!d) return {err:"没翻面", cls:c.className};
  var wd=d.querySelector(".dt2-word");
  return {
    isDetail:c.classList.contains("is-detail"),
    head:wd?wd.textContent:null,
    headFs:wd?getComputedStyle(wd).fontSize:null,
    chips:[].map.call(d.querySelectorAll(".dt2-chip"),function(x){return x.textContent;}),
    secs:[].map.call(d.querySelectorAll(".dt2-h"),function(x){return x.textContent;}),
    sense:(d.querySelector(".dt2-sense")||{}).innerText||null,
    hasEx:!!d.querySelector(".dt2-ex"),
    hasFam:!!d.querySelector(".phd-fam"),
    hasCompose:!!d.querySelector(".phd-compose"),
    scrollH:d.scrollHeight, clientH:d.clientHeight
  };
})()`;

const CLOSE_DT = `(function(){
  var b=document.querySelector('#deckArea .card [data-dact="close"]');
  if(!b) return "no close";
  b.click(); return "clicked";
})()`;

const NEXT = `(function(){
  var b=document.querySelector('#deckArea .card .btn2[data-act="next"]');
  if(!b) return "no next";
  b.click(); return "clicked";
})()`;

const STATE = `(function(){
  var c=document.querySelector("#deckArea .card");
  var keys=Object.keys(phraseProgress||{});
  var learned=keys.filter(function(k){return phraseProgress[k]&&phraseProgress[k].lastResultAt;});
  return {
    hasCard:!!c, cardWord:c? (c.querySelector(".word")||{}).textContent : null,
    queue:mQueue.length, cursor:mCursor, learned:mLearned, active:mSessionActive,
    ppKeys:keys.length, ppAnswered:learned.length,
    firstPP: learned.length? JSON.stringify(phraseProgress[learned[0]]).slice(0,160):null,
    header:(document.getElementById("mhLearned")||{}).textContent+"/"+(document.getElementById("mhDaily")||{}).textContent,
    hasDonePage:!!document.querySelector(".deck-done")
  };
})()`;

const UNDO = `(function(){ try{ undoLastStep(); return "ok"; }catch(e){ return "err:"+e.message; } })()`;

const FAV = `(function(){
  var b=document.querySelector('#deckArea .card .tool[data-act="fav"]');
  if(!b) return "no fav";
  b.click();
  var b2=document.querySelector('#deckArea .card .tool[data-act="fav"]');
  return {label:b2.innerText.trim(), saved:b2.classList.contains("saved")};
})()`;

const HW = `(function(){
  var b=document.querySelector('#deckArea .card .tool[data-act="hand"]');
  if(!b) return "no hand";
  b.click();
  var b2=document.querySelector('#deckArea .card .tool[data-act="hand"]');
  var id=(document.querySelector("#deckArea .card")||{}).dataset.id;
  var inHw=handwrite.some(function(h){return String(h.id)===String(id);});
  return {label:b2.innerText.trim(), done:b2.classList.contains("done"), inHw:inHw, id:id,
          hwItem:(handwrite.filter(function(h){return String(h.id)===String(id);})[0]||null)};
})()`;

const DUMP_ALL = `(function(){
  /* 把整队走完，看是否会正确进结算页 */
  var guard=0;
  while(mSessionActive && guard<40){
    var b=document.querySelector('#deckArea .card .btn2[data-act="next"]');
    if(!b) break;
    b.click(); guard++;
    /* 退场动画是异步的，这里用同步循环会点到同一张；直接操作数据更稳 */
    mQueue.shift(); mCursor=0; mLearned++;
    if(!mQueue.length) break;
  }
  return guard;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_ph2_' + Date.now());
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
  console.log('点火', JSON.stringify(await ev(LOAD_PH)));
  await sleep(3400);

  console.log('\n=== ① 开始面板（模式='+MODE+'） ===');
  console.log(JSON.stringify(await ev(PANEL), null, 1));
  console.log('截图', await shot('_ph2_panel.png'));

  console.log('\n=== ② 进入卡片 ===');
  console.log('点开始', await ev(START));
  await sleep(900);
  console.log(JSON.stringify(await ev(CARD), null, 1));
  console.log('截图', await shot('_ph2_card.png'));

  console.log('\n=== ③ 点释义 ===');
  console.log(JSON.stringify(await ev(REVEAL), null, 1));
  await sleep(500);
  console.log('截图', await shot('_ph2_reveal.png'));

  console.log('\n=== ④ 点详情（应整张卡翻面，不是跳页） ===');
  console.log('点详情', await ev(OPEN_DT));
  await sleep(900);
  console.log('hash', await ev('location.hash'));
  console.log(JSON.stringify(await ev(DT), null, 1));
  console.log('截图', await shot('_ph2_detail.png'));

  console.log('\n=== ⑤ 收起详情 → 收藏 / 手抄 ===');
  console.log('收起', await ev(CLOSE_DT));
  await sleep(900);
  console.log('收藏', JSON.stringify(await ev(FAV)));
  await sleep(200);
  console.log('手抄', JSON.stringify(await ev(HW)));
  await sleep(300);

  console.log('\n=== ⑥ 认识 → 进度写进 phraseProgress ===');
  console.log('点认识', await ev(NEXT));
  await sleep(1100);
  console.log(JSON.stringify(await ev(STATE), null, 1));

  console.log('\n=== ⑦ 撤回 ===');
  console.log(await ev(UNDO));
  await sleep(900);
  console.log(JSON.stringify(await ev(STATE), null, 1));

  console.log('\n=== ⑧ 走完队列 → 结算页 ===');
  await ev(DUMP_ALL);
  await sleep(1200);
  console.log(JSON.stringify(await ev(STATE), null, 1));
  console.log('截图', await shot('_ph2_done.png'));

  /* ⑨ 短语深链页（#/phd）仍要能单独打开，且用同一套详情渲染 */
  console.log('\n=== ⑨ 短语深链 #/phd ===');
  console.log('打开', await ev(`(function(){ var r=phAllRows()[0]; if(!r) return "no row"; openPhd(r.key); return r.key; })()`));
  await sleep(900);
  console.log(JSON.stringify(await ev(`(function(){ var w=document.getElementById("phdWrap");
    if(!w) return {err:"no wrap"};
    return {hash:location.hash, hasHead:!!w.querySelector(".dt2-top"),
      head:(w.querySelector(".dt2-word")||{}).textContent,
      secs:[].map.call(w.querySelectorAll(".dt2-h"),function(x){return x.textContent;})}; })()`), null, 1));
  console.log('截图', await shot('_ph2_deep.png'));

  ws.close(); proc.kill();
})();
