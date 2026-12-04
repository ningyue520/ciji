/* 2026-12-01 规则 v1.5 · P13 验收探针：一轮没做完 = 整批退回
   规则依据：
     5.4  这一轮里哪怕只差一个没做完，整轮都算没做完；跨 4 点才触发退回。
          做过的也不升档；退回原档位不是 L0，不占新词名额。
     5.6  1 小时轮：碰过（有词升到 L2 以上）→ 整批退回 L1 进遗留；
          一个都没碰（全部停在 L1）→ 按第 10 章归零成 L0 新词、占名额。
          5 小时轮：不看碰没碰过，一律退回 L2 进遗留。
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_rollover_c.png 1 - - _probe_rollover_c.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(n,c,d){ out[n]=c?true:(d===undefined?"FAIL":String(d)); if(!c) errs.push(n); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings), seq=0, T=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderAllViews=function(){}; updateMobileHeader=function(){}; syncUndoBtns=function(){};
    bumpStat=function(){}; pushUndo=function(){}; planAllWords=function(){ return words; };
  }catch(e){ errs.push("桩:"+e); }

  function mk(o){
    var w={id:"_rc_"+(_rct=++seq), bookIds:["cet6"], word:"rc"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _rct=0;
  function reset(){ settings.resetDay=""; }
  function cut(){ return dayCutAt(todayStart()); }
  function overdue(){ return cut()-H; }                 /* 昨天 04:00 前后，肯定 < 今天 04:00 */

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; planAllWords=function(){ return words; };
    var BATCH=T-3*D;                                    /* 三天前发的一批 */

    /* ============ A. 1 小时轮做一半（10 做 + 10 没做）→ 整批退回 L1 ============ */
    var a1=[], a2=[], i;
    for(i=0;i<10;i++) a1.push(mk({stage:1, learnedAt:BATCH, lastResultAt:T-6*H, nextReviewAt:T+5*H}));  /* 做过的，已升 L2 */
    for(i=0;i<10;i++) a2.push(mk({stage:0, learnedAt:BATCH, lastResultAt:T-8*H, nextReviewAt:overdue()}));
    words=a1.concat(a2);
    reset(); rolloverL1Reset(todayStart());
    ok("A 1小时轮做一半 → 20 个全退回 L1",
       words.every(function(w){return (w.stage|0)===0;}), "stage 集合="+words.map(function(w){return w.stage;}).join(","));
    ok("A 20 个到期都压到 04:00 之前（能落遗留）",
       words.every(function(w){return w.nextReviewAt<cut();}), "最早="+(words[0].nextReviewAt<cut()));
    ok("A 不占新词名额（learnedAt 没改成今天）",
       words.every(function(w){return w.learnedAt===BATCH;}), "learnedAt="+words[0].learnedAt+" vs "+BATCH);
    ok("A 全部落 carry（昨日遗留）",
       words.every(function(w){return dueBucket(w,T,todayStart())==="carry";}),
       dueBucket(words[0],T,todayStart()));
    ok("A 一个都没被归零成新词",
       words.every(function(w){return w.lastResultAt;}), "有 lastResultAt 的="+words.filter(function(w){return w.lastResultAt;}).length);

    /* ============ B. 1 小时轮一个都没碰（20 个全 L1）→ 归零 ============ */
    var b=[];
    for(i=0;i<20;i++) b.push(mk({stage:0, learnedAt:BATCH, lastResultAt:T-8*H, nextReviewAt:overdue()}));
    words=b;
    reset(); rolloverL1Reset(todayStart());
    ok("B 一个都没碰 → 全部归零（learnedAt 改今天）",
       words.every(function(w){return w.learnedAt===todayStart();}), "learnedAt="+words[0].learnedAt);
    ok("B 归零后清空作答记录（变成真正的新词）",
       words.every(function(w){return !w.lastResultAt && !w.nextReviewAt;}), "lastResultAt="+words[0].lastResultAt);
    ok("B 归零后落 fresh（今日新词）",
       words.every(function(w){return dueBucket(w,T,todayStart())==="new";}),
       dueBucket(words[0],T,todayStart()));
    ok("B 全部记 l1Miss=1（归零过）",
       words.every(function(w){return (w.l1Miss|0)===1;}));

    /* ============ C. 5 小时轮做一半（10 做 + 10 没做）→ 整批退回 L2 ============ */
    var c1=[], c2=[];
    for(i=0;i<10;i++) c1.push(mk({stage:2, learnedAt:BATCH, lastResultAt:T-9*H, nextReviewAt:dueDayAt(T,2)})); /* 做过的升 L3 */
    for(i=0;i<10;i++) c2.push(mk({stage:1, learnedAt:BATCH, lastResultAt:T-30*H, nextReviewAt:overdue()}));
    words=c1.concat(c2);
    reset(); rolloverL1Reset(todayStart());
    ok("C 5小时轮做一半 → 20 个全退回 L2",
       words.every(function(w){return (w.stage|0)===1;}), "stage 集合="+words.map(function(w){return w.stage;}).join(","));
    ok("C 做过的也退回去了（不再是 L3）",
       c1.every(function(w){return (w.stage|0)===1;}), "stage="+c1[0].stage);
    ok("C 全部落 carry",
       words.every(function(w){return dueBucket(w,T,todayStart())==="carry";}),
       dueBucket(c1[0],T,todayStart()));
    ok("C 不归零（learnedAt 不变）",
       words.every(function(w){return w.learnedAt===BATCH;}));

    /* ============ D. 5 小时轮一个都没做（全 L1 停在 5 小时档）→ 一律进遗留 ============ */
    var d1=[];
    for(i=0;i<20;i++) d1.push(mk({stage:1, learnedAt:BATCH, lastResultAt:T-30*H, nextReviewAt:overdue()}));
    words=d1;
    reset(); rolloverL1Reset(todayStart());
    ok("D 5小时轮一个都没做 → 全落 carry（不是归零）",
       words.every(function(w){return dueBucket(w,T,todayStart())==="carry";}),
       dueBucket(words[0],T,todayStart()));
    ok("D 档位仍是 L2", words.every(function(w){return (w.stage|0)===1;}));
    ok("D 没被归零", words.every(function(w){return !!w.lastResultAt;}));

    /* ============ E. 只差一个没做完 → 也算整批 ============ */
    var e1=[], e2=[];
    for(i=0;i<19;i++) e1.push(mk({stage:1, learnedAt:BATCH, lastResultAt:T-6*H, nextReviewAt:T+5*H}));
    e2.push(mk({stage:0, learnedAt:BATCH, lastResultAt:T-8*H, nextReviewAt:overdue()}));
    words=e1.concat(e2);
    reset(); rolloverL1Reset(todayStart());
    ok("E 19 做 1 不做 → 整批 20 个都退回 L1",
       words.every(function(w){return (w.stage|0)===0;}), "退回数="+words.filter(function(w){return (w.stage|0)===0;}).length);

    /* ============ F. 已经进 L4+ 的词不受影响 ============ */
    var f1=mk({stage:3, learnedAt:BATCH, lastResultAt:T-20*D, nextReviewAt:overdue()});
    var f2=mk({stage:0, learnedAt:BATCH, lastResultAt:T-8*H, nextReviewAt:overdue()});
    words=[f1,f2];
    reset(); rolloverL1Reset(todayStart());
    ok("F L4 的词不被整批退回（stage 仍 3）", (f1.stage|0)===3, "stage="+f1.stage);
    ok("F 但 L1 那个照常归零（没碰过）", f2.learnedAt===todayStart(), f2.learnedAt);

    /* ============ G. 今天发的词不受影响 ============ */
    var g1=mk({stage:0, learnedAt:todayStart(), lastResultAt:T-2*H, nextReviewAt:T-1*H});
    words=[g1];
    reset(); rolloverL1Reset(todayStart());
    ok("G 今天发的词不动", g1.learnedAt===todayStart() && !!g1.lastResultAt);

    /* ============ H. 没跨 4 点 → 什么都不做 ============ */
    var h1=[];
    for(i=0;i<5;i++) h1.push(mk({stage:0, learnedAt:BATCH, lastResultAt:T-2*H, nextReviewAt:T+1*H}));
    words=h1;
    reset(); rolloverL1Reset(todayStart());
    ok("H 还没到点 → 不动档位", h1.every(function(w){return (w.stage|0)===0;}));
    ok("H 还没到点 → 不归零", h1.every(function(w){return !!w.lastResultAt && w.learnedAt===BATCH;}));
    ok("H 还没到点 → 不落 carry", h1.every(function(w){return dueBucket(w,T,todayStart())==="";}),
       dueBucket(h1[0],T,todayStart()));

    /* ============ I. 一天只判一次 ============ */
    var i1=[];
    for(i=0;i<20;i++) i1.push(mk({stage:0, learnedAt:BATCH, lastResultAt:T-8*H, nextReviewAt:overdue()}));
    words=i1;
    reset();
    var first=rolloverL1Reset(todayStart());
    var second=rolloverL1Reset(todayStart());
    ok("I 第一次处理 20 个", first===20, first);
    ok("I 第二次不再重复处理", second===0, second);

    /* ============ J. 检验词跨 4 点 → 回第 1 步、失败不增加 ============ */
    var j1=mk({stage:3, learnedAt:BATCH, lastResultAt:T-10*D, nextReviewAt:overdue(),
               inspBase:3, inspStep:2, inspFail:1});
    words=[j1];
    reset(); rolloverL1Reset(todayStart());
    ok("J 检验词跨 4 点 → 回到第 1 步", (j1.inspStep|0)===0, "inspStep="+j1.inspStep);
    ok("J 失败计数不增加", (j1.inspFail|0)===1, "inspFail="+j1.inspFail);
    ok("J 档位不变", (j1.stage|0)===3, "stage="+j1.stage);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
