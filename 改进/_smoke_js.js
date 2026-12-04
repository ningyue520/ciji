/* 冒烟：加载主程序，收集 JS 异常，并核对 2026-10-27 两处改动的实际生效值。
   用法：node 改进/_smoke_js.js */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const PORT = 9381;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const EXPR = `(function(){
  var out={};
  out.voiceWarn=typeof voiceWarn;
  out.sentWarnAt=typeof (window.sentWarnAt);
  out.realWarned=typeof (window.realWarned);
  var img=document.querySelector(".hf-deco img");
  out.decoCls=img?img.className:null;
  out.decoTransform=img?getComputedStyle(img).transform:null;
  out.decoRect=img?JSON.stringify(img.getBoundingClientRect()):null;
  out.decoBox=document.querySelector(".hf-deco")?JSON.stringify(document.querySelector(".hf-deco").getBoundingClientRect()):null;
  return out;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_smoke_' + Date.now());
  const proc = spawn(EDGE, ['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
    '--allow-file-access-from-files','--hide-scrollbars','--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT,'--window-size=400,900', HTML], { stdio: 'ignore' });
  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const errs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(dd.params.exceptionDetails.text || dd.params.exceptionDetails));
    if (dd.method === 'Log.entryAdded' && dd.params.entry.level === 'error') errs.push(dd.params.entry.text);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Log.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 360, height: 616, deviceScaleFactor: 2, mobile: true });
  await sleep(2200);
  const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true });
  console.log(JSON.stringify(r.result.value, null, 1));
  console.log('JS 错误数:', errs.length, errs.slice(0, 5));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
