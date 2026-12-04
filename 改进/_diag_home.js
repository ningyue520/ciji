/* 首页布局排查：同视口渲染干净基底 vs 注入后版本，输出几何对比。
   用法：node _diag_home.js <file> <宽> <高>
   特点：用 CDP 在页面脚本执行前把 wn_splash_v 置 1，避免开屏盖住首页影响测量。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const W = parseInt(process.argv[3] || '324', 10);
const H = parseInt(process.argv[4] || '740', 10);
const PORT = 9700 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_dg_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list || !list.some(t => t.type === 'page')) {
    console.error('无法连接 CDP'); try { proc.kill(); } catch (e) {} process.exit(1);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const logs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      logs.push('EXC: ' + ((d.exception && d.exception.description) || d.text));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });

  // 页面脚本执行前屏蔽开屏（否则 #wnSplash 全屏覆盖影响测量）
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: 'try{localStorage.setItem("wn_splash_v","1");}catch(e){}'
  });
  await send('Page.navigate', { url: TARGET });
  await sleep(2500);
  // 开屏改成「每次冷启动都播」后，上面那个标记不再生效，这里直接把它收起来再测
  await send('Runtime.evaluate', { expression:
    "try{var _sp=document.getElementById('wnSplash');if(_sp){_sp.style.display='none';}}catch(e){}" });
  await sleep(300);

  // THEME=light|ice|dark|navy 时先切主题并重绘首页，再测量
  const THEME = process.env.THEME || '';
  if (THEME) {
    await send('Runtime.evaluate', { expression:
      'try{settings.theme=' + JSON.stringify(THEME) + ';applyTheme();renderStartPanel();}catch(e){console.log("theme fail",e)}' });
    await sleep(600);
  }

  // MOCK=1：复现用户 2026-10-29 截图那天的真实状态
  //   8 个昨日遗留 + 31 个今日新词（合计 39 / 约 7 分钟）
  //   + 41 个可提前复习（未到点但距上次复习 > 2h）→ 卡片多出「提前复习」按钮
  //   + 最近 7 分钟到期 → 卡片底部多出「下一轮复习 + 提醒我」
  // 这四块同时在场才是手机上那张卡片，两行 MOCK 量出来的高度会偏小。
  if (process.env.MOCK === '1') {
    const expr2 = `(()=>{
      var now=Date.now(), t0=todayStart();
      var c=0,e=0;
      words.forEach((w,i)=>{
        w.archived=false;
        if(i<8){            w.stage=1; w.learnedAt=t0-86400000*2; w.nextReviewAt=now-1000; w.lastResultAt=t0-86400000*2; }
        else if(i<39){      w.stage=0; w.learnedAt=t0+3600000;    w.nextReviewAt=now-1000; w.lastResultAt=null; }
        else if(i<80){      w.stage=2; w.learnedAt=t0-86400000*5; w.lastResultAt=now-10800000;
                            w.nextReviewAt=now+7*60000; c++; }
        else {              w.archived=true; }
        e++;
      });
      renderStartPanel();
      return {mocked:e, early:c};
    })()`;
    const r2 = await send('Runtime.evaluate', { expression: expr2, returnByValue: true });
    console.log('mock:', JSON.stringify(r2.result.value));
    await sleep(700);
  }

  const expr = `(()=>{
    function R(sel){
      var e=document.querySelector(sel); if(!e) return null;
      var r=e.getBoundingClientRect(), cs=getComputedStyle(e);
      return {sel:sel, x:+r.x.toFixed(1), y:+r.y.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1),
              disp:cs.display, flex:cs.flex, minH:cs.minHeight, ovf:cs.overflow,
              fs:cs.fontSize};
    }
    var kids=[];
    var b=document.body;
    for(var i=0;i<b.children.length && i<10;i++){
      var e=b.children[i], r=e.getBoundingClientRect(), cs=getComputedStyle(e);
      kids.push({tag:e.tagName, id:e.id||'', cls:(e.className||'').toString().slice(0,28),
                 y:+r.y.toFixed(1), h:+r.height.toFixed(1), disp:cs.display});
    }
    return {
      vw:innerWidth, vh:innerHeight,
      docScroll:document.documentElement.scrollHeight,
      bodyScroll:document.body.scrollHeight,
      bodyH:getComputedStyle(document.body).height,
      kids:kids,
      items:[R('.notebook'),R('#deckArea'),R('#deckArea.home-flex'),
             R('.hf-deco'),R('.hf-deco img'),R('.sp2'),R('.card'),
             R('.hf-content'),R('.hf-quote'),R('.tabbar'),R('nav'),
             R('.sp2-top'),R('.sp2-hero'),R('.sp2-sub'),R('.sp2-list'),
             R('.sp2-start'),R('.sp2-early'),R('.sp2-foot'),R('.home-foot')]
    };
  })()`;
  try {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
    console.log(JSON.stringify(r.result.value, null, 1));
  } catch (e) { console.log('eval 失败:', e.message); }
  if (logs.length) console.log('JS异常:\n' + logs.join('\n')); else console.log('无JS异常');

  const out = path.resolve(process.env.OUT || '_diag.png');
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
  console.log('截图', out);
  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
