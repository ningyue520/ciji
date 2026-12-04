/* 深色装饰贴图后处理：抹掉右下角水印 → cover 缩放到目标尺寸 → 输出 webp。
   环境没有 PIL，所以走 Edge CDP + canvas（与 _crop_img.js 同一套路）。
   用法：node 改进/_deco_from_png.js <in.png> <out.webp> <W> <H> [wmX0] [wmY0]
   抹水印区域固定为「右下角」，由 wmX0/wmY0 两个比例控制起点（默认 0.88 / 0.93）。
   填充方式：取该区域上沿一条的平均色 + 图片最底一条的平均色，竖向渐变填满
   —— 背景是平滑暗渐变，这样抹完看不出补丁（比填纯色安全，不会出现色块）。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const args = process.argv.slice(2);
if (args.length < 4) { console.error('用法: node _deco_from_png.js <in.png> <out.webp> <W> <H> [wmX0] [wmY0]'); process.exit(1); }
const [IMG, OUT, TW, TH] = args;
const WX = args[4] ? parseFloat(args[4]) : 0.88;
const WY = args[5] ? parseFloat(args[5]) : 0.93;
const PORT = 9421;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var W=img.naturalWidth, H=img.naturalHeight;
      var cv=document.createElement('canvas'); cv.width=W; cv.height=H;
      var cx=cv.getContext('2d');
      cx.drawImage(img,0,0);
      /* 1) 抹水印：先量上沿 6px 与最底 6px 的平均色 */
      var x0=Math.round(W*${WX}), y0=Math.round(H*${WY});
      function avgRow(y,h){
        var d=cx.getImageData(x0,y,W-x0,h).data, r=0,g=0,b=0,n=0;
        for(var i=0;i<d.length;i+=4){ r+=d[i]; g+=d[i+1]; b+=d[i+2]; n++; }
        return [Math.round(r/n),Math.round(g/n),Math.round(b/n)];
      }
      var top=avgRow(Math.max(0,y0-8),6), bot=avgRow(H-6,6);
      var gr=cx.createLinearGradient(0,y0,0,H);
      gr.addColorStop(0,'rgb('+top.join(',')+')');
      gr.addColorStop(1,'rgb('+bot.join(',')+')');
      cx.fillStyle=gr; cx.fillRect(x0,y0,W-x0,H-y0);
      /* 2) cover 缩放到目标尺寸 */
      var tw=${TW}, th=${TH};
      var k=Math.max(tw/W, th/H);
      var dw=Math.round(W*k), dh=Math.round(H*k);
      var out=document.createElement('canvas'); out.width=tw; out.height=th;
      var ox=out.getContext('2d');
      ox.imageSmoothingEnabled=true; ox.imageSmoothingQuality='high';
      ox.drawImage(cv, Math.round((tw-dw)/2), Math.round((th-dh)/2), dw, dh);
      res({ok:true, nw:W, nh:H, patch:[x0,y0,W-x0,H-y0], top:top, bot:bot, data:out.toDataURL('image/webp',0.93)});
    };
    img.onerror=function(){ res({ok:false, err:'load fail'}); };
    img.src=window.__src;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_deco_' + Date.now());
  const work = path.join(os.tmpdir(), 'decosrc_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const local = path.join(work, 'src' + (path.extname(IMG) || '.png'));
  fs.copyFileSync(IMG, local);
  const pageHtml = path.join(work, 'index.html');
  fs.writeFileSync(pageHtml, '<!doctype html><meta charset=utf-8><body></body>');
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    toUrl(pageHtml)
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
  await send('Runtime.evaluate', { expression: 'window.__src=' + JSON.stringify(toUrl(local)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v || !v.ok) { console.error('处理失败', v); proc.kill(); process.exit(1); }
  const buf = Buffer.from(v.data.split(',')[1], 'base64');
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, buf);
  console.log('原图', v.nw + 'x' + v.nh, '| 抹水印区', v.patch.join(','), '| 上沿', v.top.join('/'), '底沿', v.bot.join('/'));
  console.log('→', OUT, buf.length, 'bytes', TW + 'x' + TH);
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
