/* 2026-12-01 规则 v1.5 · P14 验收探针：没新词那天仍分三场
   规则依据（4.3 + 用户 2026-12-01 口述「第 3 场当第 2 场、按第 2 场的规则来」）：
     · 一场只装一场该做的：第1场 遗留+检验1+段一 / 第2场 1小时轮+段二 / 第3场 5小时轮+段三
     · 第 2 场真的空了 → 第 3 场的内容搬到第 2 场位置，等 1 小时
     · 哪一场真的没货才跳过；第 1 场就空的，后面那场挪上来、立刻能做
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_no_new_day.png 1 - - _probe_no_new_day.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(n,c,d){ out[n]=c?true:(d===undefined?"FAIL":String(d)); if(!c) errs.push(n); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings), seq=0, T=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderAllViews=function(){}; updateMobileHeader=function(){}; syncUndoBtns=function(){};
    bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩:"+e); }

  function mk(o){
    var w={id:"_nn_"+(_nnt=++seq), bookIds:["cet6"], word:"nn"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _nnt=0;
  function mkSeg(stage, n){
    var a=[], i;
    for(i=0;i<n;i++) a.push(mk({stage:stage, learnedAt:T-20*D, lastResultAt:T-20*D,
      nextReviewAt:T-2*H, okAt:T-20*D}));
    return a;
  }

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.stage2OpenAt=0; settings.segDenom=null;
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; planAllWords=function(){ return words; };

    /* ============ A. 没新词、三段都有货：第 1 场只装段一 ============ */
    words=mkSeg(2,10).concat(mkSeg(4,8), mkSeg(6,6));   /* 段一 / 段二 / 段三 */
    var q1=buildSession();
    ok("A 第 1 场只装段一 10 个", q1.length===10, "装了 "+q1.length);
    ok("A 不含段二/段三的词",
       q1.every(function(w){return (w.stage|0)<=3;}), "档位="+q1.map(function(w){return w.stage;}).join(","));
    ok("A 段二段三还在组里没丢",
       sessionGroups(T,todayStart()).g.seg2.length===8 && sessionGroups(T,todayStart()).g.seg3.length===6);

    /* ============ B. 第 2 场空、第 3 场有货：搬到第 2 场位置 ============ */
    words=mkSeg(4,8).concat(mkSeg(6,6));                /* 只剩段二(8)+段三(6) */
    settings.stage2OpenAt=0;
    var q2=buildSession();
    ok("B 段一空 → 直接装段二 8 个", q2.length===8, "装了 "+q2.length);
    ok("B mSessionSeg=seg2（按第 2 场算）", mSessionSeg==="seg2", mSessionSeg);

    /* C. 第 2 场还在锁里 → 首页看不到 */
    settings.stage2OpenAt=T+1*H;
    ok("C 锁没到点 → stage2Locked 为真", stage2Locked()===true);
    var g3=sessionGroups(T,todayStart()).g;
    ok("C 锁没到点 → 段二被过滤掉", g3.seg2.length===0, "seg2="+g3.seg2.length);
    ok("C 锁没到点 → 段三也被过滤掉", g3.seg3.length===0, "seg3="+g3.seg3.length);
    var q3=buildSession();
    ok("C 锁没到点 → 开场队列为空", q3.length===0, "装了 "+q3.length);

    /* D. 到点自动解锁 */
    settings.stage2OpenAt=T-1;
    ok("D 到点 → stage2Locked 为假", stage2Locked()===false);
    ok("D 到点 → 锁自动清 0", Number(settings.stage2OpenAt)===0, String(settings.stage2OpenAt));
    var q4=buildSession();
    ok("D 到点 → 段二又能做（8 个）", q4.length===8, "装了 "+q4.length);

    /* E. 第 1 场、第 2 场都空，只有第 3 场有货 → 挪到第 1 场位置、立刻能做 */
    words=mkSeg(6,6);
    settings.stage2OpenAt=0;
    var q5=buildSession();
    ok("E 只有段三 → 立刻装 6 个（不等）", q5.length===6, "装了 "+q5.length);
    ok("E mSessionSeg=seg3", mSessionSeg==="seg3", mSessionSeg);

    /* F. armStage2Lock：第 1 场空了、后面还有货 → 写 1 小时后 */
    words=mkSeg(4,8).concat(mkSeg(6,6));
    settings.stage2OpenAt=0;
    var armed=armStage2Lock();
    ok("F 第 1 场做完 → 写解锁时刻", armed===true);
    ok("F 解锁时刻 = 现在 +1 小时",
       Math.abs(Number(settings.stage2OpenAt)-(T+1*H))<2000,
       ((Number(settings.stage2OpenAt)-T)/H).toFixed(2)+"h");
    ok("F 再调一次不重复写", armStage2Lock()===false);

    /* G. 第 1 场还有货时不写锁 */
    words=mkSeg(2,10).concat(mkSeg(4,8));
    settings.stage2OpenAt=0;
    ok("G 第 1 场还有货 → 不写锁", armStage2Lock()===false && !Number(settings.stage2OpenAt));

    /* H. 跨天清锁 */
    settings.stage2OpenAt=T+5*H;
    settings.resetDay="";
    words=[];
    rolloverL1Reset(todayStart());
    ok("H 跨天 → 解锁时刻清 0", Number(settings.stage2OpenAt)===0, String(settings.stage2OpenAt));

    /* I. 有今天新词时不受这条影响（走正常三场） */
    var fresh=[], i;
    for(i=0;i<5;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    words=fresh.concat(mkSeg(2,10), mkSeg(4,8));
    settings.stage2OpenAt=0;
    var q6=buildSession();
    ok("I 有新词 → 第 1 场只装新词 5 个（段一还没开门）",
       q6.length===5, "装了 "+q6.length);
    ok("I 有新词 → mSessionHadFresh=true", mSessionHadFresh===true);
    ok("I 有新词 → 不写第 2 场锁", armStage2Lock()===false);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
