/* 两图竖直对齐搜索 + 半透明叠加（2026-10-28）
   用途：拿用户手机截图（含状态栏/导航栏）和本地 WebView 渲染图比对，
        先裁掉状态栏，再找最佳竖直偏移，判断"内容真的不一样"还是"只是整体位移"。
   用法：node 改进/_overlay.js <A图> <B图> <A裁剪上边px> <A裁剪下边px> [输出png]
   输出：每个候选偏移的平均绝对差、最佳偏移、以及最佳偏移下的叠加图 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const [A, B, CY0, CY1, OUT] = process.argv.slice(2);
if (!A || !B) { console.error('用法: node _overlay.js <A> <B> <A裁剪上> <A裁剪下> [out.png]'); process.exit(1); }
const PORT = 9434;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    function load(src){ return new Promise(function(ok,no){ var i=new Image(); i.onload=function(){ok(i);}; i.onerror=function(){no(src);}; i.src=src; }); }
    Promise.all([load(window.__a), load(window.__b)]).then(function(arr){
      var a=arr[0], b=arr[1];
      var ay0=Math.max(0,${CY0}), ay1=Math.min(a.naturalHeight,${CY1});
      var W=b.naturalWidth, H=b.naturalHeight;
      /* A 裁掉状态栏/导航栏后缩放到 B 的尺寸 */
      var ca=document.createElement('canvas'); ca.width=W; ca.height=H;
      var ac=ca.getContext('2d',{willReadFrequently:true});
      ac.imageSmoothingQuality='high';
      ac.drawImage(a, 0, ay0, a.naturalWidth, ay1-ay0, 0, 0, W, H);
      var cb=document.createElement('canvas'); cb.width=W; cb.height=H;
      var bc=cb.getContext('2d',{willReadFrequently:true});
      bc.drawImage(b,0,0,W,H);
      var A1=ac.getImageData(0,0,W,H).data, B1=bc.getImageData(0,0,W,H).data;

      function mad(dy){
        var s=0,n=0,step=4;
        for(var y=Math.max(0,dy); y<Math.min(H,H+dy); y+=3){
          var ya=y-dy;
          for(var x=0;x<W;x+=4){
            var i=(y*W+x)*4, j=(ya*W+x)*4;
            s+=Math.abs(A1[i]-B1[j])+Math.abs(A1[i+1]-B1[j+1])+Math.abs(A1[i+2]-B1[j+2]);
            n+=3;
          }
        }
        return n? s/n : 1e9;
      }
      var best=1e9, bestDy=0, curve=[];
      for(var dy=-120;dy<=120;dy+=4){ var v=mad(dy); curve.push([dy,+v.toFixed(2)]); if(v<best){best=v;bestDy=dy;} }
      /* 精细搜索 */
      for(var dy2=bestDy-4;dy2<=bestDy+4;dy2++){ var v2=mad(dy2); if(v2<best){best=v2;bestDy=dy2;} }

      /* 最佳偏移下做 50/50 叠加 */
      var co=document.createElement('canvas'); co.width=W; co.height=H;
      var oc=co.getContext('2d');
      oc.fillStyle='#fff'; oc.fillRect(0,0,W,H);
      oc.globalAlpha=0.5; oc.drawImage(ca,0,0);
      oc.globalAlpha=0.5; oc.drawImage(cb,0,-bestDy);
      oc.globalAlpha=1;
      res({bestDy:bestDy, best:best, curve:curve, png:co.toDataURL('image/png'), W:W, H:H});
    });
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_ov_' + Date.now());
  const work = path.join(os.tmpdir(), 'ov_' + Date.now());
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
  console.log('画布', v.W + 'x' + v.H, '最佳竖直偏移', v.bestDy, 'px  平均绝对差', v.best.toFixed(2));
  const sorted = v.curve.slice().sort((a, b) => a[1] - b[1]).slice(0, 6);
  console.log('最匹配的 6 个偏移(dy:差):', sorted.map(s => s[0] + ':' + s[1]).join('  '));
  if (OUT) { fs.writeFileSync(OUT, Buffer.from(v.png.split(',')[1], 'base64')); console.log('叠加图', OUT); }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
