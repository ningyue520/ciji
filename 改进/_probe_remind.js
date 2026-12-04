/* 提醒面板验证（v8.28 / 2026-10-31）
   验证 A 批四条：
   ① 自检面板在「非调试版」也显示（__WN_DEBUG=false 是正式包默认值）
   ② 自检输出是人话 + 能给出"哪几项没打开"的结论
   ③ 四个跳系统设置页的按钮两列等宽、不溢出
   ④ 每日兜底提醒状态出现在明细里
   网页里没有 AndroidBridge，所以这里注入一个假桥，专测文案与布局。

   用法：node 改进/_probe_remind.js [宽] [高] [主题] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'light';
const PORT = 9466;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `(function(){ settings.theme=${JSON.stringify(THEME)}; applyTheme();
  return {theme:settings.theme, w:innerWidth, h:innerHeight, debug:window.__WN_DEBUG}; })()`;

/* 打开设置页并展开「学习提醒」 */
const OPEN = `(function(){
  location.hash="#/settings";
  try{ renderView(); }catch(e){ return "renderView "+e.message; }
  var f=document.getElementById("foldRemind"); if(f) f.open=true;
  return {hash:location.hash, active:(document.getElementById("view-settings")||{}).className};
})()`;

/* 注入假桥：默认是「最坏情况」——通知关了、渠道被关、电池没白名单 */
const MOCK = `(function(){
  window.__mockMode="bad";
  window.AndroidBridge={
    debugStatus:function(){
      var bad=window.__mockMode==="bad";
      return JSON.stringify({
        notifEnabled: !bad,
        chanOnce: bad?0:3, chanDaily: bad?1:3,
        exactAlarm: true,
        batteryIgnored: !bad,
        pending:{ones:[{code:190001,triggerAt:Date.now()+3600000,title:"词记",text:"x"}], daily:null},
        pkg:"com.wordnote.mobile"
      });
    },
    notificationsEnabled:function(){ return window.__mockMode!=="bad"; },
    requestNotificationPermission:function(){},
    scheduleReminderEx:function(){ return "ok:190001:exact:"+(Date.now()+5000); },
    cancelReminder:function(){ return "ok"; },
    pruneStaleReminders:function(){ return 0; },
    openNotificationSettings:function(){ window.__clicked=(window.__clicked||"")+"notif,"; },
    openChannelSettings:function(){ window.__clicked=(window.__clicked||"")+"chan,"; },
    openBatterySettings:function(){ window.__clicked=(window.__clicked||"")+"batt,"; },
    openExactAlarmSettings:function(){ window.__clicked=(window.__clicked||"")+"alarm,"; }
  };
  return "mocked";
})()`;

/* 点「开始检查」并把结果读出来 */
const CHECK = `(function(){
  var b=document.getElementById("debugStatusBtn");
  if(!b) return {err:"没有 #debugStatusBtn"};
  b.click();
  var out=document.getElementById("debugStatusOut");
  var ops=document.getElementById("debugStatusOps");
  var rows=[];
  if(ops){
    [].forEach.call(ops.querySelectorAll(".btn"),function(x){
      var r=x.getBoundingClientRect();
      rows.push({t:x.textContent.trim(), w:Math.round(r.width), h:Math.round(r.height),
                 top:Math.round(r.top), of:x.scrollWidth>x.clientWidth+1});
    });
  }
  return {
    /* 别只看 style.display：既要看内联，也要看 CSS 兜底（#debugStatusOut 的 CSS 是 display:none，
       只把内联清空 = 回落到 none，等于没显示） */
    visible: out ? getComputedStyle(out).display!=="none" : false,
    outH: out ? Math.round(out.getBoundingClientRect().height) : 0,
    text: out ? out.textContent : "",
    opsDisplay: ops ? getComputedStyle(ops).display : null,
    opsW: ops ? Math.round(ops.getBoundingClientRect().width) : null,
    btns: rows,
    overflow: rows.filter(function(x){return x.of;}).map(function(x){return x.t;})
  };
})()`;

/* 面板与按钮的显示状态（不点按钮，只看有没有被 __WN_DEBUG 藏掉） */
const PANEL = `(function(){
  var t=document.getElementById("testNotifRow"), d=document.getElementById("debugStatusRow");
  var vis=function(el){ if(!el) return "missing";
    var cs=getComputedStyle(el);
    return (el.style.display==="none"||cs.display==="none") ? "hidden" : "shown"; };
  return {testNotifRow:vis(t), debugStatusRow:vis(d), labelTest:(t?t.querySelector(".s-label").textContent.trim():""),
          labelDbg:(d?d.querySelector(".s-label").textContent.trim():"")};
})()`;

/* 自检输出在折叠面板里，位置靠下，得先滚进视口才截得到 */
const SCROLL = `(function(){
  var o=document.getElementById("debugStatusOut");
  if(!o) return null;
  o.scrollIntoView({block:"center"});
  var r=o.getBoundingClientRect();
  return {top:Math.round(r.top), h:Math.round(r.height)};
})()`;

const CLICK_OP = i => `(function(){
  var ops=document.getElementById("debugStatusOps");
  if(!ops) return "no ops";
  var bs=ops.querySelectorAll(".btn");
  if(!bs[${i}]) return "no btn ${i}";
  bs[${i}].click();
  return window.__clicked||"(没触发)";
})()`;

(async () => {
  const userDir = path.join(os.tmpdir(), 'wn_probe_remind_' + Date.now());
  fs.mkdirSync(userDir, { recursive: true });
  const args = [
    '--headless=new', `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${userDir}`, '--allow-file-access-from-files',
    '--window-size=' + (W + 120) + ',' + (H + 160),
    '--hide-scrollbars', 'about:blank'
  ];
  const proc = spawn(EDGE, args, { stdio: 'ignore' });
  let ws = null, id = 0;
  const pending = new Map();

  const connect = async () => {
    for (let i = 0; i < 60; i++) {
      try {
        const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
        const list = await r.json();
        const page = list.find(t => t.type === 'page');
        if (page) {
          ws = new WebSocket(page.webSocketDebuggerUrl);
          await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
          ws.onmessage = e => {
            const m = JSON.parse(e.data);
            if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
          };
          return true;
        }
      } catch (e) { }
      await sleep(300);
    }
    return false;
  };
  const send = (method, params) => new Promise(res => {
    const mid = ++id; pending.set(mid, res);
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) return { err: r.result.exceptionDetails.text };
    return r.result && r.result.result ? r.result.result.value : null;
  };
  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    if (r.result && r.result.data) {
      fs.writeFileSync(path.join(__dirname, name), Buffer.from(r.result.data, 'base64'));
      return true;
    }
    return false;
  };

  if (!await connect()) { console.log('连不上 Edge'); proc.kill(); return; }
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Page.navigate', { url: HTML });
  await sleep(6000);   /* 开屏动画 3.44s，得等它走完 */
  await send('Emulation.setDeviceMetricsOverride',
    { width: W, height: H, deviceScaleFactor: 2, mobile: true });

  console.log('设置：', JSON.stringify(await ev(SETUP)), `视口 ${W}x${H}`);
  console.log('\n=== ① 面板是否对正式版可见 ===');
  console.log(JSON.stringify(await ev(OPEN)));
  console.log(JSON.stringify(await ev(PANEL)));

  console.log('\n=== ② 注入假桥（最坏情况：通知关了 + 渠道关了 + 无白名单）===');
  console.log(await ev(MOCK));
  await ev('location.hash="#/settings"; renderView();');
  await ev('var f=document.getElementById("foldRemind"); if(f) f.open=true;');
  await sleep(300);
  console.log(JSON.stringify(await ev(CHECK), null, 1));
  await sleep(300);
  console.log('滚动到输出区:', JSON.stringify(await ev(SCROLL)));
  await sleep(500);
  await shot('_remind_bad.png');

  console.log('\n=== ③ 四个跳转按钮真的能调到桥 ===');
  for (let i = 0; i < 4; i++) console.log(' 按钮' + i + ' →', await ev(CLICK_OP(i)));

  console.log('\n=== ④ 全部正常时的结论行 ===');
  await ev('window.__mockMode="good";');
  console.log(JSON.stringify(await ev(CHECK), null, 1));
  await sleep(300);
  await ev(SCROLL);
  await sleep(500);
  await shot('_remind_good.png');

  proc.kill();
  console.log('\n截图：改进/_remind_bad.png / _remind_good.png');
})();
