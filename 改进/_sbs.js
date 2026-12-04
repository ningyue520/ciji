/* 左右并排拼图（2026-10-28）：把用户截图裁掉系统栏后与本地渲染并排放，直接看差异
   用法：node 改进/_sbs.js <A图> <A上边> <A下边> <B图> <输出png> [右边宽=400] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [A, AY0, AY1, B, OUT] = process.argv.slice(2);
const TW = parseInt(process.argv[7] || '400', 10);
if (!A || !B) { console.error('用法: node _sbs.js <A> <ay0> <ay1> <B> <out.png> [宽]'); process.exit(1); }
const PORT = 9435;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    function load(s){ return new Promise(function(ok,no){ var i=new Image(); i.onload=function(){ok(i);}; i.onerror=function(){no(s);}; i.src=s; }); }
    Promise.all([load(window.__a), load(window.__b)]).then(function(arr){
      var a=arr[0], b=arr[1];
      var ay0=Math.max(0,+${AY0}), ay1=Math.min(a.naturalHeight,+${AY1});
      var aw=a.naturalWidth, ah=ay1-ay0;
      var bw=b.naturalWidth, bh=b.naturalHeight;
      var tw=${TW};
      var th1=Math.round(tw*ah/aw), th2=Math.round(tw*bh/bw);
      var H=Math.max(th1,th2);
      var cv=document.createElement('canvas'); cv.width=tw*2+10; cv.height=H;
      var cx=cv.getContext('2d');
      cx.fillStyle='#888'; cx.fillRect(0,0,cv.width,H);
      cx.imageSmoothingQuality='high';
      cx.drawImage(a,0,ay0,aw,ah,0,0,tw,th1);
      cx.drawImage(b,0,0,bw,bh,tw+10,0,tw,th2);
      res({png:cv.toDataURL('image/png'), w:cv.width, h:H, aTh:th1, bTh:th2});
    });
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_sbs_' + Date.now());
  const work = path.join(os.tmpdir(), 'sbs_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const la = path.join(work, 'a' + (path.extname(A) || '.png'));
  const lb = path.join(work, 'b' + (path.extname(B) || '.png'));
  fs.copyFileSync(A, la); fs.copyFileSync(B, lb);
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
  await send('Runtime.evaluate', { expression: 'window.__a=' + JSON.stringify(toUrl(la)) + ';window.__b=' + JSON.stringify(toUrl(lb)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  fs.writeFileSync(OUT, Buffer.from(v.png.split(',')[1], 'base64'));
  console.log('拼图', v.w + 'x' + v.h, '左高', v.aTh, '右高', v.bTh, '→', OUT);
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
