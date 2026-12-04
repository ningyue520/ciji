/* 设置开关配色 + 同族列表点按/长按 诊断（2026-10-31）
   验三件事：
   1) 深色主题下「单词|短语」开关的激活格是不是 Bee 黄 #F5C445（不是原来的 ink 白）
   2) 点一下同族短语 → 就地展开例句（不跳详情）
   3) 长按 520ms → 跳到那条短语的详情（hash 变 #/phd?p=...）
   用法：node 改进/_probe_fam.js [宽] [高] [主题] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'dark';
const OUTP = process.argv[5] || '';
const PORT = 9434;

const sleep = ms => new Promise(r => setTimeout(r, ms));

/* 阶段一：进设置页，量开关 */
const SETTINGS = `
(function(){
  var o={};
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  if(typeof settings.studyMode!=="undefined") settings.studyMode="phrase";
  currentView="settings";
  if(location.hash!=="#/settings") location.hash="#/settings";
  document.querySelectorAll(".view").forEach(function(v){ v.classList.toggle("active", v.id==="view-settings"); });
  if(typeof renderSettings==="function") renderSettings();
  var sw=document.getElementById("modeSw");
  if(!sw){ o.err="没有 modeSw"; return o; }
  var on=sw.querySelector("span.on"), off=sw.querySelector("span:not(.on)");
  var cs=function(el){ if(!el) return null; var s=getComputedStyle(el);
    return {t:el.textContent.trim(), bg:s.backgroundColor, fg:s.color, fs:s.fontSize}; };
  o.on=cs(on); o.off=cs(off);
  o.swW=Math.round(sw.getBoundingClientRect().width);
  o.foldVal=(document.getElementById("foldPlanVal")||{}).textContent||"";
  o.foldOv=function(){ var v=document.getElementById("foldPlanVal"); return v? v.scrollWidth-v.clientWidth : null; }();
  o.rowW=function(){ var s=sw.closest("summary"); return s? {w:Math.round(s.clientWidth), sw:s.scrollWidth}:null; }();
  return o;
})()`;

/* 阶段二：打开短语详情，量同族列表 */
const PHD = `
(function(){
  var o={};
  openPhd("look up");
  try{ renderPhd(); }catch(e){ o.err=String(e); return o; }
  var rows=document.querySelectorAll(".phd-fam-row");
  o.rows=rows.length;
  o.tip=(document.querySelector(".phd-fam-tip")||{}).textContent||"";
  if(!rows.length) return o;
  var r0=rows[0];
  o.egCount=r0.querySelectorAll(".phd-fam-eg").length;
  o.egHidden=r0.querySelector(".phd-fam-eg").hidden;
  o.carrot=(r0.querySelector(".no i.ca")||{}).textContent||"";
  /* 找一条不是当前条、且带例句的，点它 */
  var target=null;
  for(var i=0;i<rows.length;i++){
    if(rows[i].classList.contains("now")) continue;
    var b=rows[i].querySelector(".phd-fam-eg");
    if(b && !b.querySelector(".none")){ target=rows[i]; o.idx=i; break; }
  }
  if(!target){ o.err="没有可展开的行"; return o; }
  o.rowText=target.querySelector(".en").textContent+" / "+((target.querySelector(".cn")||{}).textContent||"");
  target.click();
  o.afterOpen={ open:target.classList.contains("open"), hidden:target.querySelector(".phd-fam-eg").hidden,
    eg:(target.querySelector(".phd-fam-eg .e")||{}).textContent||"",
    zh:(target.querySelector(".phd-fam-eg .z")||{}).textContent||"",
    h:Math.round(target.getBoundingClientRect().height) };
  o.hashAfterClick=location.hash;
  return o;
})()`;

/* 阶段三：再点一次收起 */
const TOGGLE_OFF = `
(function(){
  var rows=document.querySelectorAll(".phd-fam-row");
  var el=null;
  for(var i=0;i<rows.length;i++){ if(rows[i].classList.contains("open")){ el=rows[i]; break; } }
  if(!el) return {err:"没有展开着的行"};
  el.click();
  return { open:el.classList.contains("open"), hidden:el.querySelector(".phd-fam-eg").hidden };
})()`;

/* 阶段四：长按。pointerdown 之后靠页面里的 setTimeout 触发，外层等 800ms 再查 */
const LONGPRESS_DOWN = `
(function(){
  window.__famBefore=location.hash;
  var rows=document.querySelectorAll(".phd-fam-row");
  var el=null;
  for(var i=0;i<rows.length;i++){ if(!rows[i].classList.contains("now")){ el=rows[i]; break; } }
  if(!el) return {err:"没有可长按的行"};
  window.__famTarget=el.dataset.fam;
  el.dispatchEvent(new PointerEvent("pointerdown",{bubbles:true,clientX:120,clientY:300,button:0}));
  return { target:el.dataset.fam, pressing:el.classList.contains("pressing") };
})()`;

const LONGPRESS_UP = `
(function(){
  var rows=document.querySelectorAll(".phd-fam-row");
  return { hash:location.hash, before:window.__famBefore, target:window.__famTarget,
    openCount:document.querySelectorAll(".phd-fam-row.open").length,
    title:(document.querySelector(".phd-word")||{}).textContent||"" };
})()`;

/* 阶段五：滑一下不该触发展开（模拟手指竖向拖动取消长按） */
const SWIPE = `
(function(){
  var rows=document.querySelectorAll(".phd-fam-row");
  var el=null;
  for(var i=0;i<rows.length;i++){ if(!rows[i].classList.contains("now")){ el=rows[i]; break; } }
  if(!el) return {err:"no row"};
  var before=location.hash;
  el.dispatchEvent(new PointerEvent("pointerdown",{bubbles:true,clientX:120,clientY:300,button:0}));
  el.dispatchEvent(new PointerEvent("pointermove",{bubbles:true,clientX:124,clientY:360,button:0}));
  el.dispatchEvent(new PointerEvent("pointerup",{bubbles:true,clientX:124,clientY:360,button:0}));
  window.__swipeBefore=before;
  return { cancelled:!el.classList.contains("pressing") };
})()`;

async function main() {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'wnprobe-'));
  const child = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
    '--remote-debugging-port=' + PORT,
    '--user-data-dir=' + profile,
    '--window-size=' + W + ',' + H,
    '--force-device-scale-factor=2',
    HTML
  ], { stdio: 'ignore' });

  let targets = null;
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      targets = await r.json();
      if (targets.some(t => t.type === 'page' && t.webSocketDebuggerUrl)) break;
    } catch (e) { /* 还没起 */ }
  }
  if (!targets) { console.error('连不上调试端口'); child.kill(); process.exit(1); }
  const page = targets.find(t => t.type === 'page' && t.webSocketDebuggerUrl);

  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0; const waiters = new Map();
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && waiters.has(m.id)) { waiters.get(m.id)(m.result); waiters.delete(m.id); }
  };
  const send = (method, params = {}) => new Promise(res => {
    const i = ++id; waiters.set(i, res);
    ws.send(JSON.stringify({ id: i, method, params }));
  });

  await send('Runtime.enable');
  await send('Page.enable');
  /* --window-size 在 headless 里不等于 CSS 视口（实测 324 给到 427），
     要量 324 必须显式覆盖 metrics，否则「不溢出」是假的。 */
  await send('Emulation.setDeviceMetricsOverride', {
    width: W, height: H, deviceScaleFactor: 3, mobile: true
  });
  await sleep(5600);   /* 开屏动画 3.44s，不等它走完截到的全是门 */
  const vp = await send('Runtime.evaluate', { expression: '({w:innerWidth,h:innerHeight,dpr:devicePixelRatio})', returnByValue: true });
  console.log('视口', JSON.stringify(vp.result && vp.result.value));

  const shot = async (suffix) => {
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    if (!r || !r.data) { console.log('截图失败 ' + suffix, JSON.stringify(r).slice(0, 160)); return; }
    const f = OUTP.replace(/\.png$/, suffix + '.png');
    fs.writeFileSync(f, Buffer.from(r.data, 'base64'));
    console.log('已保存', f);
  };

  const ev1 = await send('Runtime.evaluate', { expression: SETTINGS, returnByValue: true });
  console.log('开关', JSON.stringify(ev1.result && ev1.result.value, null, 1));
  if (OUTP) await shot('_sw');

  /* 短语数据是懒加载的：不等它就 openPhd，只会拿到「正在准备短语…」 */
  await send('Runtime.evaluate', { expression:
    '(function(){ if(typeof WN_PH!=="undefined"){ window.__phReady=1; return; }' +
    ' if(typeof ensurePhraseData==="function"){ ensurePhraseData(function(){ window.__phReady=1; }); } })()' });
  for (let i = 0; i < 40; i++) {
    await sleep(300);
    const r = await send('Runtime.evaluate', { expression: '!!window.__phReady', returnByValue: true });
    if (r.result && r.result.value) break;
  }
  console.log('短语数据就绪', JSON.stringify(await send('Runtime.evaluate', { expression: '({ready:!!window.__phReady, ph:typeof WN_PH})', returnByValue: true }).then(r => r.result && r.result.value)));

  const ev2 = await send('Runtime.evaluate', { expression: PHD, returnByValue: true });
  console.log('详情+点开', JSON.stringify(ev2.result && ev2.result.value, null, 1));
  if (OUTP) await shot('_fam');

  /* 点开之后页面若还有一次异步重绘（openPhd 的 hashchange），展开态会被 innerHTML 洗掉。
     等 900ms 再查，这就是真机上用户的体感。 */
  await sleep(900);
  const hold = await send('Runtime.evaluate', { expression:
    '({open:document.querySelectorAll(".phd-fam-row.open").length,' +
    ' egVisible:[].filter.call(document.querySelectorAll(".phd-fam-eg"),function(e){return !e.hidden;}).length,' +
    ' rowH:(function(){var r=document.querySelector(".phd-fam-row.open"); return r? Math.round(r.getBoundingClientRect().height):null;})(),' +
    ' viewActive:(document.getElementById("view-phd")||{}).className})', returnByValue: true });
  console.log('点开后等 900ms', JSON.stringify(hold.result && hold.result.value));
  if (OUTP) await shot('_open');

  const ev3 = await send('Runtime.evaluate', { expression: TOGGLE_OFF, returnByValue: true });
  console.log('再点收起', JSON.stringify(ev3.result && ev3.result.value));

  const ev4 = await send('Runtime.evaluate', { expression: SWIPE, returnByValue: true });
  console.log('滑动取消', JSON.stringify(ev4.result && ev4.result.value));
  await sleep(700);
  const ev4b = await send('Runtime.evaluate', { expression: '({hash:location.hash,open:document.querySelectorAll(".phd-fam-row.open").length})', returnByValue: true });
  console.log('滑动后(不该跳走)', JSON.stringify(ev4b.result && ev4b.result.value));

  const ev5 = await send('Runtime.evaluate', { expression: 'location.hash="#/phd?p="+encodeURIComponent("look up"); renderPhd(); "ok"', returnByValue: true });
  await sleep(400);
  const ev6 = await send('Runtime.evaluate', { expression: LONGPRESS_DOWN, returnByValue: true });
  console.log('长按按下', JSON.stringify(ev6.result && ev6.result.value));
  await sleep(900);
  const ev7 = await send('Runtime.evaluate', { expression: LONGPRESS_UP, returnByValue: true });
  console.log('长按后', JSON.stringify(ev7.result && ev7.result.value, null, 1));

  ws.close(); child.kill();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
}
main().catch(e => { console.error(e); process.exit(1); });
