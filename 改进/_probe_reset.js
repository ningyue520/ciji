/* 一键重置学习进度 探针（v8.47）
   用法：node _probe_reset.js [宽] [高] [主题]
   做三件事：
   1) 灌入假进度（含收藏★、归档、短语进度、统计、第 8 天、今日配额已用满）
   2) 走完「第一下上膛 → 3 秒冷却 → 第二下真清」的完整交互，逐状态断言
   3) 出三张图：冷却态 / 上膛态 / 清完的首页 */
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

const W = parseInt(process.argv[2] || '324', 10);   /* 用户手机 CSS 宽 ≈324，不是 360 */
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'light';

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9900 + Math.floor(Math.random() * 400);
const HTML = 'file:///' + path.resolve(__dirname, '../下方中文释义版/源码/词记主程序.html').replace(/\\/g, '/');
const OUTDIR = __dirname;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SEED = `(function(){
  try{
    ["wnSplash","scrInk","scrTech"].forEach(function(id){
      var e=document.getElementById(id); if(e){ e.style.display="none"; e.classList.remove("play"); }
    });
    settings.theme=${JSON.stringify(THEME)};
    settings.sfxVol=100;
    applyTheme();
    /* —— 灌假进度 —— */
    var now=Date.now(), t0=todayStart();
    var ws=words.filter(function(w){ return !Array.isArray(w.bookId); }).slice(0,5);
    ws.forEach(function(w,i){
      w.learnedAt=now-3600e3; w.stage=3; w.nextReviewAt=now+86400e3;
      w.okAt=now-3600e3; w.reviewCount=5+i; w.lastResultAt=now-3600e3;
      w.lapseStage=2; w.relearnOk=1; w.lapseN=1; w.lapseDay=t0;
    });
    if(ws[0]){ ws[0].mark=1; ws[0].markAt=now-7200e3; }
    if(ws[1]){ ws[1].archived=true; }
    phraseProgress["look up"]={stage:2, nextReviewAt:now+86400e3, learnedAt:now-86400e3, okAt:now-86400e3};
    phraseProgress["give in"]={stage:1};
    studyStats={days:{"2026-11-01":{ok:10,ng:2,nw:5},"2026-11-05":{ok:7,ng:0,nw:3}}};
    settings.since=now-8*86400e3;
    settings.dailyQuota={d:String(t0), used:20};
    settings.newPausedDay=String(t0);
    saveData();
    return JSON.stringify({
      before:{
        有进度词数: words.filter(function(w){return !!w.learnedAt;}).length,
        收藏词0: ws[0]?ws[0].mark:null,
        归档词数: words.filter(function(w){return w.archived;}).length,
        短语条数: Object.keys(phraseProgress).length,
        统计天数: Object.keys(studyStats.days).length,
        第几天: doneDayN(),
        配额已用: settings.dailyQuota.used
      }
    });
  }catch(e){ return "EXC:"+e.message+"\\n"+e.stack; }
})()`;

const STEP1 = `(function(){
  try{
    currentView="settings";
    document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-settings"); });
    if(typeof renderSettings==="function") renderSettings();
    var sec=document.getElementById("view-settings");
    sec.querySelectorAll("details").forEach(function(d){ d.open=true; });
    var btn=document.getElementById("resetProgBtn");
    if(!btn) return "EXC:按钮不存在";
    btn.scrollIntoView({block:"center"});
    btn.click();   /* 第一下：上膛 */
    return JSON.stringify({
      第一下后状态: btn.dataset.st,
      禁用: btn.disabled,
      文案: btn.textContent,
      实心红: btn.classList.contains("armed")
    });
  }catch(e){ return "EXC:"+e.message; }
})()`;

const STEP2 = `(function(){
  try{
    var btn=document.getElementById("resetProgBtn");
    return JSON.stringify({
      三秒后状态: btn.dataset.st,
      禁用: btn.disabled,
      文案: btn.textContent,
      实心红: btn.classList.contains("armed")
    });
  }catch(e){ return "EXC:"+e.message; }
})()`;

const STEP3 = `(function(){
  try{
    var btn=document.getElementById("resetProgBtn");
    btn.click();   /* 第二下：真清 */
    return JSON.stringify({
      点完状态: btn.dataset.st,
      文案: btn.textContent,
      hash: location.hash
    });
  }catch(e){ return "EXC:"+e.message; }
})()`;

const STEP4 = `(function(){
  try{
    var t0=todayStart();
    /* 复位后今天会立刻补发 20 个新词（learnedAt 有值但 okAt 空、stage 0），
       所以「有 progress 的词」不等于 0，判据改为「没有任何已认识/已排程的老词」 */
    var leftovers=words.filter(function(w){
      return (w.okAt||0)>0 || (w.stage||0)>0 || (w.reviewCount||0)>0 ||
             (w.learnedAt && w.learnedAt<t0) ||
             (w.lastResultAt||0)>0;
    });
    return JSON.stringify({
      after:{
        残留老进度词: leftovers.length,
        已认识词数: words.filter(function(w){return (w.okAt||0)>0;}).length,
        收藏词0: (words.find(function(w){return w.mark>0;})||{}).mark||0,
        归档词数: words.filter(function(w){return w.archived;}).length,
        短语条数: Object.keys(phraseProgress).length,
        统计天数: Object.keys(studyStats.days).length,
        第几天: doneDayN(),
        今天新发词数: words.filter(function(w){return w.learnedAt>=t0;}).length,
        今日配额: settings.dailyQuota,
        暂停发新词: settings.newPausedDay||"",
        会话激活: mSessionActive,
        队列长度: (mQueue||[]).length
      }
    });
  }catch(e){ return "EXC:"+e.message; }
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_rst_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    `--window-size=${W},${H}`,
    HTML
  ], { stdio: 'ignore' });

  let list = [];
  for (let i = 0; i < 40; i++) {
    await sleep(300);
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      list = await r.json();
      if (list.some(t => t.type === 'page' && t.webSocketDebuggerUrl)) break;
    } catch (e) { }
  }
  const page = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
  if (!page) { console.log('连不上 CDP'); proc.kill(); process.exit(1); }

  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const pend = new Map();
  const send = (method, params) => new Promise(res => {
    const i = ++id; pend.set(i, res);
    ws.send(JSON.stringify({ id: i, method, params: params || {} }));
  });
  ws.addEventListener('message', ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); }
  });
  await new Promise(r => ws.addEventListener('open', r));

  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });
  await sleep(1600);

  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    return r.result && r.result.value;
  };
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(OUTDIR, name), Buffer.from(s.data, 'base64'));
  };

  console.log('灌数据:', await ev(SEED));
  await sleep(400);
  console.log('第一下  :', await ev(STEP1));
  await sleep(500);
  await shot('_rst_1_cooling.png');
  await sleep(3000);
  console.log('三秒后  :', await ev(STEP2));
  await shot('_rst_2_armed.png');
  console.log('第二下  :', await ev(STEP3));
  await sleep(900);
  console.log('清完    :', await ev(STEP4));
  await shot('_rst_3_home.png');
  await sleep(300);
  // 设置页复原态再拍一张
  await ev(`(function(){ currentView="settings"; document.querySelectorAll(".view").forEach(function(v){v.classList.toggle("active", v.id==="view-settings");}); if(window.renderSettings) renderSettings(); document.querySelectorAll("#view-settings details").forEach(function(d){d.open=true;}); var b=document.getElementById("resetProgBtn"); if(b) b.scrollIntoView({block:"center"}); return 1; })()`);
  await sleep(500);
  await shot('_rst_4_idle.png');

  proc.kill();
  process.exit(0);
})();
