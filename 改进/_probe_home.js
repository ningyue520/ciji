/* 首页布局诊断（2026-10-27）：量 deckArea 里每个子块的实际位置、高度、外边距，
   用来定位「卡片上方多出来的空白」到底是谁占的。
   用法：node 改进/_probe_home.js [宽] [高] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '616', 10);
const PORT = 9367;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const PROBE = `
(function(){
  try{ if(${JSON.stringify(process.env.THEME || '')}){ settings.theme=${JSON.stringify(process.env.THEME || '')}; applyTheme(); } }catch(e){}
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  renderHome();
  var d=document.getElementById("deckArea");
  var cs=getComputedStyle(d);
  var mb=document.getElementById("mobileHeader").getBoundingClientRect();
  var out={
    viewport:{w:innerWidth, h:innerHeight},
    header:{top:Math.round(mb.top), h:Math.round(mb.height), bottom:Math.round(mb.bottom)},
    deck:{top:Math.round(d.getBoundingClientRect().top), h:d.clientHeight, sh:d.scrollHeight,
          st:d.scrollTop, padTop:cs.paddingTop, padBottom:cs.paddingBottom,
          display:cs.display, justifyContent:cs.justifyContent},
    kids:[]
  };
  [].forEach.call(d.children, function(c){
    var r=c.getBoundingClientRect(), s=getComputedStyle(c);
    out.kids.push({cls:String(c.className||c.tagName).slice(0,40),
      top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height),
      mt:s.marginTop, mb:s.marginBottom, flex:s.flex});
  });
  var fd=document.querySelector(".hf-deco"), fi=fd&&fd.querySelector("img");
  if(fd&&fi){
    var fr=fd.getBoundingClientRect(), ir=fi.getBoundingClientRect(), fs2=getComputedStyle(fi);
    out.deco={box:{top:Math.round(fr.top),h:Math.round(fr.height),w:Math.round(fr.width)},
      img:{top:Math.round(ir.top),h:Math.round(ir.height),w:Math.round(ir.width),
           nw:fi.naturalWidth,nh:fi.naturalHeight,
           fit:fs2.objectFit,pos:fs2.objectPosition,tr:fs2.transform,cls:fi.className}};
  }
  return out;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_probe_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900',
    HTML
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
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log(JSON.stringify(r.result.value, null, 1));
  const outPng = process.argv[4];
  if (outPng) {
    await sleep(300);
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
    console.log('已保存', outPng, W + 'x' + H);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
