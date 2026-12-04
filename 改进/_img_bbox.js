/* 区域墨迹包围盒：找一块区域里"深色像素"的 bbox（2026-10-28）
   用法：node 改进/_img_bbox.js <图> <x0> <y0> <x1> <y1> [阈值=150] [缩放=1]
   坐标是原图像素。输出 bbox 的 px 与 dp（÷3，按用户手机 DPR 3 换算） */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [IMG, X0, Y0, X1, Y1] = process.argv.slice(2, 7);
const TH = parseInt(process.argv[7] || '150', 10);
const DPR = parseFloat(process.argv[8] || '3');
if (!IMG) { console.error('用法: node _img_bbox.js <图> x0 y0 x1 y1 [阈值] [dpr]'); process.exit(1); }
const PORT = 9433;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var W=img.naturalWidth,H=img.naturalHeight;
      var cv=document.createElement('canvas'); cv.width=W; cv.height=H;
      var cx=cv.getContext('2d',{willReadFrequently:true});
      cx.drawImage(img,0,0);
      var x0=Math.max(0,${X0}),y0=Math.max(0,${Y0}),x1=Math.min(W,${X1}),y1=Math.min(H,${Y1});
      var d=cx.getImageData(x0,y0,x1-x0,y1-y0).data;
      var w=x1-x0;
      var minX=1e9,minY=1e9,maxX=-1,maxY=-1,n=0;
      for(var y=0;y<y1-y0;y++){
        for(var x=0;x<w;x++){
          var i=(y*w+x)*4;
          var lum=(d[i]*299+d[i+1]*587+d[i+2]*114)/1000;
          if(lum<${TH}){ n++;
            if(x<minX)minX=x; if(x>maxX)maxX=x;
            if(y<minY)minY=y; if(y>maxY)maxY=y; }
        }
      }
      if(!n){ res({ok:false,msg:'区域内没有深色像素'}); return; }
      res({ok:true,W:W,H:H,n:n,
        box:[minX+x0,minY+y0,maxX+x0,maxY+y0],
        w:maxX-minX+1,h:maxY-minY+1});
    };
    img.onerror=function(){res({ok:false,msg:'load fail'});};
    img.src=window.__s;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_bbox_' + Date.now());
  const work = path.join(os.tmpdir(), 'bbox_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const local = path.join(work, 'src' + (path.extname(IMG) || '.png'));
  fs.copyFileSync(IMG, local);
  const pageHtml = path.join(work, 'index.html');
  fs.writeFileSync(pageHtml, '<!doctype html><meta charset=utf-8><body></body>');
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT, toUrl(pageHtml)], { stdio: 'ignore' });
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
  ws.onmessage = ev => { const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); } };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Runtime.evaluate', { expression: 'window.__s=' + JSON.stringify(toUrl(local)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v.ok) { console.error('失败:', v.msg); }
  else {
    console.log('图像', v.W + 'x' + v.H, '深色像素', v.n);
    console.log('bbox px  x:' + v.box[0] + '..' + v.box[2] + '  y:' + v.box[1] + '..' + v.box[3] +
                '  宽' + v.w + ' 高' + v.h);
    console.log('bbox dp  宽' + (v.w / DPR).toFixed(1) + ' 高' + (v.h / DPR).toFixed(1) +
                '  x0=' + (v.box[0] / DPR).toFixed(1) + ' y0=' + (v.box[1] / DPR).toFixed(1));
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
