/* 有数据状态的首页快照（2026-10-27）
   用户反复怀疑「你把东西删了吧」：其实「提前复习 / 下一轮复习 / 最近 7 天答了 N 次」
   三行是条件渲染，全新安装必然不显示。这个脚本注入一组像 MuMu 那样的真实进度
   （25 个到期待复习的词 + 近 7 天 80 次记录），让三行全部出现，
   既能截图给用户看「一行没少」，也能量出三行都在时的版式。
   用法：node 改进/_probe_home_data.js [宽] [高] [主题] [out.json] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '804', 10);
const THEME = process.argv[4] || 'light';
const OUTJ = process.argv[5] || '';
const OUTP = process.argv[6] || '';
const PORT = 9421;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  var now=Date.now();
  /* 25 个词：已学、3 小时前答过、12 分钟后到期 → earlyReviewPool 命中，
     同时 nextReviewIn() 返回约 12 分钟，两行一起出来 */
  var picked=words.slice(0,25);
  picked.forEach(function(w){
    w.learnedAt = now-3*864e5;
    w.lastResultAt = now-3*3600e3;
    w.nextReviewAt = now+12*60e3;
    w.stage = 2;
  });
  /* 近 7 天 80 次：每天 20 次，连续 3 天（今天起往前） */
  studyStats = {days:{}};
  for(var i=0;i<7;i++){
    var d=new Date(); d.setHours(0,0,0,0); d.setDate(d.getDate()-i);
    var k=dayKey(d.getTime());
    studyStats.days[k] = (i<3) ? {ok:18, ng:2} : {ok:0, ng:0};
  }
  /* DUE=1 时再造 10 个「已到期」的词（nextReviewAt 在过去、stage>=2），
     卡片会多出「到期复习 10」那一行和它自己的格条 —— 用户问的就是这个。 */
  if(${process.env.DUE ? 'true' : 'false'}){
    words.slice(30,40).forEach(function(w){
      w.learnedAt = now-10*864e5;
      w.lastResultAt = now-5*864e5;
      w.nextReviewAt = now-3600e3;
      w.stage = 3;
    });
  }
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  /* 先按当前范围重排今日计划：25 个词都在「未来到期」状态时，今日任务本来就是空，
     会走进「已清空」分支，只剩倒计时、没有「提前复习」。重排一次才有今日新词，
     两条才会像 MuMu 截图那样同时出现。 */
  try{ refreshToday(); }catch(e){}
  renderHome();
  return {week:weekStat(), early:earlyReviewPool().length, next:nextReviewIn()};
})()`;

const PROBE = `
(function(){
  var rows=[];
  var root=document.getElementById("view-home");
  var all=[document.getElementById("mobileHeader"), document.querySelector(".tabbar")].concat([].slice.call(root.querySelectorAll("*")));
  all.forEach(function(el){
    if(!el || !el.getBoundingClientRect) return;
    var r=el.getBoundingClientRect();
    if(r.width<1 || r.height<1) return;
    var cs=getComputedStyle(el);
    if(cs.display==="none" || cs.visibility==="hidden" || cs.opacity==="0") return;
    var cls=(el.className||"").toString().split(" ").filter(Boolean)[0]||"";
    var own="";
    for(var i=0;i<el.childNodes.length;i++){
      var n=el.childNodes[i];
      if(n.nodeType===3) own+=n.nodeValue;
    }
    own=own.replace(/\\s+/g," ").trim().slice(0,18);
    rows.push({t:el.tagName.toLowerCase()+(cls?"."+cls:""), x:Math.round(r.left), y:Math.round(r.top),
      w:Math.round(r.width), h:Math.round(r.height), fs:cs.fontSize, txt:own});
  });
  var deck=document.getElementById("deckArea");
  return {rows:rows,
    lines:{early:!!document.getElementById("spEarly"),
           countdown:!!document.getElementById("sp2Foot") && !!document.querySelector(".sp2-cd"),
           week:!!document.querySelector(".hf-data")},
    overflow:{docW:document.documentElement.scrollWidth, clientW:document.documentElement.clientWidth,
              deckSH:deck.scrollHeight, deckCH:deck.clientHeight}};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_hdata_' + Date.now());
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
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(2000);
  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  console.log('注入结果', JSON.stringify(s.result.value));
  /* 等 refreshToday 那条 toast 自己消失（约 2s），别挡在截图里 */
  await sleep(2800);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  const v = r.result.value;
  if (OUTJ) fs.writeFileSync(OUTJ, JSON.stringify(v, null, 0));
  console.log('三行存在：提前复习=' + v.lines.early + ' 倒计时=' + v.lines.countdown + ' 最近7天=' + v.lines.week);
  console.log('横向溢出：', v.overflow.docW === v.overflow.clientW ? '无' : '有 ' + v.overflow.docW + '>' + v.overflow.clientW,
              '| 纵向 deck', v.overflow.deckSH + '>' + v.overflow.deckCH);
  if (OUTP) {
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP, Buffer.from(shot.data, 'base64'));
    console.log('已保存', OUTP);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
