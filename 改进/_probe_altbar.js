/* 首页「昨日遗留」那条进度条的配色取证（2026-11-01）
   用法：node 改进/_probe_altbar.js [宽] [高] [out.png]
   造出跟用户截图同款状态（昨日遗留 6 / 今日新词 27），
   输出三档的实际填充色与光晕色，再截一张图看观感。

   只读：不改主程序，只在自己的 Edge 实例里拨状态。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = process.env.WN_HTML || 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const OUTP = process.argv[4] || '';
const THEME = process.env.WN_THEME || 'light';
const PORT = 9451;
const sleep = ms => new Promise(r => setTimeout(r, ms));

/* 复刻用户那张截图：昨日遗留 6、今日新词 27、无到期复习 */
const SETUP = `
(function(){
  var now=Date.now();
  var d0=new Date(); d0.setHours(0,0,0,0);
  var t0=d0.getTime();
  var i;
  /* 前 6 个：昨晚学过一轮、stage=1、已到期 → 昨日遗留 */
  for(i=0;i<6;i++){
    var w=words[i];
    w.archived=false;
    w.learnedAt=t0-8*3600e3;
    w.lastResultAt=t0-8*3600e3;
    w.nextReviewAt=now-3600e3;
    w.stage=1;
  }
  /* 接着 27 个：今天刚学、stage=0 → 今日新词 */
  for(i=6;i<33;i++){
    var x=words[i];
    x.archived=false;
    x.learnedAt=now-600e3;
    x.lastResultAt=now-600e3;
    x.nextReviewAt=now-60e3;
    x.stage=0;
  }
  /* 33~47：学过很久、stage>=2、已到期 → 到期复习（WN_THREE=1 时才造，默认不造） */
  var three = ${process.env.WN_THREE ? 'true' : 'false'};
  for(i=33;i<48;i++){
    if(!three) break;
    var z=words[i];
    z.archived=false;
    z.learnedAt=t0-20*864e5;
    z.lastResultAt=t0-20*864e5;
    z.nextReviewAt=now-3600e3;
    z.stage=3;
  }
  /* 其余全部标成未学，别让"到期复习"那行冒出来 */
  for(i=48;i<words.length && i<3000;i++){
    var y=words[i];
    y.archived=true; y.learnedAt=0; y.nextReviewAt=0; y.stage=0;
  }
  studyStats={days:{}};
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  document.body.classList.add("mobile-mode");
  currentView="home";
  if(location.hash!=="#/home") location.hash="#/home";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-home"); });
  try{ refreshToday(); }catch(e){}
  renderHome();
  return 'ok';
})()`;

const PROBE = `
(function(){
  function cs(el,p){ return el?getComputedStyle(el)[p]:null; }
  var rows=[].slice.call(document.querySelectorAll(".sp2-item")).map(function(el){
    var on=el.querySelector(".sp2-cells i.on");
    var off=el.querySelector(".sp2-cells i:not(.on)");
    var dot=el.querySelector(".sp2-k i");
    /* 填充色画在 ::before 上，getComputedStyle(el,"::before") 能读到 */
    return {
      label:(el.querySelector(".sp2-k")||{}).textContent,
      n:(el.querySelector(".sp2-v")||{}).textContent,
      dot:cs(dot,"backgroundColor"),
      fill:on?cs(on,"backgroundColor"):null,
      fillBefore:on?getComputedStyle(on,"::before").backgroundColor:null,
      glow:on?cs(on,"filter"):null,
      off:off?getComputedStyle(off,"::before").backgroundColor:null
    };
  });
  return {theme:document.body.className, rows:rows};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_altbar_' + Date.now());
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900', HTML], { stdio: 'ignore' });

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
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 3, mobile: true });
  await sleep(2200);
  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  if (s.exceptionDetails) console.log('SETUP 出错', JSON.stringify(s.exceptionDetails.exception));
  await sleep(2600);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  if (r.exceptionDetails) console.log('PROBE 出错', JSON.stringify(r.exceptionDetails.exception || r.exceptionDetails));
  console.log(JSON.stringify(r.result.value, null, 1));
  if (OUTP) {
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP, Buffer.from(shot.data, 'base64'));
    console.log('已保存', OUTP);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
