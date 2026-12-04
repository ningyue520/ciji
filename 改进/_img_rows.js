/* 逐行平均色 + 跳变检测：判断截图里各区块的像素边界（2026-10-28）
   用法：node 改进/_img_rows.js <图片> [起始y比例] [结束y比例]
   输出：每 step 行的平均 RGB，以及相邻行平均色差 > 阈值的"边界行" */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const IMG = process.argv[2];
const Y0 = parseFloat(process.argv[3] || '0');
const Y1 = parseFloat(process.argv[4] || '1');
const X0 = parseFloat(process.argv[5] || '0');
const X1 = parseFloat(process.argv[6] || '1');
if (!IMG) { console.error('用法: node _img_rows.js <图片> [y0] [y1]'); process.exit(1); }
const PORT = 9432;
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
      var d=cx.getImageData(0,0,W,H).data;
      function rowMean(y){
        var r=0,g=0,b=0,n=0;
        for(var x=Math.max(1,XA);x<Math.min(W-1,XB);x+=2){var i=(y*W+x)*4;r+=d[i];g+=d[i+1];b+=d[i+2];n++;}
        return [r/n,g/n,b/n];
      }
      var ys=[],y0=Math.round(H*${Y0}),y1=Math.round(H*${Y1});
      var XA=Math.round(W*${X0}), XB=Math.round(W*${X1});
      for(var y=y0;y<y1;y++) ys.push([y,rowMean(y)]);
      var edges=[];
      for(var k=1;k<ys.length;k++){
        var a=ys[k-1][1],b=ys[k][1];
        var dd=Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])+Math.abs(a[2]-b[2]);
        if(dd>18) edges.push([ys[k][0], Math.round(dd), Math.round(b[0])+','+Math.round(b[1])+','+Math.round(b[2])]);
      }
      /* 每 8 行抽样打印 */
      var samp=[];
      for(var k=0;k<ys.length;k+=8) samp.push([ys[k][0],Math.round(ys[k][1][0])+','+Math.round(ys[k][1][1])+','+Math.round(ys[k][1][2])]);
      res({W:W,H:H,y0:y0,y1:y1,samp:samp,edges:edges});
    };
    img.onerror=function(){res({ok:false});};
    img.src=window.__s;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_rows_' + Date.now());
  const work = path.join(os.tmpdir(), 'rows_' + Date.now());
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
  console.log('尺寸', v.W + 'x' + v.H, '扫描 y', v.y0 + '..' + v.y1);
  console.log('边界行(y:色差:该行颜色)');
  console.log(v.edges.map(e => e[0] + ':' + e[1] + ':' + e[2]).join('  '));
  console.log('抽样(y:rgb)');
  console.log(v.samp.map(s => s[0] + ':' + s[1]).join('  '));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
