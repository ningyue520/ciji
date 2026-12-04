/* 量装饰图尺寸 + 底部/顶部连续纯白（或全透明）的行数，用于确定裁切常量。
   用法：node _probe_deco2.js <webp路径> */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const IMG = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const PORT = 9960 + Math.floor(Math.random() * 30);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_pd2_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT, 'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(200);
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
  await send('Page.enable'); await send('Runtime.enable');
  await send('Page.navigate', { url: 'file:///D:/软件实现/单词记忆软件/改进/_blank.html' });
  await sleep(400);

  const expr = `(async()=>{
    var url=${JSON.stringify(IMG)};
    var im=new Image(); im.src=url; await im.decode();
    var c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight;
    var g=c.getContext('2d'); g.drawImage(im,0,0);
    var D=g.getImageData(0,0,c.width,c.height).data;
    function blankRow(y){ for(var x=0;x<c.width;x++){ var i=(y*c.width+x)*4;
      var a=D[i+3]; if(a>10 && !(D[i]>248&&D[i+1]>248&&D[i+2]>248)) return false; } return true; }
    var wb=0; for(var y=c.height-1;y>=0;y--){ if(blankRow(y)) wb++; else break; }
    var wt=0; for(var y=0;y<c.height;y++){ if(blankRow(y)) wt++; else break; }
    var firstInk=-1; for(var y=0;y<c.height;y++){ if(!blankRow(y)){ firstInk=y; break; } }
    var lastInk=-1; for(var y=c.height-1;y>=0;y--){ if(!blankRow(y)){ lastInk=y; break; } }
    return JSON.stringify({w:c.width,h:c.height,blankBottom:wb,blankTop:wt,firstInk:firstInk,lastInk:lastInk});
  })()`;
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  console.log(process.argv[2], '->', r.result.value || JSON.stringify(r));
  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
