/* 首页版式全量快照（2026-10-27）：把 view-home 里每个可见元素的
   类名 + 位置尺寸 dump 成 JSON，用于「改前 vs 改后」逐行比对，
   证明除装饰条外没有任何排版位移。
   用法：node 改进/_probe_layout.js [宽] [高] [主题] [out.json] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '804', 10);
const THEME = process.argv[4] || 'light';
const OUTJ = process.argv[5] || '';
const OUTP = process.argv[6] || '';
const PORT = 9413;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const PROBE = `
(function(){
  try{ settings.theme=${JSON.stringify(THEME)}; applyTheme(); }catch(e){}
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  renderHome();
  var rows=[];
  var root=document.getElementById("view-home");
  var all=[document.getElementById("mobileHeader"), document.querySelector(".tabbar")].concat([].slice.call(root.querySelectorAll("*")));
  all.forEach(function(el){
    if(!el || !el.getBoundingClientRect) return;
    var r=el.getBoundingClientRect();
    if(r.width<1 || r.height<1) return;
    var cs=getComputedStyle(el);
    if(cs.display==="none" || cs.visibility==="hidden" || cs.opacity==="0") return;
    var cls=(el.className||"").toString().split(" ").filter(Boolean)[0]||"";
    var own="";
    for(var i=0;i<el.childNodes.length;i++){
      var n=el.childNodes[i];
      if(n.nodeType===3) own+=n.nodeValue;
    }
    own=own.replace(/\\s+/g," ").trim().slice(0,16);
    rows.push({
      t:el.tagName.toLowerCase()+(cls?"."+cls:""),
      x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height),
      fs:cs.fontSize, txt:own
    });
  });
  return rows;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_layout_' + Date.now());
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
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  const rows = r.result.value || [];
  if (OUTJ) fs.writeFileSync(OUTJ, JSON.stringify(rows, null, 0));
  if (OUTP) {
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP, Buffer.from(shot.data, 'base64'));
  }
  console.log('元素数', rows.length, OUTJ ? '→ ' + OUTJ : '');
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
