/* 首页「最近 7 天答了 N 次 · 连续 N 天」这一行诊断（2026-10-27）
   疑问：这行还在不在？在哪？为什么在真机上可能看不见？
   做法：注入 7 天学习记录（共 80 次、连续 3 天），重绘首页，
        量 .hf-data 的盒子、可见性、与装饰图/导航栏/视口的关系，并截图。
   用法：node 改进/_probe_weekline.js [宽] [高] [输出png] [light|dark|ice|navy] [DECO_H] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '616', 10);
const OUT = process.argv[4] || '';
const THEME = process.argv[5] || 'light';
const PORT = 9371;
const DECO_H = process.env.DECO_H ? parseInt(process.env.DECO_H, 10) : 0;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  var out={};
  /* 造 7 天记录：每天 10 次答对 + 2 次答错，共 84 次；前 3 天连续，第 4 天断 → streak=3 */
  studyStats = {days:{}};
  for (var i=0;i<7;i++){
    var d=new Date(); d.setHours(0,0,0,0); d.setDate(d.getDate()-i);
    var k=dayKey(d.getTime());
    studyStats.days[k] = (i<3) ? {ok:10,ng:2,nw:0} : {ok:0,ng:0,nw:0};
  }
  var w = weekStat();
  out.weekStat = w;
  renderStartPanel();
  return out;
})()`;

const PROBE = `
(function(){
  var sel=["#deckArea",".sp2",".home-foot",".hf-content",".hf-quote",".hf-data",".hf-deco",".hf-deco img","#tabbar"];
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    var cs=getComputedStyle(el);
    return {top:Math.round(r.top),bottom:Math.round(r.bottom),h:Math.round(r.height),
            display:cs.display,vis:cs.visibility,op:cs.opacity,
            inView:(r.top>=0 && r.bottom<=innerHeight+1),
            text:(el.textContent||"").trim().slice(0,40)}; };
  var o={viewport:{w:innerWidth,h:innerHeight},nodes:{}};
  sel.forEach(function(s){ o.nodes[s]=R(document.querySelector(s)); });
  var data=document.querySelector(".hf-data");
  o.exists=!!data;
  if(data){
    var r=data.getBoundingClientRect();
    /* 依次看：视口底、导航栏上沿、装饰图上沿 —— 这行到底被谁挤出去/压住了 */
    var nav=document.getElementById("tabbar");
    var deco=document.querySelector(".hf-deco");
    o.gapDataToNavTop = nav?Math.round(nav.getBoundingClientRect().top-r.bottom):null;
    o.gapDataToDecoTop = deco?Math.round(deco.getBoundingClientRect().top-r.bottom):null;
    /* 中心点命中的是不是它自己（有没有被别的层盖住） */
    var el=document.elementFromPoint(Math.round(r.left+r.width/2), Math.round(r.top+r.height/2));
    o.hitTest = el ? (el.className||el.tagName) : null;
    o.hitIsSelfOrChild = !!(el && (el===data || data.contains(el)));
  }
  o.scroll={docH:document.documentElement.scrollHeight, deckH:document.getElementById("deckArea").scrollHeight,
            deckScrollTop:document.getElementById("deckArea").scrollTop};
  return o;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_week_' + Date.now());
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

  /* 主题必须走 settings.theme + applyTheme()：手工加类会被 applyTheme 覆盖回默认深色 */
  await send('Runtime.evaluate', { expression:
    "(function(){settings.theme='" + THEME + "';applyTheme();return document.body.className;})()" });
  await sleep(300);

  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  console.log('SETUP:', JSON.stringify(s.result.value));
  await sleep(400);

  if (DECO_H) {
    await send('Runtime.evaluate', { expression:
      "(function(){var d=document.querySelector('.hf-deco'), sp=document.querySelector('.sp2');" +
      "if(!d||!sp) return 'no-node';var need=Math.max(0, d.getBoundingClientRect().height-" + DECO_H + ");" +
      "sp.style.marginBottom=need+'px';return need;})()" });
    await sleep(320);
  }

  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log(JSON.stringify(r.result.value, null, 1));

  if (OUT) {
    await sleep(250);
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
    console.log('已保存', OUT, W + 'x' + H);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
