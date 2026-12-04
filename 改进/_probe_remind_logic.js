/* 提醒重排逻辑验证（v8.28）
   只测 JS 侧两条核心逻辑，不截图：
   ① resyncReminder()：提醒已过期 → 必须 cancel 旧 code 再顺延到 5 分钟后重排；
      过期超过 6 小时 → 认为用户早就不需要了，清掉状态。
   ② syncReminderToReview()：用户设过提醒后，下一轮复习时间变了 → 提醒跟着挪；
      差不到 90 秒 → 不动（避免每答一个词就设一次闹钟）。

   用法：node 改进/_probe_remind_logic.js */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const PORT = 9467;
const sleep = ms => new Promise(r => setTimeout(r, ms));

/* 假桥：只记调用，不真的排闹钟 */
const MOCK = `(function(){
  window.__calls=[];
  window.AndroidBridge={
    scheduleReminderEx:function(delay,t,txt,daily,dtime){
      window.__calls.push({fn:"schedule", delay:Math.round(delay), daily:daily});
      return "ok:"+(190000+(window.__calls.length)) + ":exact:" + (Date.now()+Math.round(delay));
    },
    cancelReminder:function(code){ window.__calls.push({fn:"cancel", code:code}); return "ok"; },
    notificationsEnabled:function(){ return true; },
    pruneStaleReminders:function(){ return 0; }
  };
  /* 存档别真写，免得污染探针环境 */
  window.__realSaveData=saveData;
  saveData=function(){};
  return "ok";
})()`;

/* 清空所有词的复习安排，只留可控的那一个 */
const CLEAN = `(function(){
  words.forEach(function(w){ w.nextReviewAt=null; w.archived=false; });
  return words.length;
})()`;

const CASE_EXPIRED = `(function(){
  window.__calls=[];
  var now=Date.now();
  /* 2 小时前就该响，但没响（App 当时被杀） */
  settings.remindState={code:555, triggerAt: now-2*3600*1000};
  resyncReminder();
  return {calls:window.__calls, state:settings.remindState,
          delayMin:window.__calls.filter(function(c){return c.fn==="schedule";})
                   .map(function(c){return Math.round(c.delay/60000);})};
})()`;

const CASE_TOOOLD = `(function(){
  window.__calls=[];
  var now=Date.now();
  settings.remindState={code:556, triggerAt: now-7*3600*1000};
  resyncReminder();
  return {calls:window.__calls, state:settings.remindState||null};
})()`;

const CASE_FUTURE = `(function(){
  window.__calls=[];
  var now=Date.now();
  words[0].learnedAt=now-1000; words[0].nextReviewAt=now+3600*1000;
  settings.remindState={code:557, triggerAt: now+20*60*1000};   /* 用户设的是 20 分钟后 */
  var changed=syncReminderToReview();
  return {changed:changed, calls:window.__calls, state:settings.remindState,
          leftH:Math.round(nextReviewIn()/3600000),
          newDelayMin:window.__calls.filter(function(c){return c.fn==="schedule";})
                      .map(function(c){return Math.round(c.delay/60000);})};
})()`;

const CASE_CLOSE = `(function(){
  window.__calls=[];
  var now=Date.now();
  var target=now+3600*1000;
  words[0].nextReviewAt=target;
  /* 与下一轮只差 30 秒 → 不该重排 */
  settings.remindState={code:558, triggerAt: target-30000};
  var changed=syncReminderToReview();
  return {changed:changed, calls:window.__calls};
})()`;

(async () => {
  const userDir = path.join(os.tmpdir(), 'wn_remind_logic_' + Date.now());
  fs.mkdirSync(userDir, { recursive: true });
  const proc = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${userDir}`, '--allow-file-access-from-files',
    '--window-size=440,860', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });

  let ws = null, id = 0;
  const pending = new Map();
  for (let i = 0; i < 60 && !ws; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find(t => t.type === 'page');
      if (page) {
        ws = new WebSocket(page.webSocketDebuggerUrl);
        await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
        ws.onmessage = e => {
          const m = JSON.parse(e.data);
          if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
        };
      }
    } catch (e) { }
    if (!ws) await sleep(300);
  }
  if (!ws) { console.log('连不上 Edge'); proc.kill(); return; }

  const send = (method, params) => new Promise(res => {
    const mid = ++id; pending.set(mid, res);
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) return { err: JSON.stringify(r.result.exceptionDetails).slice(0, 300) };
    return r.result && r.result.result ? r.result.result.value : null;
  };

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Page.navigate', { url: HTML });
  await sleep(6000);

  console.log('注入假桥：', await ev(MOCK));
  console.log('清空词的复习安排：', await ev(CLEAN));

  console.log('\n=== ① 提醒过期 2 小时（被系统清过，没响）===');
  console.log(JSON.stringify(await ev(CASE_EXPIRED), null, 1));
  console.log('期望：先 cancel 555，再按 5 分钟后重排；state.code 换成新值（不再是 555）');

  console.log('\n=== ② 过期 7 小时（早就不需要了）===');
  console.log(JSON.stringify(await ev(CASE_TOOOLD), null, 1));
  console.log('期望：一次桥调用都没有，state 被清成 null');

  console.log('\n=== ③ 用户设 20 分钟后，但下一轮复习是 3 小时后 ===');
  console.log(JSON.stringify(await ev(CASE_FUTURE), null, 1));
  console.log('期望：changed=true，cancel 557，新 delay≈180 分钟（跟随下一轮）');

  console.log('\n=== ④ 提醒与下一轮只差 30 秒（不该动）===');
  console.log(JSON.stringify(await ev(CASE_CLOSE), null, 1));
  console.log('期望：changed=false，零桥调用');

  proc.kill();
})();
