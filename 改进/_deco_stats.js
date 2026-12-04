/* 装饰图逐行统计（2026-10-27）
   目的：找出 deco_ink 底部纯白带的高度、deco_mecha 顶部纯背景的高度，
   为「裁掉白带 + 把两张图统一到相同比例」提供依据。
   用法：node 改进/_deco_stats.js */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const PORT = 9377;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const EXPR = `
(async function(){
  async function stats(f){
    var im=new Image(); im.src=f; await new Promise((r,j)=>{ im.onload=r; im.onerror=j; });
    var W=im.naturalWidth, H=im.naturalHeight;
    var c=document.createElement("canvas"); c.width=W; c.height=H;
    var g=c.getContext("2d"); g.drawImage(im,0,0);
    var rows=[];
    for(var y=0;y<H;y+=4){
      var d=g.getImageData(0,y,W,1).data, n=W;
      var white=0, dark=0, sum=0;
      for(var i=0;i<d.length;i+=4){
        var r=d[i],gg=d[i+1],b=d[i+2],a=d[i+3];
        if(a>250 && r>248 && gg>248 && b>248) white++;
        if(a>250 && r<40 && gg<40 && b<40) dark++;
        sum += (r*0.299+gg*0.587+b*0.114);
      }
      rows.push({y:y, whitePct:Math.round(white/n*100), darkPct:Math.round(dark/n*100), lum:Math.round(sum/n)});
    }
    return {file:f, w:W, h:H, rows:rows};
  }
  return [await stats("deco_ink.webp"), await stats("deco_mecha.webp")];
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_stats_' + Date.now());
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
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => { const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); } };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');
  await sleep(1200);
  const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true, awaitPromise: true });
  const val = r.result.value;
  if (!val) { console.log(JSON.stringify(r)); process.exit(1); }
  for (const img of val) {
    console.log('==', img.file, img.w + 'x' + img.h, 'ratio', (img.w / img.h).toFixed(2));
    console.log(img.rows.map(x => x.y + ':' + x.lum + '/w' + x.whitePct + '/d' + x.darkPct).join('  '));
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
