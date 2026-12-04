/* UI 三处改动验证（2026-10-31）
   ① 短语详情「看 X 词条」不再被折断（独占一行 + nowrap）
   ② 全部单词滚过一屏 → 右下角出现回到顶部小箭头
   ③ 详情页长词 intervention 标题缩到一行、不被右侧按钮盖住

   用法：node 改进/_probe_ui3.js [宽] [高] [主题] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'dark';
const PORT = 9455;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){ settings.theme=${JSON.stringify(THEME)}; applyTheme();
  return {theme:settings.theme, w:innerWidth, h:innerHeight}; })()`;

/* —— ① 短语详情 —— */
/* wordnote_ph.js 1.9MB 是懒加载的，先点火再等它落盘（ensurePhraseData 是回调式，没有 Promise） */
const PH_LOAD = `(function(){ try{ ensurePhraseData(); return "ignited"; }catch(e){ return "err:"+e.message; } })()`;

const PH_STEP = `(function(){
  var idx=null;
  try{ idx=phBuild(); }catch(e){}
  if(!idx) return {err:"phBuild null（wordnote_ph.js 还没到）", hasWNPH:(typeof WN_PH!=="undefined")};
  var rows=(idx.modeA&&idx.modeA.length?idx.modeA:idx.modeB)||[];
  /* 挑一条首词较短（≤6 字母）的，正是用户截图那种「看 come 词条」被挤爆的场景 */
  var r=null;
  for(var i=0;i<rows.length;i++){ var q=rows[i]; if(q.lk && q.lk.length<=6){ r=q; break; } }
  if(!r) r=rows[0];
  try{ openPhd(r.key); }catch(e){ return {err:"openPhd "+e.message}; }
  return {key:r.key, lk:r.lk, hash:location.hash};
})()`;

const PH_PROBE = `(function(){
  var o={};
  var acts=document.querySelector(".phd-acts");
  if(!acts) return {err:"没有 .phd-acts"};
  var btns=[].map.call(acts.querySelectorAll(".phd-btn"), function(b){
    var r=b.getBoundingClientRect();
    return {txt:b.textContent.replace(/\\s+/g," ").trim(),
            w:Math.round(r.width), h:Math.round(r.height),
            overflow:b.scrollHeight>b.clientHeight+1,       /* 文字被裁 = 换行超框 */
            lineH:getComputedStyle(b).lineHeight,
            fs:getComputedStyle(b).fontSize,
            ws:getComputedStyle(b).whiteSpace,
            dp:getComputedStyle(b).display};
  });
  o.actsW=Math.round(acts.getBoundingClientRect().width);
  o.btns=btns;
  /* 「看 X 词条」是否独占一行：它的宽度应≈容器宽 */
  var gw=acts.querySelector('.phd-btn[data-pact="goword"]');
  o.gowordFull=gw ? (Math.abs(gw.getBoundingClientRect().width-acts.getBoundingClientRect().width)<2) : null;
  o.badWrap=btns.filter(function(b){return b.overflow;}).map(function(b){return b.txt;});
  return o;
})()`;

/* —— ② 回到顶部 —— */
const TOP_STEP = `(function(){
  location.hash="#/all"; try{ renderView(); }catch(e){}
  searchKw=""; try{ renderAllWords(); }catch(e){}
  var box=document.getElementById("view-all");
  if(!box) return {err:"没有 #view-all"};
  box.scrollTop=900;
  return {scrollH:box.scrollHeight, clientH:box.clientHeight, top:box.scrollTop};
})()`;

const TOP_PROBE = `(function(){
  var btn=document.getElementById("allTop"), box=document.getElementById("view-all");
  if(!btn) return {err:"没有 #allTop"};
  var cs=getComputedStyle(btn), r=btn.getBoundingClientRect();
  return {scrollTop:box.scrollTop, hasShow:btn.classList.contains("show"),
          opacity:cs.opacity, pointer:cs.pointerEvents,
          rect:{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)},
          pos:cs.position, z:cs.zIndex,
          /* 别盖住底栏：按钮底边要在 tabbar 上沿之上 */
          tabTop:(function(){ var t=document.querySelector(".tabbar,.tab-bar,#tabbar"); 
                 return t?Math.round(t.getBoundingClientRect().top):null; })()};
})()`;

const TOP_CLICK = `(function(){
  var box=document.getElementById("view-all");
  document.getElementById("allTop").click();
  return {before:box.scrollTop};
})()`;

const TOP_AFTER = `(function(){
  var box=document.getElementById("view-all"), btn=document.getElementById("allTop");
  return {scrollTop:Math.round(box.scrollTop), show:btn.classList.contains("show")};
})()`;

/* —— ③ 长单词标题 —— */
const DT_STEP = `(function(){
  var ws=["intervention","characteristic","misunderstanding","antidisestablishmentarianism"];
  var out=[];
  ws.forEach(function(t){
    var w=(words||[]).filter(function(x){return String(x.word||"").toLowerCase()===t;})[0];
    out.push({want:t, found:!!w, id:w?w.id:null});
  });
  var hit=out.filter(function(x){return x.found;})[0];
  if(!hit) return {err:"词库里一个都找不到", tried:out};
  openDetail(hit.id);
  return {opened:hit.want, id:hit.id, tried:out};
})()`;

const DT_PROBE = `(function(){
  var el=document.querySelector("#detailWrap .dt2-word");
  if(!el) return {err:"没有 .dt2-word"};
  var r=el.getBoundingClientRect();
  var xs=[].map.call(document.querySelectorAll("#detailWrap .dt2-x"),function(b){
    return Math.round(b.getBoundingClientRect().left); });
  var cs=getComputedStyle(el);
  return {text:el.textContent.trim(), fs:cs.fontSize, lh:cs.lineHeight, ws:cs.whiteSpace,
          wb:cs.wordBreak, h:Math.round(r.height), w:Math.round(r.width),
          right:Math.round(r.right), firstBtnLeft:xs.length?Math.min.apply(null,xs):null,
          overflowX:el.scrollWidth>el.clientWidth+1,
          lines:Math.round(r.height/parseFloat(cs.lineHeight)),
          /* 标题右边界不能压到右侧按钮 */
          clearOfBtns: xs.length ? (r.right<=Math.min.apply(null,xs)+0.5) : null};
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_ui3_' + Date.now());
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
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 3, mobile: true });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return { __ex: (r.exceptionDetails.exception||{}).description };
    return r.result && r.result.value;
  };
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const p = path.join(__dirname, name);
    fs.writeFileSync(p, Buffer.from(s.data, 'base64'));
    return p;
  };

  await sleep(5600);   /* 开屏动画 3.44s */
  console.log('启动', JSON.stringify(await ev(SETUP)));
  await sleep(700);

  /* ① 短语详情 */
  console.log('\n=== ① 短语详情「看 X 词条」 ===');
  console.log('点火', JSON.stringify(await ev(PH_LOAD)));
  await sleep(3200);          /* 1.9MB，file:// 本地读，3s 够 */
  console.log('打开', JSON.stringify(await ev(PH_STEP)));
  await sleep(900);
  /* 按钮区在详情页底部，滚到底才看得见（量数据在滚动前，布局不受影响）。
     滚动容器是 section#view-phd（.view overflow-y:auto），不是 #phdWrap。 */
  await ev(`(function(){ var v=document.getElementById("view-phd");
    if(v) v.scrollTop=v.scrollHeight; return v?v.scrollTop:null; })()`);
  await sleep(300);
  console.log(JSON.stringify(await ev(PH_PROBE), null, 1));
  console.log('截图', await shot('_ui3_phd.png'));

  /* ② 回到顶部 */
  console.log('\n=== ② 回到顶部箭头 ===');
  console.log('滚到 900', JSON.stringify(await ev(TOP_STEP)));
  await sleep(500);
  const before = await ev(TOP_PROBE);
  console.log(JSON.stringify(before, null, 1));
  console.log('截图', await shot('_ui3_top.png'));
  console.log('点击', JSON.stringify(await ev(TOP_CLICK)));
  await sleep(900);
  console.log('点击后', JSON.stringify(await ev(TOP_AFTER)));

  /* ③ 长单词标题 */
  console.log('\n=== ③ 详情页长词标题 ===');
  console.log('打开', JSON.stringify(await ev(DT_STEP)));
  await sleep(700);
  console.log(JSON.stringify(await ev(DT_PROBE), null, 1));
  console.log('截图', await shot('_ui3_detail.png'));

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
