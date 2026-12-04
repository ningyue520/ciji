/* 裁图 + 放大（2026-10-28）：把截图的一块区域裁出来单独存，方便放大看细节
   用法：node 改进/_crop.js <图片> <左> <上> <宽> <高> <输出> [放大倍数]
   例：  node 改进/_crop.js shot.jpg 0 1800 1080 400 _crop_deco.png 2
   说明：本机没有 PIL/ImageMagick，只能靠 Edge headless + canvas 出图 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [IMG, L, T, W, H, OUT, SC] = process.argv.slice(2);
if (!IMG || !OUT) { console.error('用法: node _crop.js <图片> <左> <上> <宽> <高> <输出> [倍数]'); process.exit(1); }
const SCALE = parseFloat(SC || '2');
const PORT = 9441;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_crop_' + Date.now());
  const work = path.join(os.tmpdir(), 'crop_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const local = path.join(work, 'src' + (path.extname(IMG) || '.png'));
  fs.copyFileSync(IMG, local);
  const pageHtml = path.join(work, 'index.html');
  fs.writeFileSync(pageHtml, '<!doctype html><meta charset=utf-8><body style="margin:0;background:#fff"><canvas id=c></canvas></body>');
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
  const expr = `(function(){return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var W=${W}, H=${H}, S=${SCALE};
      var cv=document.getElementById('c');
      cv.width=W*S; cv.height=H*S;
      var cx=cv.getContext('2d');
      cx.imageSmoothingEnabled=true; cx.imageSmoothingQuality='high';
      cx.drawImage(img, ${L}, ${T}, W, H, 0, 0, W*S, H*S);
      res({w:cv.width,h:cv.height,iw:img.naturalWidth,ih:img.naturalHeight});
    };
    img.onerror=function(){res({ok:false})};
    img.src=window.__s;
  })})()`;
  await send('Runtime.evaluate', { expression: 'window.__s=' + JSON.stringify(toUrl(local)) });
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v || v.ok === false) { console.error('图片加载失败', JSON.stringify(v)); proc.kill(); process.exit(1); }
  console.log('原图', v.iw + 'x' + v.ih, '→ 输出', v.w + 'x' + v.h);
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: v.w, height: v.h, scale: 1 } });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已写入', OUT, fs.statSync(OUT).size, '字节');
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
