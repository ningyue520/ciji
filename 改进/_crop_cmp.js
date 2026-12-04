/* 把两张首页截图裁出底部装饰带，左右拼一张，方便肉眼比对「图完不完整」。
   用法：node 改进/_crop_cmp.js 左图 右图 输出 [顶部y] [高度] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9389;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const [a, b, out, topArg, hArg] = process.argv.slice(2);
const TOP = parseInt(topArg || '700', 10);
const HH = parseInt(hArg || '410', 10);
const toUrl = p => 'file:///' + path.resolve(p).replace(/\\/g, '/');

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_crop_' + Date.now());
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT, '--window-size=1400,1000', 'about:blank'], { stdio: 'ignore' });
  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => { const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); } };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  /* file:// 页面才允许读本地图片且 canvas 不被污染（about:blank 会 SecurityError） */
  const HTMLREF = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
  await send('Page.navigate', { url: HTMLREF });
  await sleep(1500);
  const expr = `(async function(){
    async function load(src){ var im=new Image(); im.src=src;
      await new Promise(function(r,j){ im.onload=r; im.onerror=j; }); return im; }
    var A=await load(${JSON.stringify(toUrl(a))});
    var B=await load(${JSON.stringify(toUrl(b))});
    var C=document.createElement("canvas");
    C.width=A.naturalWidth+B.naturalWidth+10; C.height=${HH};
    var g=C.getContext("2d");
    g.fillStyle="#666"; g.fillRect(0,0,C.width,C.height);
    g.drawImage(A,0,${TOP},A.naturalWidth,${HH},0,0,A.naturalWidth,${HH});
    g.drawImage(B,0,${TOP},B.naturalWidth,${HH},A.naturalWidth+10,0,B.naturalWidth,${HH});
    return {url:C.toDataURL("image/png"), sizeA:[A.naturalWidth,A.naturalHeight], sizeB:[B.naturalWidth,B.naturalHeight]};
  })()`;
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  const v = r.result.value;
  if (!v) { console.log(JSON.stringify(r)); process.exit(1); }
  fs.writeFileSync(out, Buffer.from(v.url.split(',')[1], 'base64'));
  console.log('已保存', out, 'A', v.sizeA, 'B', v.sizeB);
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
