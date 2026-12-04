/* 退场动画 / 揭释义扫光 现场取证（2026-10-28）
   用法：node 改进/_probe_fx.js <shatter|split|sword|tear|all> [毫秒] [out.png]
   作用：进到记忆卡片 → 触发退场动画或扫光 → 暂停在指定毫秒 → 截图，
   顺便把 .fxfrag 的形状、.reveal-scan 的宽度报回来。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = process.env.WN_HTML || 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const WHICH = process.argv[2] || 'shatter';
const MS = parseInt(process.argv[3] || '320', 10);
const OUTP = process.argv[4] || '改进/_fx.png';
const W = 360, H = 740, PORT = 9455;
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_fx_' + Date.now());
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT, HTML], { stdio: 'ignore' });
  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const logs = [];
  ws.onmessage = ev => { const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      logs.push('EXC: ' + ((d.exception && d.exception.description) || d.text));
    }
    if (dd.method === 'Runtime.consoleAPICalled' && dd.params.type === 'error')
      logs.push('ERR: ' + dd.params.args.map(a => a.value).join(' '));
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(2200);

  const setup = `(function(){
    document.body.classList.add('mobile-mode');
    settings.theme='light';
    try{ applyTheme(); }catch(e){}
    document.body.classList.remove('theme-dark','theme-navy','theme-ice');
    settings.exitAnim = '${WHICH}';
    settings.meaningMode='full';
    try{ startSession(); }catch(e){ return {err:'startSession: '+e.message}; }
    return {cards:document.querySelectorAll('#deckArea .card').length};
  })()`;
  const r1 = await send('Runtime.evaluate', { expression: setup, returnByValue: true });
  console.log('setup:', JSON.stringify(r1.result.value));
  await sleep(900);

  const fire = WHICH === 'reveal'
    ? `(function(){ var m=document.querySelector('.card .mean');
        if(!m) return {err:'no mean'};
        sweepMean(m);
        var s=m.querySelector('.reveal-scan');
        return {scanW:s?s.getBoundingClientRect().width:0, boxW:m.clientWidth}; })()`
    : `(function(){
        var c=document.querySelector('#deckArea .card:not(.fly-out)');
        if(!c) return {err:'no card'};
        removeCard(c,'ok');
        return {n:document.querySelectorAll('.fxfrag').length}; })()`;
  const r2 = await send('Runtime.evaluate', { expression: fire, returnByValue: true });
  console.log('fire:', JSON.stringify(r2.result.value));

  await sleep(60);
  await send('Runtime.evaluate', { expression:
    `(function(){ document.getAnimations().forEach(a=>{ try{ a.pause(); a.currentTime=${MS}; }catch(e){} }); })()` });
  await sleep(180);
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(OUTP, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUTP);
  if (logs.length) console.log(logs.slice(0, 12).join('\n'));
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
