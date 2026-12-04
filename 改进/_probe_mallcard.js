/* mall 卡片实拍（2026-10-31）：确认卡面释义是「n. 购物中心；林荫路」而不是只有「林荫路」。
   做法：跑真实 startSession，再把队列换成 mall 重画一张，点开释义后截图。
   用法：node 改进/_probe_mallcard.js [宽] [高] [主题] [out.png] */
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
const PORT = 9445;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  location.hash="#/home"; renderView();
  var o={};
  try{ startSession(); o.started=true; }catch(e){ o.err=String(e); }
  return o;
})()`;

const FORCE = `
(function(){
  var w=(words||[]).filter(function(x){return String(x.word).toLowerCase()==="mall";})[0];
  if(!w) return {err:"没有 mall"};
  mQueue=[w]; mCursor=0; mLearned=0; mSessionTotal=1;
  renderDeck();
  var card=document.querySelector("#deckArea .card");
  if(!card) return {err:"没有卡片"};
  revealMean(card, w);
  updateMobileHeader();
  var mean=card.querySelector(".mean");
  return {
    word: w.word,
    senses:[].map.call(mean.querySelectorAll(".sense"),function(s){return s.textContent.trim();}),
    single: mean.classList.contains("single"),
    singleBig: mean.classList.contains("single-big"),
    scrollH: mean.scrollHeight, clientH: mean.clientHeight,
    cardBottom: Math.round(card.getBoundingClientRect().bottom),
    btnsBottom: Math.round(card.querySelector(".btns").getBoundingClientRect().bottom),
    doc:{sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth}
  };
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_mall_' + Date.now());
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
  await sleep(5600);
  console.log('启动', JSON.stringify((await send('Runtime.evaluate', { expression: SETUP, returnByValue: true })).result.value));
  await sleep(900);
  console.log(JSON.stringify((await send('Runtime.evaluate', { expression: FORCE, returnByValue: true })).result.value, null, 1));
  await sleep(500);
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
