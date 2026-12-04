/* 全部单词页截图 + 交互自检（2026-10-27）
   用法：node 改进/_shot_all.js [输出png] [宽度] [主题] [高度]
   环境变量：
     CLICK=1  跑交互自检（三档按钮 / 遮盖三态 / 单行三态 / 长按排除 / 卡片流退出）
     THEME    可选 light / dark / navy / ice
   用临时 user-data-dir，不碰你真实的 localStorage。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const OUT = process.argv[2] || 'D:/软件实现/单词记忆软件/改进/_shot_all.png';
const W = parseInt(process.argv[3] || '360', 10);
const THEME = process.argv[4] || '';
const H = parseInt(process.argv[5] || '1200', 10);
const PORT = 9347 + (parseInt(process.env.SHOT_SEQ || '0', 10));

const sleep = ms => new Promise(r => setTimeout(r, ms));

const INJECT = `
(function(){
  try{
    /* 造点学习进度：让「学习中 / 已记熟 / 待学」三档都有数，遮盖三态也能看出差别 */
    var now=Date.now(), n=words.length, idx=0;
    var dists=[0.18,0.10,0.09,0.07,0.06,0.05,0.05,0.04];
    for(var s=0;s<8;s++){
      var cnt=Math.round(1500*dists[s]);
      for(var j=0;j<cnt && idx<n;j++,idx++){
        var w=words[idx];
        w.learnedAt=now-(20+Math.round((s+1)*3))*864e5;
        w.stage=s;
        w.lastResultAt=now-Math.round(Math.random()*(s<3?5:20))*864e5;
      }
    }
    words.slice(0,60).forEach(function(w){ w.mark=1; });
    /* 让前 40 个词「到期待复习」，这样 startSession() 能组出队列，
       才测得了卡片流里那个 ← 和「重新排」 */
    words.slice(0,40).forEach(function(w){
      if(w.learnedAt){ w.stage=2; w.nextReviewAt=now-3600e3; }
    });
    location.hash='#/all';
    currentBook='top2w';
    renderAllWords();
    return {sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth,
            rows:document.querySelectorAll('#allList .word-row').length,
            sample:{w:words[0].word, bid:words[0].bookId, bids:words[0].bookIds},
            multiBook:words.filter(function(w){return Array.isArray(w.bookIds)&&w.bookIds.length>1;}).length,
            hasCet4:words.filter(function(w){return (Array.isArray(w.bookIds)?w.bookIds:[w.bookId]).indexOf('cet4')>=0;}).length,
            seg:[].map.call(document.querySelectorAll('#learnSeg .chip'),function(c){return c.textContent.trim();})};
  }catch(e){ return {err:String(e && e.message)}; }
})()`;

const CHECK = `
(function(){
  var out={};
  /* 1 三档按钮：三个都在、数字与画像一致 */
  var seg=document.querySelectorAll('#learnSeg .chip');
  out.segN=seg.length;
  out.segTxt=[].map.call(seg,function(c){return c.textContent.replace(/\\s+/g,' ').trim();}).join(' | ');
  var lg=document.querySelector('#allPersona .persona-lg');
  out.personaTxt=lg?lg.textContent.replace(/\\s+/g,' ').trim():'(缺)';
  /* 2 点「已记熟」→ 列表只剩 stage>=7 的词 */
  var doneBtn=document.querySelector('#learnSeg .chip[data-lb="done"]');
  if(doneBtn){ doneBtn.click(); }
  out.afterDone=currentBook+' / '+document.querySelectorAll('#allList .word-row').length+' 行';
  var allStageOK=1;
  document.querySelectorAll('#allList .word-row').forEach(function(r){
    var w=findWord(r.dataset.id);
    if(!w || !w.learnedAt || (w.stage||0)<7) allStageOK=0;
  });
  out.doneStageOK=allStageOK;
  out.sortChipTxt=(document.querySelector('#view-all [data-s="freq"]')||{}).textContent;
  /* 再点一次同一档 = 取消，回全部高频词 */
  if(doneBtn){ document.querySelector('#learnSeg .chip[data-lb="done"]').click(); }
  out.afterCancel=currentBook;
  out.sortChipBack=(document.querySelector('#view-all [data-s="freq"]')||{}).textContent;
  /* 3 遮盖三态：0 全盖 → 1 预览 → 2 完整 → 0 */
  function snap(){ return {
    label:(document.getElementById('coverToggle')||{}).textContent,
    covered:document.querySelectorAll('#allList .mean-cell.covered').length,
    full:document.querySelectorAll('#allList .mean-cell.show-full').length
  };}
  out.cover=[snap()];
  cycleCover(); out.cover.push(snap());
  cycleCover(); out.cover.push(snap());
  cycleCover(); out.cover.push(snap());
  /* 4 单行三态：全盖 → 预览 → 完整 → 回全盖 */
  var row=document.querySelector('#allList .word-row');
  var cell=row?row.querySelector('.mean-cell'):null;
  if(cell){
    toggleMask(cell); out.row1=cell.className;
    toggleMask(cell); out.row2=cell.className;
    toggleMask(cell); out.row3=cell.className;
  }
  /* 4b 点单词变色：点 .word-cell 后英文应有 .tapflash（颜色由 CSS 给 --hx-accent）。
     点击会顺带触发发音，headless 里没有音频设备，所以整段包 try。 */
  try{
    var wc=document.querySelector('#allList .word-row .word-cell');
    if(wc){
      wc.click();
      var en=wc.querySelector('.word-en');
      /* 点击瞬间颜色还在 260ms 过渡里，computed 拿到的是旧色，读不出结论。
         换用一个新建的、带同样 class 的节点 —— 它没有过渡起点，取到的就是目标色。 */
      var probe=document.createElement('div');
      probe.className='word-en tapflash';
      probe.textContent='x';
      document.body.appendChild(probe);
      var flashColor=getComputedStyle(probe).color;
      probe.remove();
      out.flash={hasClass:!!(en&&en.classList.contains('tapflash')),
                 targetColor:flashColor,
                 accent:getComputedStyle(document.documentElement).getPropertyValue('--hx-accent').trim()};
    }
  }catch(e){ out.flashErr=String(e && e.message); }
  /* 5 长按排除：划掉「高考 3500」后，列表里不该再出现这本的词。
     固定检查「属于 gk 的行数」，不要用 hitExcludedBook 判 —— 排除列表为空时它恒为 false，
     测不出区别（第一版就踩了这个坑）。 */
  function gkRows(){
    var n=0;
    document.querySelectorAll('#allList .word-row').forEach(function(r){
      var w=findWord(r.dataset.id);
      var ids=w?(Array.isArray(w.bookIds)?w.bookIds:[w.bookId]):[];
      if(ids.indexOf('gk')>=0) n++;
    });
    return n;
  }
  var c0=gkRows();
  toggleExclude('gk');
  var c1=gkRows();
  var exChip=document.querySelector('#bookChips .chip.ex');
  out.exChip=exChip?exChip.textContent.trim():'(无)';
  toggleExclude('gk');
  var c2=gkRows();
  out.exclude={before:c0, afterExclude:c1, afterRestore:c2,
               exChipsLeft:document.querySelectorAll('#bookChips .chip.ex').length};
  /* 6 卡片流退出：进首页 → 开始会话 → 点 ← → 回开始面板，进度不动、重排键在 */
  try{
    currentView="home"; location.hash="#/home";
    renderHome(); syncHeaderActs();
    /* ⚠ 不能靠 startSession() 造会话：applyTimeoutDecay 会把所有「到期的 L2+ 词」
       降一档并重排到未来（这是 App 既有的逾期惩罚），队列因此恒为空。
       这里直接摆会话状态，专测两件事：顶栏「重新排」在会话里显不显示、← 能不能退出。 */
    mQueue=[words[0]]; mCursor=0; mForget={}; mLearned=3; mSessionTotal=10;
    mSessionActive=true;
    renderDeck(); syncHeaderActs();
    out.sessionOn=!!mSessionActive;
    out.backShown=getComputedStyle(document.getElementById('mhBack')).display;
    out.refreshShown=getComputedStyle(document.getElementById('mhRefresh')).display;
    out.undoShown=getComputedStyle(document.getElementById('mhUndo')).display;
    out.deckHasCard=!!document.querySelector('#deckArea .card');
    var learnedBefore=mLearned;
    mhBackAct();
    out.sessionOff=!!mSessionActive;
    out.learnedKept=(mLearned===learnedBefore);
    out.refreshStillShown=getComputedStyle(document.getElementById('mhRefresh')).display;
    out.panelBack=!!document.getElementById('spStart');
  }catch(e){ out.sessionErr=String(e && e.message); }
  /* 复位，别让自检状态影响截图 */
  currentBook='top2w'; sortMode='freq'; settings.coverMode=0;
  currentView='all'; location.hash='#/all';
  document.querySelectorAll('.view').forEach(function(v){ v.classList.toggle('active', v.id==='view-all'); });
  renderAllWords();
  return out;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_all_' + Date.now());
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
  const jsErrors = [];
  ws.onmessage = ev => {
    const d = JSON.parse(ev.data);
    if (d.method === 'Runtime.exceptionThrown') {
      const e = d.params.exceptionDetails;
      jsErrors.push((e.exception && e.exception.description) || e.text);
    }
    if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') {
      jsErrors.push('console.error: ' + d.params.args.map(a => a.value || a.description || '').join(' '));
    }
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

  if (THEME) {
    /* ⚠ 浅蓝是双类选择器（body.theme-dark.theme-navy / body.theme-light.theme-ice），
       只加一个类会掉回默认主题 —— 第一版就是这么测的，navy 颜色对但 ice 一直是错的。 */
    const CLS = { light:['theme-light'], dark:['theme-dark'],
                  navy:['theme-dark','theme-navy'], ice:['theme-light','theme-ice'] };
    const add = (CLS[THEME] || []).map(c => 'document.body.classList.add(' + JSON.stringify(c) + ');').join('');
    await send('Runtime.evaluate', { expression:
      'document.body.classList.remove("theme-light","theme-dark","theme-navy","theme-ice");' + add });
  }

  const rr = await send('Runtime.evaluate', { expression: INJECT, returnByValue: true });
  console.log('注入结果:', JSON.stringify(rr.result.value));
  await sleep(500);

  if (process.env.CLICK) {
    const c = await send('Runtime.evaluate', { expression: CHECK, returnByValue: true });
    console.log('交互自检:', JSON.stringify(c.result.value, null, 1));
    await sleep(400);
  }

  if (jsErrors.length) console.log('JS 报错:', jsErrors.slice(0, 6));
  else console.log('JS 报错: 无');

  const ov = await send('Runtime.evaluate', { returnByValue: true, expression:
    '({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth})' });
  console.log('溢出检查:', JSON.stringify(ov.result.value));

  const met = await send('Page.getLayoutMetrics');
  const h = Math.max(H, Math.min(4200, Math.ceil(met.cssContentSize.height)));
  const shot = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: W, height: h, scale: 2 }
  });
  fs.writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('已保存', OUT, W + 'x' + h);

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
