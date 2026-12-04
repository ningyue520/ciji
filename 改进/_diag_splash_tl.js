/* 开屏时间线诊断：查「先放竹门、后切机甲门、中间卡顿」到底哪一步出的问题。
   用法：node _diag_splash_tl.js <html> <宽> <高> [theme]
   产出：控制台时间线 + _tl_300.png / _tl_900.png / _tl_1800.png
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const W = parseInt(process.argv[3] || '324', 10);
const H = parseInt(process.argv[4] || '692', 10);
const THEME = process.argv[5] || 'dark';
const PORT = 9950 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_tl_' + Date.now());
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
    await sleep(200);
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
    if (dd.method === 'Runtime.consoleAPICalled') {
      logs.push('LOG: ' + dd.params.args.map(a => a.value === undefined ? a.description : a.value).join(' '));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });

  // 页面脚本执行前：装 4ms 轮询记录 class 变化；并按 THEME 种入用户真实主题
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: `
      try{
        if(!sessionStorage.getItem('__tlSeed')){
          localStorage.setItem('wordnote_state_v1', JSON.stringify({settings:{theme:${JSON.stringify(THEME)}}}));
          sessionStorage.setItem('__tlSeed','1');
        }
      }catch(e){}
      window.__tl = []; window.__t0 = performance.now();
      (function poll(){
        var b=document.body, s=document.getElementById('wnSplash');
        var ink=document.getElementById('scrInk'), tec=document.getElementById('scrTech');
        var rec = {
          t: Math.round(performance.now()-window.__t0),
          body: b ? (b.className||'-') : '(no body)',
          ink: ink ? (ink.className.replace(/\\s+/g,' ').trim()) : '-',
          tech: tec ? (tec.className.replace(/\\s+/g,' ').trim()) : '-',
          sp: s ? (getComputedStyle(s).display + '/' + getComputedStyle(s).opacity + '/' + (s.className||'')) : '-'
        };
        var last = window.__tl[window.__tl.length-1];
        if(!last || last.body!==rec.body || last.ink!==rec.ink || last.tech!==rec.tech || last.sp!==rec.sp){
          window.__tl.push(rec);
        }
        if(performance.now()-window.__t0 < 5000) setTimeout(poll, 4);
      })();
    `
  });

  await send('Page.navigate', { url: TARGET });
  await sleep(600);
  // 切到指定主题，模拟用户手机的真实外观
  await send('Runtime.evaluate', { expression:
    "try{settings.theme=" + JSON.stringify(THEME) + ";applyTheme();}catch(e){}" });

  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(path.resolve(name), Buffer.from(r.data, 'base64'));
    console.log('截图', name);
  };
  await shot('_tl_600.png');
  await sleep(300);  await shot('_tl_900.png');
  await sleep(900);  await shot('_tl_1800.png');
  await sleep(800);  await shot('_tl_2600.png');
  await sleep(600);  await shot('_tl_3200.png');
  await sleep(500);  await shot('_tl_3700.png');

  const r = await send('Runtime.evaluate', { expression: 'JSON.stringify(window.__tl)', returnByValue: true });
  const tl = JSON.parse(r.result.value || '[]');
  console.log('=== 时间线（只记变化点）===');
  tl.forEach(x => console.log(String(x.t).padStart(5) + 'ms  body=' + x.body.padEnd(30) +
    ' ink=' + x.ink.padEnd(20) + ' tech=' + x.tech.padEnd(20) + ' splash=' + x.sp));
  if (logs.length) console.log('--- 异常/日志 ---\n' + logs.slice(0, 20).join('\n'));

  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
