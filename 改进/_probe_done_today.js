/* 2026-11-12 结算页「今天合计」验收探针（102 表 F）
   用户拍板口径（先写在这里，不许照着实现改期望值）：
   · 大字     = 今天（04:00 逻辑日）答过的不同词数 —— 与顶栏「已学 x/y」同源；
   · 今日认识/回炉 = 今天点按钮的次数 —— 与统计页「今日 N 次」同源；
   · 今日用时 = 今天各轮用时之和，每轮结算并一次账，回看不许继续涨；老存档无 ms 显示「—」；
   · 时间轴第一行是「今天」，后两行是将来要回来的复习，不是历史记录；
   · 使用说明要有「做完之后的小票」一节，且统计页那条「格子只增不减」的过期说法要改掉。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_done_today.js 6000
   只改内存里的合成词与统计，写盘/toast/音效/倒计时全换空操作，最后还原。 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var realNow=Date.now, realWords=words, realStats=studyStats,
      realSettings=JSON.stringify(settings),
      realSess={ok:mSessOk,ng:mSessNg,t0:mSessT0,end:mSessEndAt,learned:mLearned,active:mSessionActive};
  var T=0, seq=0;

  function mk(o){
    var w={id:"_pdt_"+(++seq), bookIds:["cet6"], word:"pdt"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseTotal:0, lastResultAt:null, markAt:null,
      archived:false, createdAt:T, learnedAt:null};
    for(var k in o) w[k]=o[k];
    return w;
  }
  function txt(sel){ var e=document.querySelector(sel); return e?e.textContent.trim():"<无>"; }
  function big(){ return txt(".k-big b"); }
  function g3(){ return [].map.call(document.querySelectorAll(".k-g3 b"),function(e){return e.textContent.trim();}); }
  function g3lab(){ return [].map.call(document.querySelectorAll(".k-g3 span"),function(e){return e.textContent.trim();}); }
  function tl(){ return [].map.call(document.querySelectorAll(".rsb-row"),function(r){
    return {when:r.querySelector(".rsb-em").textContent.trim(),
            n:+r.querySelector(".rsb-vn").textContent.trim().replace(/[^0-9]/g,""),
            note:r.querySelector(".rsb-nt").textContent.trim()};
  }); }
  function todayMs(){ var d=studyStats.days[dayKey(T)]; return d&&d.ms||0; }
  function draw(n){ renderDeckDone(document.getElementById("deckArea"), n); }

  try{
    /* ---- 桩：不写盘、不发声、不真起定时器 ---- */
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    sfxDone=function(){}; sfxStamp=function(){}; playAnimSfx=function(){};
    wireDoneButtons=function(){}; wireHomeFootQuote=function(){};
    nextReviewIn=function(){ return null; };
    reviewBatches=function(){ return [{at:T+3600e3,n:5},{at:T+7200e3,n:19}]; };
    T=dayStartOf(realNow())+18*3600e3;         /* 当天 18:00，稳稳在 4 点之后 */
    Date.now=function(){ return T; };
    settings.doneStyle="k"; settings.studyMode="word"; settings.dailyNew=33;

    /* ---- 造数据：今天答过 67 个不同的词；今天点过 81 次认识 / 2 次回炉 ---- */
    var ws=[];
    for(var i=0;i<67;i++){
      var at=T-(67-i)*60e3;                    /* 今天 04:00 之后，且都 <= now */
      ws.push(mk({learnedAt:at-3600e3, lastResultAt:at, okAt:at, nextReviewAt:T+3600e3}));
    }
    for(var j=0;j<10;j++) ws.push(mk({learnedAt:T-7200e3}));   /* 没答过的，不计入 todayProgress */
    words=ws;
    studyStats={days:{}};
    studyStats.days[dayKey(T)]={ok:81, ng:2, nw:40};          /* 老存档：没有 ms 字段 */

    /* ---- 场景一：最后一轮只答了 9 个、用了 16 秒，但票上必须写今天合计 ---- */
    mSessOk=9; mSessNg=0; mLearned=9; mSessEndAt=0; mSessT0=T-16*1000;
    mSessionActive=true;
    draw(9);

    ok("大字 = 今天答过的不同词数 67（不是本轮 9）", big()==="67", big());
    ok("todayProgress 同源 = 67", todayProgress().passed===67, todayProgress().passed);
    ok("今日认识 = 今天 81 次（不是本轮 9）", g3()[0]==="81", g3().join("|"));
    ok("今日回炉 = 今天 2 次", g3()[1]==="2", g3().join("|"));
    ok("今日用时 = 本轮 16 秒并进今天 → 0:16", g3()[2]==="0:16", g3().join("|"));
    ok("三格标签写明「今日」", g3lab().join("|")==="今日认识|今日回炉|今日用时", g3lab().join("|"));
    ok("今天累计用时只并账一次（16 秒）", todayMs()===16, todayMs());

    var rows=tl();
    ok("时间轴第一行写「今天」", rows[0] && rows[0].when==="今天", JSON.stringify(rows[0]));
    ok("时间轴第一行数字 = 67，跟大字一致", rows[0] && rows[0].n===67, JSON.stringify(rows[0]));
    ok("「一次过完」改成按今天实际回炉数写", rows[0] && rows[0].note.indexOf("回炉 2 次")>=0, JSON.stringify(rows[0]));
    ok("后两行是未来复习预告 5 / 19 个", rows[1] && rows[1].n===5 && rows[2] && rows[2].n===19,
       JSON.stringify(rows.slice(1)));
    ok("后两行标签改为「接下来回来 / 再往后回来」",
       rows[1] && rows[1].note==="接下来回来" && rows[2] && rows[2].note==="再往后回来",
       JSON.stringify(rows.slice(1)));
    ok("全页不再出现「第一轮复习 / 第二轮」这种像历史的标签",
       document.getElementById("deckArea").textContent.indexOf("第一轮复习")<0, "仍出现");

    /* ---- 场景二：回看结算页，用时不能自己往上涨 ---- */
    T=T+5*60*1000;
    Date.now=function(){ return T; };
    draw(9);
    ok("回看时用时仍是 0:16（不随时间涨）", g3()[2]==="0:16", g3().join("|"));
    ok("回看不重复并账（仍 16 秒）", todayMs()===16, todayMs());

    /* ---- 场景三：再开一轮 30 秒，今天用时应累加到 46 秒 ---- */
    resetSessStat();                            /* 模拟 startSession 重新计时 */
    mSessT0=T-30*1000; mLearned=5; mSessionActive=true;
    draw(5);
    ok("第二轮 30 秒并账后累计 46 秒", todayMs()===46, todayMs());
    ok("票上今日用时显示 0:46", g3()[2]==="0:46", g3().join("|"));
    ok("大字仍按今天不同词数（不因多一轮变成 72）", big()==="67", big());

    /* ---- 场景四：三套版式共用同一份数据 ---- */
    settings.doneStyle="n"; draw(5);
    ok("折线版大字同为 67", txt(".n-hero .n b")==="67", txt(".n-hero .n b"));
    ok("折线版三格同为 81/2/0:46",
       [].map.call(document.querySelectorAll(".n-g3 b"),function(e){return e.textContent.trim();}).join("|")==="81|2|0:46",
       [].map.call(document.querySelectorAll(".n-g3 b"),function(e){return e.textContent.trim();}).join("|"));
    settings.doneStyle="i"; draw(5);
    ok("头图版大字同为 67", txt(".i-bnum b")==="67", txt(".i-bnum b"));
    ok("头图版三格同为 81/2/0:46",
       [].map.call(document.querySelectorAll(".i-bstats b"),function(e){return e.textContent.trim();}).join("|")==="81|2|0:46",
       [].map.call(document.querySelectorAll(".i-bstats b"),function(e){return e.textContent.trim();}).join("|"));
    settings.doneStyle="k"; draw(5);

    /* ---- 场景五：老存档没有 ms，也不该显示成 0:00 或本轮时长 ---- */
    delete studyStats.days[dayKey(T)].ms;
    mSessT0=0; mSessEndAt=0; mLearned=0;
    draw(0);
    ok("没有累计数据时用时显示「—」", g3()[2]==="—", g3().join("|"));

    /* ---- 场景六：使用说明 ---- */
    var help=(window.WN_HELP||[]);
    var doneSec=help.filter(function(s){return s.page==="done";})[0];
    ok("帮助新增「做完之后的小票」一节", !!doneSec, "缺 done 分节");
    ok("说明里写明「今天合计，不是最后一轮」",
       !!doneSec && doneSec.items.some(function(it){return it.t.indexOf("今天合计")>=0 && it.d.indexOf("补不回来")>=0;}),
       "缺口径说明");
    ok("说明里写明时间轴后两行是预告",
       !!doneSec && doneSec.items.some(function(it){return it.d.indexOf("不是已经做过")>=0;}), "缺预告说明");
    var statsSec=help.filter(function(s){return s.page==="stats";})[0];
    ok("统计页那条过期的「只增不减」已改掉",
       !!statsSec && !statsSec.items.some(function(it){return it.d.indexOf("只增不减")>=0;}), "仍写着只增不减");
    ok("统计页那条改成「一进来满格、越记越少」",
       !!statsSec && statsSec.items.some(function(it){return it.d.indexOf("一进来满格")>=0 && it.d.indexOf("做完变空")>=0;}),
       "未写对");

    /* ---- 探针跑完停在真实效果上，供人眼看截图（方向性改动必须眼见为实） ---- */
    studyStats.days[dayKey(T)]={ok:81, ng:2, nw:40, ms:46};
    mSessT0=T-30*1000; mSessEndAt=T; mLearned=5;
    settings.doneStyle="k";
    draw(5);

  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }
  Date.now=realNow; words=realWords; studyStats=realStats;
  mSessOk=realSess.ok; mSessNg=realSess.ng; mSessT0=realSess.t0;
  mSessEndAt=realSess.end; mLearned=realSess.learned; mSessionActive=realSess.active;
  try{ settings=JSON.parse(realSettings); }catch(e){}
  out["结论"]=errs.length?("失败 "+errs.length+" 项："+errs.join(" / ")):"全部通过";
  out.ALL_PASS=!errs.length; out.bad=errs;
  console.log("注入结果 "+JSON.stringify(out));
  return out;
})();
