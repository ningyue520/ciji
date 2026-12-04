/* 两张 PNG 的像素差异对比（2026-10-27）
   用途：验证「系统字体 1.0 倍 vs 1.5 倍」两次截图是否完全一致
        —— 一致就说明 App 的字号确实不跟系统字体走了。
   做法：Edge headless 打开 file:// 页面（否则 canvas 被污染读不出像素），
        把两张图 drawImage 到同一尺寸 canvas，逐像素算平均绝对差与差异包围盒。
   用法：node 改进/_imgdiff.js a.png b.png
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const A = path.resolve(process.argv[2]).replace(/\\/g, '/');
const B = path.resolve(process.argv[3]).replace(/\\/g, '/');
const PORT = 9377;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const HTMLREF = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';

const PROBE = `
(async function(){
  function load(src){
    return new Promise(function(res,rej){
      var im=new Image(); im.onload=function(){res(im);}; im.onerror=function(){rej('load fail '+src);};
      im.src=src+'?t='+Date.now();
    });
  }
  var a=await load(${JSON.stringify('file:///' + A)});
  var b=await load(${JSON.stringify('file:///' + B)});
  var w=Math.min(a.naturalWidth,b.naturalWidth), h=Math.min(a.naturalHeight,b.naturalHeight);
  var c1=document.createElement('canvas'), c2=document.createElement('canvas');
  c1.width=c2.width=w; c1.height=c2.height=h;
  var g1=c1.getContext('2d'), g2=c2.getContext('2d');
  g1.drawImage(a,0,0); g2.drawImage(b,0,0);
  var d1=g1.getImageData(0,0,w,h).data, d2=g2.getImageData(0,0,w,h).data;
  var sum=0, big=0, minX=1e9,minY=1e9,maxX=-1,maxY=-1;
  for(var y=0;y<h;y++){
    for(var x=0;x<w;x++){
      var i=(y*w+x)*4;
      var dd=Math.abs(d1[i]-d2[i])+Math.abs(d1[i+1]-d2[i+1])+Math.abs(d1[i+2]-d2[i+2]);
      sum+=dd;
      if(dd>60){ big++;
        if(x<minX)minX=x; if(x>maxX)maxX=x; if(y<minY)minY=y; if(y>maxY)maxY=y; }
    }
  }
  var n=w*h;
  return {size:[a.naturalWidth,a.naturalHeight,b.naturalWidth,b.naturalHeight],
          meanAbsPerPx:+(sum/n).toFixed(2),
          diffPct:+(big/n*100).toFixed(3),
          bbox: maxX<0?null:{x:minX,y:minY,w:maxX-minX+1,h:maxY-minY+1}};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_diff_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=800,900', HTMLREF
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
  await sleep(900);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) console.error('异常:', JSON.stringify(r.exceptionDetails).slice(0, 400));
  else console.log(JSON.stringify(r.result.value, null, 1));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
