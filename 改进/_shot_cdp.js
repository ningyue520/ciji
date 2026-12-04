/* 统计页截图：CDP 精确设 360dp 视口，注入假数据后截整页。
   用法：node 改进/_shot_cdp.js [输出png] [宽度] [主题]
   主题可选 light / dark / navy / ice，默认用当前默认主题。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const OUT = process.argv[2] || 'D:/软件实现/单词记忆软件/改进/_shot_cdp.png';
const W = parseInt(process.argv[3] || '360', 10);
const THEME = process.argv[4] || '';
const H = parseInt(process.argv[5] || '900', 10);
const PORT = 9337 + (parseInt(process.env.SHOT_SEQ || '0', 10));

const sleep = ms => new Promise(r => setTimeout(r, ms));

const INJECT = `
(function(){
  try{
    if(window.__SHOT_EMPTY__){ location.hash='#/stats'; renderStats();
      return {sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,empty:1}; }
    for(var i=0;i<30;i++){
      var d=new Date(); d.setHours(0,0,0,0); d.setDate(d.getDate()-i);
      var k=dayKey(d.getTime());
      if(i%9===5) continue;
      var v=60+Math.round(Math.abs(Math.sin(i*1.7))*130);
      var ok=Math.round(v*0.84);
      studyStats.days[k]={ok:ok,ng:v-ok,nw:(i<14?(8+Math.round(Math.abs(Math.cos(i))*10)):0)};
    }
    var now=Date.now(), n=words.length, idx=0;
    var dists=[0.22,0.14,0.13,0.11,0.10,0.09,0.11,0.10];
    for(var s=0;s<8;s++){
      var cnt=Math.round(1960*dists[s]);
      for(var j=0;j<cnt && idx<n;j++,idx++){
        var w=words[idx];
        w.learnedAt=now-(20+Math.round(Math.random()*80))*864e5;
        w.stage=s;
        w.lastResultAt=now-Math.round(Math.random()*(s<3?6:20))*864e5;
        w.nextReviewAt=now+((s>=6?30:Math.round(Math.random()*8))-1)*864e5;
        w.reviewCount=1+Math.round(Math.random()*(s+3));
      }
    }
    /* 造几个「反复回炉」的词，取词库里中等长度的实义词，别用功能词 */
    var cand=words.filter(function(x){return x.word && x.word.length>5;}).slice(0,6);
    cand.forEach(function(w,i){ w.lapseStreak=3+i; w.timeoutDecayCount=i%4; w.stage=i%3; });
    words.slice(0,140).forEach(function(w){ w.mark=1; });
    location.hash='#/stats';
    renderStats();
    return {sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth,
            h:document.body.scrollHeight, hard:cand.map(function(x){return x.word;}).join(',')};
  }catch(e){ return {err:String(e && e.message)}; }
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_shot_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900',
    HTML
  ], { stdio: 'ignore' });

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
  let seq = 0;
  const pend = new Map();
  ws.onmessage = ev => {
    const d = JSON.parse(ev.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id);
      pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
    }
  };
  const send = (method, params) => new Promise((res, rej) => {
    const id = ++seq;
    pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params: params || {} }));
  });

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width: W, height: H, deviceScaleFactor: 2, mobile: true
  });
  await sleep(1800);

  if (process.env.EMPTY) {
    await send('Runtime.evaluate', { expression: 'window.__SHOT_EMPTY__=true' });
  }
  if (THEME) {
    await send('Runtime.evaluate', { expression:
      'document.body.classList.remove("theme-light","theme-dark","theme-navy","theme-ice");' +
      'document.body.classList.add(' + JSON.stringify('theme-' + THEME) + ');' });
  }

  const rr = await send('Runtime.evaluate', { expression: INJECT, returnByValue: true });
  console.log('注入结果:', JSON.stringify(rr.result.value));
  await sleep(600);

  if (process.env.CLICK) {
    const c = await send('Runtime.evaluate', { returnByValue: true, expression: `(function(){
      var out={};
      var el=document.querySelector('#statsWrap .st-hard');
      out.hasRow=!!el; if(el){ el.click(); }
      setTimeout(function(){},0);
      out.hashAfterClick=location.hash;
      /* 切到别的页再切回来，看会不会报错或丢内容 */
      location.hash='#/all';
      renderStats();
      location.hash='#/stats';
      out.htmlLen=(document.getElementById('statsWrap')||{}).innerHTML?document.getElementById('statsWrap').innerHTML.length:0;
      out.rows=document.querySelectorAll('#statsWrap .st-hard').length;
      out.panels=document.querySelectorAll('#statsWrap .st-panel').length;
      return out;
    })()` });
    console.log('交互检查:', JSON.stringify(c.result.value));
  }

  const met = await send('Page.getLayoutMetrics');
  const h = Math.max(H, Math.min(4200, Math.ceil(met.cssContentSize.height)));
  const shot = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: W, height: h, scale: 2 }
  });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT, W + 'x' + h);

  ws.close();
  proc.kill();
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
