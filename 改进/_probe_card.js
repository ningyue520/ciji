/* 学习卡片页诊断 + 截图（2026-10-27）
   用户报：「打开记单词之后按钮就粘在一起，看不了进度条」。
   这里直接进首页 → startSession() 拉到第一张卡，量顶栏/档位条的几何并截图。
   用法：node 改进/_probe_card.js [宽] [高] [主题] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '804', 10);
const THEME = process.argv[4] || 'light';
const OUTP = process.argv[5] || '';
const PORT = 9431;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  var out={};
  /* 跳过开屏：外层是 #wnSplash，里面才是 scrInk/scrTech；只藏里面那层会留下黑底 */
  ["wnSplash","scrInk","scrTech"].forEach(function(id){
    var e=document.getElementById(id); if(e){ e.style.display="none"; e.classList.remove("play"); }
  });
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  renderHome();
  try{ startSession(); out.started=true; }catch(e){ out.err=String(e); }
  /* 把当前这张卡塞进手抄池，复现用户截图里的「已手抄」绿字态 */
  try{
    var cw=mQueue[mCursor];
    if(cw && typeof handwrite!=="undefined" && !handwrite.some(function(h){return String(h.id)===String(cw.id);})){
      handwrite.push({id:cw.id, en:cw.en});
      renderDeck();
    }
  }catch(e){ out.hwErr=String(e); }
  /* 配色对比用：EXTRA_CSS 环境变量里的样式覆盖，只活在这次截图里 */
  var extra=${JSON.stringify(process.env.EXTRA_CSS || '')};
  if(extra){ var st=document.createElement("style"); st.textContent=extra; document.head.appendChild(st); }
  return out;
})()`;

const PROBE = `
(function(){
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)}; };
  var tb=document.querySelector(".track-box");
  var lbl=document.querySelector(".track-box .lbl");
  var dots=[].slice.call(document.querySelectorAll(".track-box .dot"));
  var hdr=document.getElementById("mobileHeader");
  var o={ viewport:{w:innerWidth,h:innerHeight},
    header:R(hdr), trackBox:R(tb), lbl:R(lbl),
    lblText:lbl?lbl.textContent.trim():"",
    dotCount:dots.length,
    dotW:dots.length?Math.round(dots[0].getBoundingClientRect().width):null,
    card:R(document.querySelector(".card")),
    word:R(document.querySelector(".card .word")),
    mean:R(document.querySelector(".mean")),
    tools:R(document.querySelector(".tools")),
    btns:R(document.querySelector(".btns")),
    headerKids:[]
  };
  if(hdr){ [].forEach.call(hdr.querySelectorAll("*"), function(el){
    var r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    if(r.width<1||r.height<1) return;
    o.headerKids.push({t:el.tagName.toLowerCase()+"."+((el.className||"").toString().split(" ")[0]||""),
      x:Math.round(r.left),w:Math.round(r.width),right:Math.round(r.right),fs:cs.fontSize,
      txt:(el.textContent||"").trim().slice(0,10)});
  }); }
  /* 顶栏里任意两个相邻元素是否横向重叠 */
  o.overlaps=[];
  for(var i=1;i<o.headerKids.length;i++){
    var a=o.headerKids[i-1], b=o.headerKids[i];
    if(a.right > b.x + 1) o.overlaps.push([a.t+"("+a.x+"-"+a.right+")", b.t+"("+b.x+")"]);
  }
  o.doc = {scrollW:document.documentElement.scrollWidth, clientW:document.documentElement.clientWidth};
  return o;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_card_' + Date.now());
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
  await sleep(1800);
  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  console.log('启动', JSON.stringify(s.result.value));
  await sleep(1200);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  const v = r.result.value;
  console.log(JSON.stringify({ trackBox: v.trackBox, lbl: v.lbl, lblText: v.lblText,
    dotCount: v.dotCount, dotW: v.dotW, card: v.card, word: v.word, mean: v.mean,
    tools: v.tools, btns: v.btns, overlaps: v.overlaps, doc: v.doc }, null, 1));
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
