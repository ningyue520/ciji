/* 通知链路修复验收探针（2026-11-08，v9.2）
   专测 resyncReminder() 新加的三态判断：
     ① 这声已经响过            → 不再补发（修「同一条提醒反复来」）
     ② 没到点 + 系统闹钟还挂着 → 不重排（修「每次切前台删建一次日历事件」）
     ③ 闹钟确实被系统清掉      → 仍走原来的自愈补发
     ④ 桥不存在（网页预览/老包）→ 走原逻辑，向后兼容
     ⑤ 每日提醒响过，不该误拦单次提醒
     ⑥ 没到点但闹钟被清掉      → 重排到原时刻，不提前到 5 分钟后
   只改内存里的 settings 与 AndroidBridge 桩，不动真实存档、不落盘。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 740 x.png 1 - - _probe_notice.js 4000
*/
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var realBridge=window.AndroidBridge, realSave=saveData, realNow=Date.now, calls;
  function install(fi){
    calls={schedule:0,cancel:0,info:0,lastDelay:0};
    window.AndroidBridge={
      getReminderFireInfo:function(){ calls.info++; return fi; },
      scheduleReminderEx:function(delay){
        calls.schedule++; calls.lastDelay=delay;
        return "ok:777:0:"+(Date.now()+delay)+":0";
      },
      cancelReminder:function(){ calls.cancel++; }
    };
    saveData=function(){};
  }
  function run(triggerAt, fi){
    install(fi);
    settings.remindState={code:12345, triggerAt:triggerAt};
    resyncReminder();
    return {s:calls.schedule,c:calls.cancel,i:calls.info};
  }
  try{
    var now=Date.now();
    Date.now=function(){ return now; };

    var r1=run(now-60000, (now-30000)+":12345:0");
    ok("① 已响过 → 不补发、不重排", r1.s===0 && r1.c===0, JSON.stringify(r1));

    var r2=run(now+600000, "0:0:1");
    ok("② 没到点且闹钟还挂着 → 不删建日历事件", r2.s===0 && r2.c===0, JSON.stringify(r2));

    var r3=run(now-60000, "0:0:0");
    ok("③ 真被清掉 → 仍走自愈补发", r3.s===1, JSON.stringify(r3));

    install("0:0:0");
    delete window.AndroidBridge.getReminderFireInfo;
    settings.remindState={code:12345, triggerAt:now-60000};
    resyncReminder();
    ok("④ 桥不存在 → 向后兼容仍补发", calls.schedule===1, JSON.stringify({s:calls.schedule}));

    install((now-30000)+":1900000001:0");
    settings.remindState={code:12345, triggerAt:now-60000};
    resyncReminder();
    ok("⑤ 每日提醒响过不会误拦单次提醒", calls.schedule===1, JSON.stringify({s:calls.schedule}));

    install("0:0:0");
    settings.remindState={code:12345, triggerAt:now+600000};
    resyncReminder();
    ok("⑥ 没到点但被清掉 → 重排到原时刻",
       calls.schedule===1 && settings.remindState.triggerAt>=now+590000,
       JSON.stringify({s:calls.schedule,at:settings.remindState.triggerAt,delay:calls.lastDelay}));
  }catch(err){ out["异常"]=String(err&&err.stack||err); errs.push("异常"); }

  window.AndroidBridge=realBridge; saveData=realSave; Date.now=realNow;
  delete settings.remindState;
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  return out;
})();
