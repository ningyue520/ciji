/* 首页「贴图被底栏挡住」+「格子条太细」现场取证（2026-10-28）
   用法：node 改进/_probe_bars.js [宽] [高] [out.png]
   量：deckArea 是否纵向溢出、装饰图上下沿、tabbar 几何、格子条每格实际尺寸 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = process.env.WN_HTML || 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '780', 10);
const OUTP = process.argv[4] || '';
const PORT = 9431;
const sleep = ms => new Promise(r => setTimeout(r, ms));

/* 造出跟用户截图近似的状态：昨日遗留 ~20、今日新词 ~31、无到期，共 51 */
const SETUP = `
(function(){
  var now=Date.now();
  /* 40 个词当作「昨天学过、今天到期」→ 会进 昨日遗留/到期复习 池 */
  words.slice(0,20).forEach(function(w){
    w.learnedAt = now-2*864e5;
    w.lastResultAt = now-2*864e5;
    w.nextReviewAt = now-3600e3;      /* 已到期 */
    w.stage = 2;
  });
  studyStats = {days:{}};
  for(var i=0;i<7;i++){
    var d=new Date(); d.setHours(0,0,0,0); d.setDate(d.getDate()-i);
    studyStats.days[dayKey(d.getTime())] = (i<2) ? {ok:38,ng:0} : {ok:0,ng:0};
  }
  settings.theme="light";
  applyTheme();
  /* ⚠ 必须补上这个类！App 启动时 document.body.classList.add("mobile-mode")，
     手机版的 .view / #mobileHeader / #deckArea 规则全挂在它下面。
     不补的话 headless 里量到的卡片位置比真机高 12dp，白比对半天。 */
  document.body.classList.add("mobile-mode");
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  try{ refreshToday(); }catch(e){}
  renderHome();
  return {n:words.length};
})()`;

const PROBE = `
(function(){
  function R(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height), w:Math.round(r.width)}; }
  var PAD = window.__WN_PAD || 0;
  if(PAD){ var sp0=document.querySelector(".sp2"); if(sp0) sp0.style.paddingBottom=(13+PAD)+"px"; }
  var deck=document.getElementById("deckArea");
  var tb=document.getElementById("tabbar");
  var deco=document.querySelector(".hf-deco");
  var img=deco?deco.querySelector("img"):null;
  var foot=document.querySelector(".home-foot");
  var cells=document.querySelectorAll(".sp2-cells");
  var firstCell=cells.length?cells[0].querySelector("i"):null;
  var cRect=firstCell?firstCell.getBoundingClientRect():null;
  var tabs=[].slice.call(document.querySelectorAll(".tab2")).map(function(t){
    var r=t.getBoundingClientRect(); var svg=t.querySelector("svg"); var sr=svg?svg.getBoundingClientRect():null;
    var last=t.lastChild; var txt=t.textContent.replace(/\\s+/g," ").trim();
    return {t:txt, top:Math.round(r.top), bottom:Math.round(r.bottom),
            iconTop:sr?Math.round(sr.top):null, iconBottom:sr?Math.round(sr.bottom):null};
  });
  var rows=[].slice.call(document.querySelectorAll(".sp2-item")).map(function(el){
    var v=el.querySelector(".sp2-v"); var c=el.querySelector(".sp2-cells i");
    return {label:(el.querySelector(".sp2-k")||{}).textContent, n:v?v.textContent:"",
            cellW:c?+c.getBoundingClientRect().width.toFixed(1):null};
  });
  var sp2=document.querySelector(".sp2");
  var kids=[];
  if(sp2){ [].slice.call(sp2.children).forEach(function(el){
    var r=el.getBoundingClientRect(); var cs=getComputedStyle(el);
    kids.push({cls:(el.className||"").toString(), top:Math.round(r.top), h:Math.round(r.height),
               mt:cs.marginTop, mb:cs.marginBottom, pt:cs.paddingTop, pb:cs.paddingBottom, fs:cs.fontSize});
  });}
  return {sp2kids:kids,
    view:{w:window.innerWidth,h:window.innerHeight,
          docH:document.documentElement.clientHeight,
          docScrollH:document.documentElement.scrollHeight},
    tabbar:R(tb), tabbarCS:tb?{height:getComputedStyle(tb).height,pb:getComputedStyle(tb).paddingBottom,bottom:getComputedStyle(tb).bottom}:null,
    deck:{rect:R(deck), sh:deck.scrollHeight, ch:deck.clientHeight, overflow:deck.scrollHeight-deck.clientHeight},
    card:R(document.querySelector(".sp2")),
    foot:R(foot), deco:R(deco),
    decoImg:img?{rendered:R(img), natural:img.naturalWidth+"x"+img.naturalHeight, fit:getComputedStyle(img).objectFit, pos:getComputedStyle(img).objectPosition}:null,
    cells:{count:cells.length, firstW:cRect?+cRect.width.toFixed(1):null, h:cRect?+cRect.height.toFixed(1):null,
           transform:firstCell?getComputedStyle(firstCell).transform:null,
           containerW:cells.length?+cells[0].getBoundingClientRect().width.toFixed(1):null},
    rows:rows, tabs:tabs
  };
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_bars_' + Date.now());
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900', HTML], { stdio: 'ignore' });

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
  await sleep(2000);
  await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  await sleep(3000);
  const PADSIM = parseInt(process.env.WN_PAD || '0', 10);
  if (PADSIM) { await send('Runtime.evaluate', { expression: 'window.__WN_PAD=' + PADSIM, returnByValue: true }); await sleep(300); }
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  const v = r.result.value;
  console.log('视口', JSON.stringify(v.view));
  console.log('tabbar', JSON.stringify(v.tabbar), JSON.stringify(v.tabbarCS));
  console.log('deck   ', JSON.stringify(v.deck));
  console.log('卡片   ', JSON.stringify(v.card));
  console.log('foot   ', JSON.stringify(v.foot));
  console.log('deco   ', JSON.stringify(v.deco));
  console.log('decoImg', JSON.stringify(v.decoImg));
  console.log('格子   ', JSON.stringify(v.cells));
  console.log('三行   ', JSON.stringify(v.rows));
  console.log('卡片内部', JSON.stringify(v.sp2kids));
  console.log('tab    ', JSON.stringify(v.tabs));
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
