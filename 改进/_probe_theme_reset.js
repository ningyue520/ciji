/* 「切主题/切视口就把参数打回去」复现探针（2026-10-27）
   目的：确认 setTheme()/切视口到底改动了哪些参数，而不是整表重置。
   注意：模板脚本包在 IIFE 里，P 取不到，只能从 #plist 的 number 输入反读。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/改进/首页版式调节器.html';
const PORT = 9434;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const HELP = `
  window.__rows = function(){
    var rows=[].slice.call(document.querySelectorAll('#plist .prow'));
    window.__pick = function(k){ for(var i=0;i<rows.length;i++){ if(rows[i].querySelector('label').title===k) return rows[i]; } return null; };
  };
  window.__set = function(k,v){ var r=__pick(k); var rg=r.querySelector('input[type=range]');
    rg.value=v; rg.dispatchEvent(new Event('input',{bubbles:true})); };
  window.__read = function(){ var o={};
    var rows=[].slice.call(document.querySelectorAll('#plist .prow'));
    rows.forEach(function(r){ o[r.querySelector('label').title]=r.querySelector('input[type=number]').value; });
    return o; };
  window.__diff = function(a,b){ var d=[];
    Object.keys(a).forEach(function(k){ if(String(a[k])!==String(b[k])) d.push(k+': '+a[k]+' -> '+b[k]); });
    return d; };
  __rows();
  'ok';
`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_reg_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=1200,900', HTML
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
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return 'EXC ' + JSON.stringify(r.exceptionDetails.text);
    return r.result.value;
  };

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(1800);
  await ev(HELP);

  // 1) 调 5 个参数（模拟用户拖出来的结果）
  await ev(`(function(){ __set('numSize',52); __set('hdrGap',21); __set('decoRatio',5);
     __set('decoPos',70); __set('quoteGap',30); return 'ok'; })()`);
  await sleep(600);
  const base = await ev('JSON.stringify(__read())');
  const B = JSON.parse(base);
  console.log('调好后：', ['numSize', 'hdrGap', 'decoRatio', 'decoPos', 'quoteGap'].map(k => k + '=' + B[k]).join('  '));

  // 2) 依次点四个主题
  for (const th of ['light', 'navy', 'ice', 'dark']) {
    await ev(`document.querySelector('#themeRow [data-th="${th}"]').click()`);
    await sleep(500);
    const now = JSON.parse(await ev('JSON.stringify(__read())'));
    const d = [];
    Object.keys(B).forEach(k => { if (String(B[k]) !== String(now[k])) d.push(k + ': ' + B[k] + ' -> ' + now[k]); });
    console.log(`切到 ${th.padEnd(5)} 变化：` + (d.length ? d.join('　') : '无'));
    if (d.length) Object.assign(B, now);
  }

  // 3) 切视口
  for (const vh of ['616', '900', '780']) {
    await ev(`document.querySelector('#vhRow [data-vh="${vh}"]').click()`);
    await sleep(400);
    const now = JSON.parse(await ev('JSON.stringify(__read())'));
    const d = [];
    Object.keys(B).forEach(k => { if (String(B[k]) !== String(now[k])) d.push(k + ': ' + B[k] + ' -> ' + now[k]); });
    console.log(`视口 ${vh.padEnd(4)} 变化：` + (d.length ? d.join('　') : '无'));
    if (d.length) Object.assign(B, now);
  }

  // 4) 存档里现在是什么
  console.log('存档：' + (await ev(`(function(){var r=localStorage.getItem('wordnote_reg_v1');
     if(!r) return '空'; var o=JSON.parse(r);
     return 'theme='+o.theme+' vh='+o.vh+' numSize='+o.p.numSize+' hdrGap='+o.p.hdrGap+' decoPos='+o.p.decoPos;})()`)));

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
