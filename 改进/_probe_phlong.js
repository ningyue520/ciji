/* 短语卡片长文本 / 深色主题 / 今日词表 三处补充验证（2026-11-01） */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'light';
const PORT = 9467;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){
  settings.theme=${JSON.stringify(THEME)}; applyTheme();
  settings.studyMode="phrase"; settings.dailyPhrase=10; phraseProgress={}; saveData();
  location.hash="#/home"; renderHome();
  return {theme:settings.theme, w:innerWidth, h:innerHeight};
})()`;

/* 挑全库最长的三条短语，直接塞进卡片流，量字号与溢出 */
const LONG = `(function(){
  var rows=phAllRows().slice().sort(function(a,b){return b.key.length-a.key.length;});
  var pick=rows.slice(0,3).map(function(r){ mQueue=[phW(r)]; mCursor=0; mSessionActive=true; renderDeck();
    var c=document.querySelector("#deckArea .card"); var el=c?c.querySelector(".word"):null;
    if(!el) return {key:r.key, err:"no card"};
    var cs=getComputedStyle(el);
    return {key:r.key, chars:r.key.length, fs:cs.fontSize,
      overflowW: el.scrollWidth>el.clientWidth+1,
      lines: Math.round(el.getBoundingClientRect().height/parseFloat(cs.lineHeight)),
      ws:cs.whiteSpace};
  });
  return pick;
})()`;

const LONG_DT = `(function(){
  var r=phAllRows().slice().sort(function(a,b){return b.key.length-a.key.length;})[0];
  mQueue=[phW(r)]; mCursor=0; mSessionActive=true; renderDeck();
  var b=document.querySelector('#deckArea .card .tool[data-act="detail"]');
  if(b) b.click();
  return r.key;
})()`;

const LONG_DT_PROBE = `(function(){
  var el=document.querySelector("#deckArea .card .dt2-word");
  if(!el) return {err:"no title"};
  var r=el.getBoundingClientRect();
  var xs=[].map.call(document.querySelectorAll("#deckArea .card .dt2-x"),function(b){return b.getBoundingClientRect().left;});
  var cs=getComputedStyle(el);
  return {text:el.textContent, fs:cs.fontSize, h:Math.round(r.height),
    lines:Math.round(r.height/parseFloat(cs.lineHeight)),
    right:Math.round(r.right), btnLeft:xs.length?Math.round(Math.min.apply(null,xs)):null,
    clearOfBtns: xs.length? (r.right<=Math.min.apply(null,xs)+0.5):null};
})()`;

/* 今日词表：点开始面板那行「今日新短语」，列表应该用单词那套 word-row */
const TODAY = `(function(){
  openTodayList("new"); return "opened";
})()`;
const TODAY_PROBE = `(function(){
  var l=document.getElementById("todayList");
  if(!l) return {err:"no todayList"};
  var rows=l.querySelectorAll(".word-row");
  var f=rows[0];
  return {title:(document.getElementById("todayListTitle")||{}).textContent,
    n:rows.length,
    first:f? f.innerText.replace(/\\n/g," | ").slice(0,80):null,
    cls:f?f.className:null};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_ph3_' + Date.now());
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
  ws.onmessage = ev => { const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); } };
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
  const shot = async (n) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const p = path.join(__dirname, n); fs.writeFileSync(p, Buffer.from(s.data, 'base64')); return p;
  };

  await sleep(5600);
  console.log('启动', JSON.stringify(await ev(SETUP)));
  await ev('(function(){ try{ ensurePhraseData(); }catch(e){} return 1; })()');
  await sleep(3200);

  console.log('\n=== 最长的三条短语在卡片上 ===');
  console.log(JSON.stringify(await ev(LONG), null, 1));
  console.log('截图', await shot('_ph3_long.png'));

  console.log('\n=== 最长短语的详情标题 ===');
  console.log('打开', await ev(LONG_DT));
  await sleep(900);
  console.log(JSON.stringify(await ev(LONG_DT_PROBE), null, 1));
  console.log('截图', await shot('_ph3_longdt.png'));

  console.log('\n=== 今日词表（短语） ===');
  console.log(await ev(TODAY));
  await sleep(600);
  console.log(JSON.stringify(await ev(TODAY_PROBE), null, 1));
  console.log('截图', await shot('_ph3_today.png'));

  console.log('\n=== 今日词表点行 → 详情（应走单词那套 detail 页） ===');
  console.log(await ev(`(function(){
    location.hash="#/today"; try{ renderView(); }catch(e){}
    try{ renderTodayList(); }catch(e){}
    var row=document.querySelector("#todayList .word-row"); if(!row) return "no row";
    var b=row.querySelector(".diff-btn"); if(!b) return "no diff-btn"; b.click(); return "clicked";
  })()`));
  await sleep(1000);
  console.log(JSON.stringify(await ev(`(function(){ var w=document.getElementById("detailWrap");
    if(!w) return {err:"no wrap"};
    return {hash:location.hash, head:(w.querySelector(".dt2-word")||{}).textContent,
      secs:[].map.call(w.querySelectorAll(".dt2-h"),function(x){return x.textContent;})}; })()`), null, 1));
  console.log('截图', await shot('_ph3_rowdt.png'));

  console.log('\n=== 重新排 ===');
  console.log(await ev(`(function(){
    mSessionActive=false; mQueue=[]; mCursor=0;
    location.hash="#/home"; try{ renderView(); }catch(e){}
    try{ renderHome(); }catch(e){}
    var b=document.getElementById("spRefresh"); if(!b) return "no refresh btn";
    b.click(); return "clicked"; })()`));
  await sleep(900);
  console.log(JSON.stringify(await ev(`(function(){ var a=document.getElementById("deckArea");
    return {num:(a.querySelector(".sp2-num")||{}).textContent,
      unit:(a.querySelector(".sp2-unit")||{}).textContent,
      rows:[].map.call(a.querySelectorAll(".sp2-item"),function(x){return x.textContent;}),
      keys:Object.keys(phraseProgress||{}).length}; })()`), null, 1));
  console.log('截图', await shot('_ph3_refresh.png'));

  ws.close(); proc.kill();
})();
