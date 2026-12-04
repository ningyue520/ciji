/* 图标素材探针：加载图片，沿中线/边角打印 RGB，便于判断图标实际边界。
   用法：node 改进/_px_scan.js <图片绝对路径> */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const IMG = process.argv[2];
if (!IMG) { console.error('用法: node _px_scan.js <图片>'); process.exit(1); }
const PORT = 9411;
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
      function px(x,y){var d=cx.getImageData(x,y,1,1).data;return [d[0],d[1],d[2]];}
      var out={W:W,H:H,row:[],col:[],corner:{}};
      for(var x=0;x<W;x+=16){ out.row.push([x].concat(px(x,Math.floor(H/2)))); }
      for(var y=0;y<H;y+=16){ out.col.push([y].concat(px(Math.floor(W/2),y))); }
      [['tl',4,4],['tr',W-5,4],['bl',4,H-5],['br',W-5,H-5],['wm',W-60,H-40]].forEach(function(p){
        out.corner[p[0]]=px(p[1],p[2]);
      });
      function scan(name,fn,a,b,st){var r=[];for(var v=a;v<=b;v+=st){var q=fn(v);r.push([v,q[0],q[1],q[2]]);}out[name]=r;}
      function isBlue(x,y){var c=px(x,y);return (c[1]-c[0])>45&&c[2]>200;}
      function topAt(x){for(var y=120;y<600;y++){if(isBlue(x,y))return y;}return -1;}
      function leftAt(y){for(var x=120;x<600;x++){if(isBlue(x,y))return x;}return -1;}
      out.trace=[];for(var tx=228;tx<=700;tx+=8){out.trace.push([tx,topAt(tx)]);}
      out.traceL=[];for(var ty=220;ty<=700;ty+=8){out.traceL.push([ty,leftAt(ty)]);}
      scan('L',function(v){return px(v,Math.floor(H/2));},200,290,4);
      scan('R',function(v){return px(v,Math.floor(H/2));},1640,1730,4);
      scan('T',function(v){return px(Math.floor(W/2),v);},180,300,4);
      scan('B',function(v){return px(Math.floor(W/2),v);},1640,1760,4);
      res(out);
    };
    img.onerror=function(){res({ok:false});};
    img.src=window.__s;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_px_' + Date.now());
  const work = path.join(os.tmpdir(), 'pxsrc_' + Date.now());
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
  console.log('尺寸', v.W + 'x' + v.H);
  console.log('四角', JSON.stringify(v.corner));
  console.log('中线行 y=' + Math.floor(v.H / 2));
  console.log(v.row.map(a => a[0] + ':' + a[1] + ',' + a[2] + ',' + a[3]).join('  '));
  console.log('顶边轨迹 tx:topY = '+v.trace.map(function(a){return a[0]+':'+a[1];}).join(' '));
  console.log('左边轨迹 ty:leftX = '+v.traceL.map(function(a){return a[0]+':'+a[1];}).join(' '));
  ['L','R','T','B'].forEach(function(k){
    console.log(k+' 细扫: '+v[k].map(function(a){return a[0]+':'+a[1]+','+a[2]+','+a[3];}).join('  '));
  });
  console.log('中线列 x=' + Math.floor(v.W / 2));
  console.log(v.col.map(a => a[0] + ':' + a[1] + ',' + a[2] + ',' + a[3]).join('  '));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
