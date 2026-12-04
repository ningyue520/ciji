/* 生成 App 图标（2026-10-27）：不依赖 PIL/ffmpeg，用 Edge headless + canvas 裁剪/圆角/缩放。
   用法：node 改进/_make_icon.js <原图绝对路径>
   产出：改进/图标/icon_1024.png（母版） + mpdi/hdpi/xhdpi/xxhdpi/xxxhdpi 五个 ic_launcher.png
   原图边界（1920×1920 版）：面板 x 227..1691 (w1464)、y 219..1699 (h1480)、圆角 r≈235 → 16.05% */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const ROOT = 'D:/软件实现/单词记忆软件/下方中文释义版/壳工程/app/src/main/res';
const OUTDIR = 'D:/软件实现/单词记忆软件/改进/图标';
const IMG = process.argv[2];
if (!IMG) { console.error('用法: node _make_icon.js <图片>'); process.exit(1); }
const PORT = 9412;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

// 源裁剪比例（按 1920 归一）
const SX = 227 / 1920, SY = 219 / 1920, SW = 1464 / 1920, SH = 1480 / 1920;
const RATIO = 0.1605;           // 圆角半径 / 边长
const SIZES = [[48, 'mipmap-mdpi'], [72, 'mipmap-hdpi'], [96, 'mipmap-xhdpi'], [144, 'mipmap-xxhdpi'], [192, 'mipmap-xxxhdpi']];

const EXPR = `(function(){
  return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var W=img.naturalWidth,H=img.naturalHeight;
      var sx=Math.round(W*${SX}), sy=Math.round(H*${SY});
      var sw=Math.round(W*${SW}), sh=Math.round(H*${SH});
      /* 母版 1024 */
      var m=document.createElement('canvas'); m.width=1024; m.height=1024;
      var mx=m.getContext('2d');
      mx.imageSmoothingEnabled=true; mx.imageSmoothingQuality='high';
      mx.drawImage(img, sx, sy, sw, sh, 0, 0, 1024, 1024);
      /* 圆角遮罩：destination-in 只留圆角矩形内 */
      var r=Math.round(1024*${RATIO});
      mx.globalCompositeOperation='destination-in';
      mx.beginPath();
      if (mx.roundRect) { mx.roundRect(0,0,1024,1024,r); }
      else {
        mx.moveTo(r,0); mx.lineTo(1024-r,0); mx.quadraticCurveTo(1024,0,1024,r);
        mx.lineTo(1024,1024-r); mx.quadraticCurveTo(1024,1024,1024-r,1024);
        mx.lineTo(r,1024); mx.quadraticCurveTo(0,1024,0,1024-r);
        mx.lineTo(0,r); mx.quadraticCurveTo(0,0,r,0); mx.closePath();
      }
      mx.fillStyle='#fff'; mx.fill();
      mx.globalCompositeOperation='source-over';

      var out={ok:true, src:{sx:sx,sy:sy,sw:sw,sh:sh}, r:r, files:{}, tw:0, th:0};
      out.files['icon_1024']=m.toDataURL('image/png');
      /* 逐级折半缩到目标尺寸，质量比一步到位好 */
      var SIZES=${JSON.stringify(SIZES)};
      SIZES.forEach(function(it){
        var target=it[0], cur=m;
        while (cur.width/2 >= target) {
          var cv=document.createElement('canvas');
          cv.width=Math.round(cur.width/2); cv.height=Math.round(cur.height/2);
          var cx=cv.getContext('2d'); cx.imageSmoothingEnabled=true; cx.imageSmoothingQuality='high';
          cx.drawImage(cur,0,0,cv.width,cv.height);
          cur=cv;
        }
        if (cur.width!==target) {
          var cv2=document.createElement('canvas'); cv2.width=target; cv2.height=target;
          var cx2=cv2.getContext('2d'); cx2.imageSmoothingEnabled=true; cx2.imageSmoothingQuality='high';
          cx2.drawImage(cur,0,0,target,target);
          cur=cv2;
        }
        out.files['ic_launcher_'+target]=cur.toDataURL('image/png');
      });
      res(out);
    };
    img.onerror=function(){res({ok:false});};
    img.src=window.__s;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_icon_' + Date.now());
  const work = path.join(os.tmpdir(), 'iconsrc_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  fs.mkdirSync(OUTDIR, { recursive: true });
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
  if (!v || !v.ok) { console.error('生成失败', v); proc.kill(); process.exit(1); }
  console.log('源裁剪', JSON.stringify(v.src), '圆角半径', v.r);

  const write = (name, data) => {
    const buf = Buffer.from(data.split(',')[1], 'base64');
    fs.writeFileSync(path.join(OUTDIR, name + '.png'), buf);
    return buf.length;
  };
  console.log('母版 icon_1024.png', write('icon_1024', v.files['icon_1024']), 'bytes');
  SIZES.forEach(([sz, dir]) => {
    const n = write('ic_launcher_' + sz, v.files['ic_launcher_' + sz]);
    const dest = path.join(ROOT, dir, 'ic_launcher.png');
    fs.copyFileSync(path.join(OUTDIR, 'ic_launcher_' + sz + '.png'), dest);
    console.log(String(sz).padStart(3) + 'px →', dir, n, 'bytes');
  });
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
