/* 首页底部装饰图诊断（2026-10-27）
   为什么浅色主题图下面有一条空带 / 两张图视觉大小不一致？
   量：.hf-deco 盒子、img 盒子、tabbar 上沿、图自然尺寸、object-position，
   并用 canvas 采样两张 webp 底部若干行的像素（看是不是图自带白底/透明底）。
   用法：node 改进/_probe_deco.js [宽] [高] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '360', 10);
const H = parseInt(process.argv[3] || '616', 10);
const PORT = 9368;
const THEME = process.argv[5] || 'dark';
/* DECO_H：把装饰带固定成某个高度再截图。
   真机上卡片更高（有「下一轮复习」行），装饰带只有 ~139px，headless 里卡片是空的、
   带子长到 221px，cover 会额外放大 1.7 倍，跟手机上看到的完全不是一回事。 */
const DECO_H = process.env.DECO_H ? parseInt(process.env.DECO_H, 10) : 0;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const PROBE = `
(async function(){
  function measure(theme){
    settings.theme = theme;
    applyTheme();
    return new Promise(function(res){
      setTimeout(function(){
        var d=document.getElementById("deckArea");
        var ft=d && d.querySelector(".home-foot");
        var dc=d && d.querySelector(".hf-deco");
        var img=d && d.querySelector(".hf-deco img");
        var nav=document.getElementById("tabbar");
        var R=function(el){ if(!el) return null; var r=el.getBoundingClientRect();
          return {top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height), w:Math.round(r.width)}; };
        res({
          theme: theme,
          deck: R(d), foot: R(ft), deco: R(dc), img: R(img), nav: R(nav),
          natural: img ? {w:img.naturalWidth, h:img.naturalHeight, ratio:+(img.naturalHeight/img.naturalWidth).toFixed(3)} : null,
          objectPos: img ? getComputedStyle(img).objectPosition : null,
          objectFit: img ? getComputedStyle(img).objectFit : null,
          imgCls: img ? img.className : null,
          src: img ? img.getAttribute("src") : null,
          gapDecoToNav: (dc&&nav) ? Math.round(nav.getBoundingClientRect().top - dc.getBoundingClientRect().bottom) : null
        });
      }, 260);
    });
  }
  var LAST=(window.__decoTheme||"dark");
  var out={viewport:{w:innerWidth,h:innerHeight}, views:[]};
  out.views.push(await measure(LAST==="light"?"dark":"light"));
  out.views.push(await measure(LAST));

  /* 采样两张图自身的底部像素：是不是图里就带着白底/透明底 */
  out.samples={};
  for (const f of ["deco_ink.webp","deco_mecha.webp"]){
    out.samples[f] = await new Promise(function(res){
      var im=new Image(); im.src=f;
      im.onload=function(){
        var c=document.createElement("canvas"); c.width=im.naturalWidth; c.height=im.naturalHeight;
        var g=c.getContext("2d"); g.drawImage(im,0,0);
        var rows=[];
        for(var k=1;k<=8;k++){
          var y=Math.max(0, im.naturalHeight-Math.round(im.naturalHeight*k/40));
          var d=g.getImageData(0,y,im.naturalWidth,1).data;
          var tr=0,tg=0,tb=0,ta=0,n=im.naturalWidth;
          for(var i=0;i<d.length;i+=4){ tr+=d[i]; tg+=d[i+1]; tb+=d[i+2]; ta+=d[i+3]; }
          rows.push({yFromBottomPct:Math.round(k/40*100), rgba:[Math.round(tr/n),Math.round(tg/n),Math.round(tb/n),Math.round(ta/n)]});
        }
        res({size:[im.naturalWidth,im.naturalHeight], bottomRows:rows});
      };
      im.onerror=function(){ res({error:"load fail"}); };
    });
  }
  return out;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_deco_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900', HTML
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
  await send('Runtime.evaluate', { expression: 'window.__decoTheme=' + JSON.stringify(THEME) });
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(1800);
  if (DECO_H) {
    /* 真机卡片更高（多一行「下一轮复习」），装饰带只剩 ~139px。
       这里不改 .hf-deco 的 flex（那会凭空在底部留白），而是给卡片补一块 margin，
       把 .home-foot 挤到目标高度，等价于真机的布局。 */
    await send('Runtime.evaluate', { expression:
      "(function(){var d=document.querySelector('.hf-deco'), sp=document.querySelector('.sp2');" +
      "if(!d||!sp) return 'no-node';var need=Math.max(0, d.getBoundingClientRect().height-" + DECO_H + ");" +
      "sp.style.marginBottom=need+'px';return need;})()" });
    await sleep(320);
  }
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true, awaitPromise: true });
  console.log(JSON.stringify(r.result.value, null, 1));
  const outPng = process.argv[4];
  if (outPng) {
    await sleep(300);
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
    console.log('已保存', outPng, W + 'x' + H);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
