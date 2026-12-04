/* 两张图并排/堆叠对比（2026-10-29）：各自缩放到同宽后垂直拼接，便于肉眼比对样式。
   用法：node _stack_img.js <图1> <图2> <输出png> [宽度=900] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [A, B, OUT, WIDTH] = process.argv.slice(2);
if (!A || !B || !OUT) { console.error('用法: node _stack_img.js 图1 图2 输出 [宽]'); process.exit(1); }
const CW = parseInt(WIDTH || '900', 10);
const PORT = 9441;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    function load(src){return new Promise(function(ok,no){var i=new Image();i.onload=function(){ok(i)};i.onerror=no;i.src=src;});}
    Promise.all([load(window.__a),load(window.__b)]).then(function(im){
      var a=im[0],b=im[1];
      var w=${CW};
      var ha=Math.round(a.naturalHeight*w/a.naturalWidth);
      var hb=Math.round(b.naturalHeight*w/b.naturalWidth);
      var pad=18;
      var cv=document.createElement('canvas'); cv.width=w; cv.height=ha+hb+pad*3;
      var cx=cv.getContext('2d');
      cx.fillStyle='#000'; cx.fillRect(0,0,cv.width,cv.height);
      cx.imageSmoothingQuality='high';
      cx.drawImage(a,0,pad,w,ha);
      cx.drawImage(b,0,pad*2+ha,w,hb);
      res({ok:true,data:cv.toDataURL('image/png'),w:w,h:cv.height});
    }).catch(function(e){res({ok:false,err:String(e)})});
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_st_' + Date.now());
  const work = path.join(os.tmpdir(), 'stsrc_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const la = path.join(work, 'a' + path.extname(A));
  const lb = path.join(work, 'b' + path.extname(B));
  fs.copyFileSync(A, la); fs.copyFileSync(B, lb);
  const pageHtml = path.join(work, 'index.html');
  fs.writeFileSync(pageHtml, '<!doctype html><meta charset=utf-8><body></body>');
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT, toUrl(pageHtml)], { stdio: 'ignore' });
  let list = null;
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(250);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) {
      const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result);
    }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Runtime.evaluate', { expression:
    'window.__a=' + JSON.stringify(toUrl(la)) + ';window.__b=' + JSON.stringify(toUrl(lb)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v || v.ok === false) { console.error('失败', JSON.stringify(v)); proc.kill(); process.exit(1); }
  fs.writeFileSync(path.resolve(OUT), Buffer.from(v.data.split(',')[1], 'base64'));
  console.log('已保存', OUT, v.w + 'x' + v.h);
  proc.kill();
  process.exit(0);
})();
