/* 2026-11-12 效果截图（一个 Edge 实例跑三张）：
   ① 首页：答了 7 个词，三档数字实时变 13 / 大字 13，格子条亮 7 格，「约 N 分钟」纯文字；
   ② 「今天记过的词」清单；
   ③ 结算页「查看最近记忆」弹层：只有「今天」那一行可点、带轻箭头。
   跑法：cd 改进 && node _shot_today_preview.js
   产物：改进/今日进度截图/*.png
   只改内存里的合成词，不写盘、不发新词；跑完进程即退出，不碰仓库数据。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = path.join(__dirname, '..', '下方中文释义版', '源码', '词记主程序.html');
const OUT = path.join(__dirname, '今日进度截图');
fs.mkdirSync(OUT, { recursive: true });
const PORT = 9620 + Math.floor(Math.random() * 20);
const sleep = ms => new Promise(r => setTimeout(r, ms));

const COMMON = `
  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData=function(){}; toast=function(){}; ensureDailyNew=function(){}; ensurePhDaily=function(){};
  nextReviewIn=function(){return null;}; nextReviewTs=function(){return 0;};
  var T=dayStartOf(Date.now())+9*3600e3;
  Date.now=function(){return T;};
  settings.theme='light'; settings.studyMode='word'; settings.dailyNew=20; applyTheme();
  var arr=[],i;
  var WORDS=['abandon','benefit','capture','decline','emerge','fraction','genuine','horizon',
             'identify','justify','lean','moderate','notion','obvious','pursue','quantity',
             'reveal','sustain','tremendous','urgent'];
  var MEANS=['放弃；抛弃','益处；好处','捕获；占领','下降；婉拒','出现；浮现','分数；部分','真正的；真诚的','地平线；眼界',
             '识别；确认','证明…正当','倾斜；倚靠','适度的；温和的','概念；想法','明显的','追求；从事','数量；大量',
             '揭示；透露','维持；支撑','巨大的；极好的','紧急的；急迫的'];
  for(i=0;i<20;i++) arr.push({id:'_pv_'+i, bookIds:['cet6'], word:WORDS[i], phonetic:'',
     meanings:[{pos:'n.',text:MEANS[i]}], freq:i, mark:0, stage:0,
     nextReviewAt:T, reviewCount:0, lapseTotal:0, okAt:null, lastResultAt:null, markAt:null,
     archived:false, createdAt:T, learnedAt:T});
  for(i=0;i<7;i++){ arr[i].lastResultAt=T-(7-i)*60*1000; arr[i].okAt=arr[i].lastResultAt; arr[i].nextReviewAt=T+5*3600e3; }
  words=arr;
  try{ var tw=document.getElementById('toastWrap'); if(tw) tw.innerHTML=''; }catch(e){}
`;

const CASES = [
  ['01_首页_答了7个词_进度7格', COMMON + `
    location.hash='#/home'; renderView();
    var one=document.querySelector('.sp2-cells');
    return JSON.stringify({on:one?one.querySelectorAll('i.on').length:-1,
      newNum:(document.querySelector('.sp2-item[data-tk="new"] .sp2-v')||{}).textContent,
      hero:(document.querySelector('.sp2-num')||{}).textContent,
      sub:(document.querySelector('.sp2-sub')||{}).textContent,
      oldLink:!!document.getElementById('spTodayDone')});
  `],
  ['02_今天记过的词_清单', COMMON + `
    todayListKind='done'; todayListSort='freq'; todayShowCount=200;
    location.hash='#/today'; renderView();
    return JSON.stringify({rows:document.querySelectorAll('#todayList .word-row.simple').length,
      title:(document.getElementById('todayListTitle')||{}).textContent});
  `],
  ['03_结算页最近记忆_今天可点', COMMON + `
    statGet=function(){ return {ok:11, ng:0, nw:11}; };
    location.hash='#/home'; renderView();
    var err='';
    /* 上一张把 hash 停在 #/today，这次改回 #/home 的 hashchange 是异步的，
       会拿开始面板把结算页盖掉。等它落定再画结算页 + 弹层。 */
    setTimeout(function(){
      try{ renderDeckDone(document.getElementById('deckArea'), 11); }catch(e){ err=String(e&&e.message||e); }
      try{ openDoneSheet(); }catch(e){}
    }, 350);
    return JSON.stringify({scheduled:true, err:err});
  `, 1900]
];

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_today_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=324,760', 'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 120; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(200);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) { const { res, rej } = pend.get(d.id); pend.delete(d.id); d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result); }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 324, height: 760, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: 'file:///' + HTML.replace(/\\/g, '/') });
  await sleep(5500);

  for (const [name, setup, wait] of CASES) {
    const r = await send('Runtime.evaluate', { expression: '(function(){' + setup + '})()', returnByValue: true });
    if (r.exceptionDetails) console.log('！设状态失败', name, JSON.stringify(r.exceptionDetails).slice(0, 240));
    else console.log(name, r.result.value);
    await sleep(wait || 450);
    const s = await send('Page.captureScreenshot', {
      format: 'png', captureBeyondViewport: false,
      clip: { x: 0, y: 0, width: 324, height: 760, scale: 1 }
    });
    const f = path.join(OUT, name + '.png');
    fs.writeFileSync(f, Buffer.from(s.data, 'base64'));
    console.log('已存', path.basename(f), fs.statSync(f).size, 'bytes');
  }
  ws.close(); proc.kill(); process.exit(0);
})();
