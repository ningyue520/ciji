/* 设置页探针：渲染 #view-settings，量说明文字字号/颜色，并截图。
   用法：node _probe_set.js [宽] [高] [主题] [输出png] */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '780', 10);
const THEME = process.argv[4] || 'light';
const OUT = process.argv[5] || path.join(__dirname, '_set.png');
const SCROLL = parseFloat(process.argv[6] || '0');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9500 + Math.floor(Math.random() * 400);
const HTML = 'file:///' + path.resolve(__dirname, '../下方中文释义版/源码/词记主程序.html').replace(/\\/g, '/');

const sleep = ms => new Promise(r => setTimeout(r, ms));

const PROBE = `(function(){
  try{
    /* 开屏覆盖层：4 秒才 faded，不隐藏就会把整页盖住 */
    ["wnSplash","scrInk","scrTech"].forEach(function(id){
      var e=document.getElementById(id); if(e){ e.style.display="none"; e.classList.remove("play"); }
    });
    settings.theme=${JSON.stringify(THEME)};
    if(settings.theme==='navy') settings.theme='navy';
    /* 音量滑块预览用：VOL=70 就把存档值改成 70 再渲染（不落盘） */
    var _v=${JSON.stringify(process.env.VOL || '')};
    if(_v!==''){ settings.sfxVol=Number(_v); }
    applyTheme();
    currentView="settings";
    document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-settings"); });
    if(typeof renderSettings==="function") renderSettings();
    var hdr=document.getElementById("mobileHeader");
    if(hdr){ hdr.classList.remove("has-back"); }
    var d=document.getElementById("mhTitle"); if(d) d.textContent="设置";
    var out=[];
    var sec=document.getElementById("view-settings");
    sec.querySelectorAll("details").forEach(function(d){ d.open=true; });
    var area=document.getElementById("deckArea");
    if(${SCROLL}<0){
      /* -1：滚到「音效音量」那一行（新控件定位用） */
      var vr=document.getElementById("sfxVol");
      if(vr){ var vrow=vr.parentNode.parentNode; if(vrow) vrow.scrollIntoView({block:"center"}); }
    } else if(${SCROLL}>0){
      var rows0=sec.querySelectorAll(".set-row, .panel, details");
      var idx=Math.min(rows0.length-1, Math.floor(rows0.length*${SCROLL}));
      if(rows0[idx]) rows0[idx].scrollIntoView({block:"start"});
    }
    var descs=sec.querySelectorAll(".s-desc");
    var r0=descs[0]?descs[0].getBoundingClientRect():{width:0};
    var cs0=descs[0]?getComputedStyle(descs[0]):null;
    var bad=[];
    sec.querySelectorAll(".set-row").forEach(function(r,i){
      var l=r.firstElementChild, rt=r.lastElementChild;
      if(!l||!rt||l===rt) return;
      var lr=l.getBoundingClientRect(), rr=rt.getBoundingClientRect();
      if(lr.right>rr.left+0.5) bad.push(i+":"+Math.round(lr.right-rr.left)+":"+((l.querySelector(".s-label")||{}).textContent||"?"));
      if(rr.height>60) bad.push("row"+i+"右控件高"+Math.round(rr.height));
    });
    return JSON.stringify({
      说明条数: descs.length,
      说明字号: cs0?cs0.fontSize:null,
      说明不透明度: cs0?cs0.opacity:null,
      首条宽: Math.round(r0.width),
      重叠行: bad,
      横向溢出: document.documentElement.scrollWidth - document.documentElement.clientWidth
    });
  }catch(e){ return "EXC:"+e.message; }
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_set_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    `--window-size=${W},${H}`,
    HTML
  ], { stdio: 'ignore' });

  let list = [];
  for (let i = 0; i < 40; i++) {
    await sleep(300);
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      list = await r.json();
      if (list.some(t => t.type === 'page' && t.webSocketDebuggerUrl)) break;
    } catch (e) { }
  }
  const page = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
  if (!page) { console.log('连不上 CDP'); proc.kill(); process.exit(1); }

  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const pend = new Map();
  const send = (method, params) => new Promise(res => {
    const i = ++id; pend.set(i, res);
    ws.send(JSON.stringify({ id: i, method, params: params || {} }));
  });
  ws.addEventListener('message', ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); }
  });
  await new Promise(r => ws.addEventListener('open', r));

  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(1200);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log(r.result.value);
  await sleep(500);
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT, W + 'x' + H);
  proc.kill();
  process.exit(0);
})();
