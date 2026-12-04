/* 短语卡片 + 手抄 A4 长行 诊断（2026-10-31）
   验两件事：
   1) 短语卡加了「收藏/手抄/详情」工具行之后，还能不能一屏放下（324×740 最紧）
   2) 手抄 A4 里超长短语那一行，英文格是否单独加长 1.5 倍，其它行不动
   用法：node 改进/_probe_phcard.js [宽] [高] [主题] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'dark';
const OUTP = process.argv[5] || '';
const PORT = 9433;

const sleep = ms => new Promise(r => setTimeout(r, ms));

/* 阶段一：进短语模式 → 点开始 → 卡片流 */
const SETUP = `
(function(){
  var out={};
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  if(typeof settings.studyMode!=="undefined") settings.studyMode="phrase";
  renderHome();
  out.phLoaded = (typeof WN_PH!=="undefined");
  return out;
})()`;

const START = `
(function(){
  var b=document.getElementById("phStartBtn");
  if(!b) return {err:"没有 phStartBtn", mode:settings.studyMode, deck:document.getElementById("deckArea").className};
  b.click();
  return {clicked:true, queue:(typeof phQueue!=="undefined"?phQueue.length:-1)};
})()`;

/* 阶段二：量卡片几何，检查 tools / btns 是否被卡片底边裁掉 */
const PROBE = `
(function(){
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),
            b:Math.round(r.bottom)}; };
  var card=document.querySelector(".pcard");
  var o={ viewport:{w:innerWidth,h:innerHeight} };
  if(!card) { o.err="没有 .pcard"; o.deck=document.getElementById("deckArea").innerHTML.slice(0,300); return o; }
  o.card=R(card);
  o.head=R(card.querySelector(".card-head"));
  o.famTxt=(card.querySelector(".pfam")||{}).textContent||"";
  o.headL=R(card.querySelector(".head-l"));
  o.track=R(card.querySelector(".track-box"));
  o.pword=R(card.querySelector(".pword"));
  o.pwordText=(card.querySelector(".pword")||{}).textContent||"";
  o.mean=R(card.querySelector(".mean"));
  o.tools=R(card.querySelector(".tools"));
  o.toolCount=card.querySelectorAll(".tools .tool").length;
  o.toolTexts=[].map.call(card.querySelectorAll(".tools .tool"),function(t){return t.textContent.trim();});
  o.btns=R(card.querySelector(".btns"));
  o.hasPfoot=!!card.querySelector(".pfoot");
  /* 卡片内容是否溢出：btns 的底边不能超过卡片的底边 */
  o.overflow = o.btns ? (o.btns.b - o.card.b) : null;
  o.doc={scrollW:document.documentElement.scrollWidth, clientW:document.documentElement.clientWidth};
  /* 点一下手抄按钮，看它是否切状态 + 是否真的进 handwrite */
  var hb=card.querySelector('[data-pact="hand"]');
  if(hb){ hb.click();
    o.hwAfter={txt:hb.textContent.trim(), cls:hb.className,
               inArr:handwrite.some(function(x){return String(x.id).indexOf("ph:")===0;}),
               arrLen:handwrite.length};
  }
  var fb=card.querySelector('[data-pact="fav"]');
  if(fb){ fb.click(); o.favAfter={txt:fb.textContent.trim(), cls:fb.className}; }
  return o;
})()`;

/* 阶段二·五：展开释义（背面比正面高）+ 手抄列表 + 短语详情页 */
const BACK = `
(function(){
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom)}; };
  var card=document.querySelector(".pcard");
  var m=card.querySelector(".mean");
  m.click();                       /* 揭盖：会走 speak + 换背面 HTML */
  var o={};
  o.mean=R(card.querySelector(".mean"));
  o.tools=R(card.querySelector(".tools"));
  o.btns=R(card.querySelector(".btns"));
  o.card=R(card);
  o.overflow = o.btns ? (o.btns.b - o.card.b) : null;
  o.backText=(card.querySelector(".mean").textContent||"").replace(/\\s+/g," ").slice(0,60);
  return o;
})()`;

/* 手抄列表 + 短语详情页 */
const LISTS = `
(function(){
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:Math.round(r.left),w:Math.round(r.width),right:Math.round(r.right),h:Math.round(r.height)}; };
  var o={};
  /* 手抄列表：必须先真的把 hwprint 视图切出来再 renderHwPrint()，
     否则 renderHwList 拿到的是 display:none 的旧 DOM（量到的全是 0）。 */
  currentView="hwprint";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-hwprint"); });
  renderHwPrint();
  try{ hwTab("list"); }catch(e){}
  var phRow=document.querySelector(".hw-ph");
  o.hwPh={
    exists:!!phRow,
    en:R(phRow?phRow.querySelector(".word-en"):null),
    txt:phRow?phRow.querySelector(".word-en").textContent.trim():"",
    scrollW:phRow?phRow.querySelector(".word-en").scrollWidth:null,
    clientW:phRow?phRow.querySelector(".word-en").clientWidth:null,
    /* 行有没有被撑破：scrollWidth 超过 clientWidth 就是溢出 */
    rowOverflow: phRow ? (phRow.scrollWidth - phRow.clientWidth) : null
  };
  o.hwRowCount=(typeof handwrite!=="undefined") ? handwrite.length : -1;
  openPhd("look up");
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-phd"); });
  try{ renderPhd(); }catch(e){ o.phdErr=String(e); }
  var acts=document.querySelectorAll("#phdWrap .phd-acts .phd-btn");
  o.phdActs={count:acts.length,
    /* 文字有没有被挤扁：scrollWidth 超过 clientWidth 会出省略号，就得改文案或缩字号 */
    textFit:[].map.call(acts,function(b){return {t:b.textContent.trim(), ov:b.scrollWidth-b.clientWidth,
      fs:getComputedStyle(b).fontSize, h:Math.round(b.getBoundingClientRect().height)};}),
    texts:[].map.call(acts,function(b){return b.textContent.trim();}),
    box:R(document.querySelector("#phdWrap .phd-acts")),
    kids:[].map.call(acts,function(b){var r=b.getBoundingClientRect();
      return {t:b.textContent.trim(),x:Math.round(r.left),w:Math.round(r.width),right:Math.round(r.right)};})};
  o.doc={scrollW:document.documentElement.scrollWidth, clientW:document.documentElement.clientWidth};
  return o;
})()`;

/* 阶段三：A4 —— 塞一条短单词 + 一条超长短语，看长行是否只有那一行加长 */
const A4 = `
(function(){
 try{
  handwrite=[
    {id:1, word:"the", phonetic:"ðə", cn:"那", extraRows:0},
    {id:"ph:cleanliness is next to godliness", word:"cleanliness is next to godliness",
     phonetic:"", cn:"清洁近乎圣洁", extraRows:0, ph:1},
    {id:2, word:"government", phonetic:"", cn:"政府", extraRows:0}
  ];
  currentView="hwprint";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-hwprint"); });
  try{ hwTab("preview"); }catch(e){}   /* 上一阶段切到了列表 tab，预览 pane 还是 display:none，量出来全是 0 */
  renderHwPrint();
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:Math.round(r.left),w:Math.round(r.width),right:Math.round(r.right)}; };
  var paper=document.querySelector(".a4-paper");
  var enW=parseFloat(getComputedStyle(paper).getPropertyValue("--en-w"))||0;
  var tds=[].slice.call(paper.querySelectorAll("td.en")).filter(function(t){return t.textContent.trim();});
  return {
    ver:settings.a4Ver||"v3",
    paper:R(paper),
    enW:enW,
    unit:innerWidth/100,
    rows:tds.map(function(td){
      var sp=td.querySelector("span");
      return {txt:td.textContent.trim().slice(0,40),
              long:td.classList.contains("a4-long"),
              td:R(td), span:sp?R(sp):null,
              fs:getComputedStyle(sp||td).fontSize,
              ratio: sp? +(sp.getBoundingClientRect().width/(enW*innerWidth/100)).toFixed(2):null};
    })
  };
 }catch(e){ return {err:String(e), stack:String((e&&e.stack)||"").slice(0,300)}; }
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_phc_' + Date.now());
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

  const errs = [];
  ws.addEventListener('message', ev => {
    const dd = JSON.parse(ev.data);
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      errs.push((d.exception && d.exception.description || d.text || '').slice(0, 200));
    }
  });

  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  console.log('启动', JSON.stringify(s.result.value));
  await sleep(4000);   /* 等 wordnote_ph.js 懒加载 */
  const st = await send('Runtime.evaluate', { expression: START, returnByValue: true });
  console.log('开始', JSON.stringify(st.result.value));
  await sleep(1200);
  /* 先截一张「没点过任何按钮」的干净卡面，再跑 PROBE（它会点手抄/收藏） */
  if (OUTP) {
    const s0 = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP, Buffer.from(s0.data, 'base64'));
    console.log('已保存(点击前)', OUTP);
  }
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log('卡片', JSON.stringify(r.result.value, null, 1));

  if (OUTP) {
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP.replace(/\.png$/, '_after.png'), Buffer.from(shot.data, 'base64'));
    console.log('已保存(点击后)', OUTP.replace(/\.png$/, '_after.png'));
  }

  const bk = await send('Runtime.evaluate', { expression: BACK, returnByValue: true });
  console.log('背面', JSON.stringify(bk.result.value, null, 1));
  const ls = await send('Runtime.evaluate', { expression: LISTS, returnByValue: true });
  console.log('列表+详情', JSON.stringify(ls.result.value, null, 1));
  if (OUTP) {
    await send('Runtime.evaluate', { expression: 'window.scrollTo(0, document.body.scrollHeight)' });
    await sleep(300);
    const s3 = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP.replace(/\.png$/, '_phd.png'), Buffer.from(s3.data, 'base64'));
    console.log('已保存', OUTP.replace(/\.png$/, '_phd.png'));
  }

  const a = await send('Runtime.evaluate', { expression: A4, returnByValue: true });
  console.log('A4', JSON.stringify(a.result.value, null, 1));
  if (OUTP) {
    const pb = (a.result.value && a.result.value.paper) || null;
    const shot2 = pb
      ? await send('Page.captureScreenshot', { format: 'png', clip: { x: pb.x, y: pb.y, width: pb.w, height: pb.h, scale: 2.4 }, captureBeyondViewport: true })
      : await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP.replace(/\.png$/, '_a4.png'), Buffer.from(shot2.data, 'base64'));
    console.log('已保存', OUTP.replace(/\.png$/, '_a4.png'));
  }

  if (errs.length) console.log('JS 异常:\n' + errs.join('\n'));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
