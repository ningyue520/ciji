/* 「今日任务完成」结算页诊断 + 截图（2026-10-27）
   用户反馈：记完单词后这一页太空，要求把首页底部那块
   「鼓励语 + 最近 7 天答了 N 次 + 装饰贴图」补上去。
   做法：注入 7 天学习记录（84 次、连续 3 天）→ 直接调 renderDeckDone() →
        量 .done-page / .home-foot / .hf-deco 的盒子、是否溢出、贴图是否被放大裁切，
        并截图。
   用法：node 改进/_probe_done.js [宽] [高] [输出png] [light|dark|ice|navy] */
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
const PORT = 9374;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  var out={};
  studyStats = {days:{}};
  for (var i=0;i<7;i++){
    var d=new Date(); d.setHours(0,0,0,0); d.setDate(d.getDate()-i);
    var k=dayKey(d.getTime());
    studyStats.days[k] = (i<4) ? {ok:10, ng:2} : {ok:0, ng:0};
  }
  out.weekStat = weekStat();
  /* 主题必须走 settings.theme + applyTheme()：applyTheme 会按 settings 重设 body 类，
     手动改 className 会被它冲掉（第一次探针就因此一直显示机甲图）。 */
  settings.theme='${THEME}';
  applyTheme();
  /* 直接进结算页：不信任何数据状态，强制渲染 */
  renderDeckDone(document.getElementById("deckArea"), 12);
  return out;
})()`;

const PROBE = `
(function(){
  var sel=["#deckArea",".done-page",".deck-done",".home-foot",".hf-content",".hf-quote",".hf-data",".hf-deco",".hf-deco img","#tabbar"];
  var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
    var cs=getComputedStyle(el);
    return {top:Math.round(r.top),bottom:Math.round(r.bottom),h:Math.round(r.height),w:Math.round(r.width),
            flex:cs.flex, ratio:cs.aspectRatio||null,
            text:(el.textContent||"").trim().slice(0,40)}; };
  var o={viewport:{w:innerWidth,h:innerHeight},nodes:{}};
  sel.forEach(function(s){ o.nodes[s]=R(document.querySelector(s)); });
  var deck=document.getElementById("deckArea");
  o.overflow = {docW:document.documentElement.scrollWidth, clientW:document.documentElement.clientWidth,
                deckScrollH:deck.scrollHeight, deckClientH:deck.clientHeight,
                setOverflow: deck.scrollHeight > deck.clientHeight+1};
  var img=document.querySelector(".hf-deco img");
  o.imgNatural = img ? {w:img.naturalWidth, h:img.naturalHeight} : null;
  o.imgTransform = img ? getComputedStyle(img).transform : null;
  /* 贴图有没有被纵向裁切：拿盒子比例和图比例比 */
  var dc=document.querySelector(".hf-deco");
  if(dc && img){
    var br=dc.getBoundingClientRect();
    o.decoRatio = +(br.height/br.width).toFixed(3);
    o.naturalRatio = +(img.naturalHeight/img.naturalWidth).toFixed(3);
    o.decoCropped = Math.abs(o.decoRatio - o.naturalRatio) > 0.02;
  }
  o.classes = deck.className;
  var nav=document.getElementById("tabbar"), foot=document.querySelector(".home-foot");
  o.gapFootToNav = (nav&&foot) ? Math.round(nav.getBoundingClientRect().top - foot.getBoundingClientRect().bottom) : null;
  o.quoteVisible = !!document.querySelector(".hf-quote") &&
    document.querySelector(".hf-quote").getBoundingClientRect().top > 0;
  o.weekVisible = !!document.querySelector(".hf-data");
  return o;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_done_' + Date.now());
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
  await sleep(1600);
  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  if (s.exceptionDetails) console.error('SETUP 异常:', JSON.stringify(s.exceptionDetails).slice(0, 500));
  await sleep(500);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log(JSON.stringify(r.result.value, null, 1));
  if (OUT) {
    await sleep(300);
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
    console.log('已保存', OUT, W + 'x' + H);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
