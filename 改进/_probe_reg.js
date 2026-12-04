/* 调节器存档探针（2026-10-27）
   验证：改参数 → 写 localStorage → 刷新页面 → 参数还在。
   为什么不用 evaluate 直接摸 P/apply：模板脚本包在 IIFE 里，P 不是全局的，
   只能从 DOM（滑杆 value / CSS 变量）反读。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/改进/首页版式调节器.html';
const PORT = 9433;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const SET = `
(function(){
  var rows=[].slice.call(document.querySelectorAll('#plist .prow'));
  var pick=function(k){ for(var i=0;i<rows.length;i++){ if(rows[i].querySelector('label').title===k) return rows[i]; } return null; };
  var r=pick('numSize'); var rg=r.querySelector('input[type=range]');
  rg.value=52; rg.dispatchEvent(new Event('input',{bubbles:true}));
  var r2=pick('hdrGap'); var rg2=r2.querySelector('input[type=range]');
  rg2.value=21; rg2.dispatchEvent(new Event('input',{bubbles:true}));
  return 'set 52 / 21';
})()`;

const READ = `
(function(){
  var rows=[].slice.call(document.querySelectorAll('#plist .prow'));
  var pick=function(k){ for(var i=0;i<rows.length;i++){ if(rows[i].querySelector('label').title===k) return rows[i]; } return null; };
  var raw=localStorage.getItem('wordnote_reg_v1');
  return JSON.stringify({
    numSizeDom: pick('numSize').querySelector('input[type=number]').value,
    hdrGapDom: pick('hdrGap').querySelector('input[type=number]').value,
    numSizeVar: document.getElementById('phone').style.getPropertyValue('--p-numSize'),
    storeLen: raw? raw.length : 0,
    storeHas52: raw? raw.indexOf('"numSize":52')>=0 : false
  });
})()`;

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
  const ev = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result.value;

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(1800);

  console.log('改参数：' + await ev(SET));
  await sleep(600);
  console.log('刷新前：' + await ev(READ));

  await send('Page.reload', { ignoreCache: false });
  await sleep(2200);
  console.log('刷新后：' + await ev(READ));

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
