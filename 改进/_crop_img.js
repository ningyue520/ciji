/* 图片局部放大（2026-10-27）：不依赖 PIL/ffmpeg，用 Edge CDP + canvas 裁剪。
   用法：node 改进/_crop_img.js <图片绝对路径> <x比例> <y比例> <w比例> <h比例> <放大倍数> <输出png>
   比例都是 0~1。例：node 改进/_crop_img.js D:/a.jpg 0 0.74 1 0.26 2 D:/out.png */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const args = process.argv.slice(2);
if (args.length < 7) { console.error('参数不足'); process.exit(1); }
const [IMG, X, Y, W, H, SCALE, OUT] = args;
const PORT = 9401;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var sw=Math.round(img.naturalWidth*${X}), sh=Math.round(img.naturalHeight*${Y});
      var cw=Math.round(img.naturalWidth*${W}), ch=Math.round(img.naturalHeight*${H});
      var k=${SCALE};
      var cv=document.createElement('canvas');
      cv.width=Math.round(cw*k); cv.height=Math.round(ch*k);
      var cx=cv.getContext('2d');
      cx.imageSmoothingQuality='high';
      cx.drawImage(img, sw, sh, cw, ch, 0, 0, cv.width, cv.height);
      res({ok:true, nw:img.naturalWidth, nh:img.naturalHeight, data:cv.toDataURL('image/png')});
    };
    img.onerror=function(){ res({ok:false, err:'load fail'}); };
    img.src=window.__cropSrc;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_crop_' + Date.now());
  /* file:// 直接给 about:blank 加载图片会被跨源拦掉，先复制到临时目录拼一个同源 html */
  const work = path.join(os.tmpdir(), 'cropsrc_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const ext = path.extname(IMG) || '.png';
  const local = path.join(work, 'src' + ext);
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
  await send('Runtime.evaluate', { expression: 'window.__cropSrc=' + JSON.stringify(toUrl(local)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v || !v.ok) { console.error('裁剪失败', v); proc.kill(); process.exit(1); }
  fs.writeFileSync(OUT, Buffer.from(v.data.split(',')[1], 'base64'));
  console.log('原图', v.nw + 'x' + v.nh, '→ 已保存', OUT);
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
