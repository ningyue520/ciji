/* 调试台弹层渲染探针：灌一个假 AndroidBridge，跑一次「开始测试」，截图看版式。
   node _shot_eval.js <html> 324 740 lab.png 3 - - _probe_lab.js 3000 */
(function(){
  var now=Date.now();
  window.AndroidBridge={
    labRun:function(m,d){
      return JSON.stringify({
        ok:true,mode:m,at:now,triggerAt:now+d*1000,calAt:now+d*1000+180000,
        code:123456,calId:88,
        verdict:"没进电池白名单，长时间放置会被清；其余通道都排上了",
        steps:[
          {k:"notif",n:"通知权限",s:1,msg:"已开启"},
          {k:"chan",n:"提醒通道",s:1,msg:"正常（横幅+响铃）"},
          {k:"exact",n:"精确闹钟",s:1,msg:"允许"},
          {k:"battery",n:"电池白名单",s:0,msg:"没加入 → 长时间放置可能被清后台"},
          {k:"calperm",n:"日历权限",s:1,msg:"已授权"},
          {k:"caldb",n:"专属日历「词记」",s:1,msg:"已存在（id=12）"},
          {k:"calwrite",n:"写日历事件",s:1,msg:"已写入，读回时刻一致（+0ms 误差）"},
          {k:"calalert",n:"日历提醒项",s:1,msg:"已挂「准时提醒」"},
          {k:"alarm",n:"排闹钟",s:1,msg:"已提交（精确）"},
          {k:"registered",n:"闹钟已在系统中",s:1,msg:"反查到了，确实排上了"}
        ]
      });
    },
    labReview:function(){
      return JSON.stringify({ok:true,alarmAlive:false,fired:false,overdue:60000,
        calAlive:true,calStart:now+120000,calExdate:"",calPerm:true,firedAt:0,firedNotifOk:false,
        run:{triggerAt:now-60000,code:1,calId:2,mode:"both"},
        verdict:"闹钟已经不在了 → 被系统清理（清后台 / 强行停止），不是排程问题"});
    },
    labSnapshot:function(){
      return JSON.stringify({notif:true,chanOnce:3,chanDaily:3,exact:true,battery:false,
        calPerm:true,calId:12,calCount:2,sdk:34,brand:"Xiaomi 2211133C",
        pkg:"com.wordnote.mobile",pending:{ones:[],daily:null}});
    },
    labCleanup:function(){ return '{"ok":true,"cleared":1}'; },
    copyText:function(){ return true; }
  };
  openLab();
  setTimeout(function(){ labRunNow(); }, 150);
  setTimeout(function(){ labShowSnap(true);
    var b=document.querySelector(".lab-body"); if(b) b.scrollTop=0;
  }, 350);
})();
