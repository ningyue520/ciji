/* 2026-11-29 规则 v1.0 · P4 验收探针：1 小时档中断就是归零，没有「连续第二次」例外
   期望值来自 唯一规则/规则_现行版.md 6.2 / 10.1：
     「1 小时档整日没做 → 归零成第二天的新词、占名额、排最前。不做『连续第二次』例外。」
     「判定只做一次：逻辑日切换（04:00 之后）第一次进 App 时判一次，一天只判一次。」
     「0:00~3:59 回来做，不算中断，还算前一天。」
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 360 740 _r_probe_rollover_b.png 1 - - _probe_rollover_b.js 4500 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var T=0, seq=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_pr_"+(_prt=++seq), bookIds:["cet6"], word:"pr"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _prt=0;

  try{
    var baseToday=dayStartOf(realNow());
    var D1=baseToday, D2=baseToday+D, D3=baseToday+2*D;

    /* ============ A. 第 1 天断掉 → 第 2 天归零 ============ */
    T=D2+5*H;                                   /* 第 2 天 05:00 */
    Date.now=function(){ return T; };
    settings.resetDay="";
    var w=mk({learnedAt:D1+9*H, nextReviewAt:D1+10*H, lastResultAt:D1+9*H, okAt:D1+9*H, stage:0, l1Miss:0});
    words=[w];
    var t0=dayStartOf(T);
    var n=rolloverL1Reset(t0);
    ok("A 断掉的词归零 1 个", n===1, "n="+n);
    ok("A learnedAt 改成判定日", w.learnedAt===t0, w.learnedAt);
    ok("A nextReviewAt 清空", w.nextReviewAt===null);
    ok("A lastResultAt 清空", w.lastResultAt===null);
    ok("A okAt 清空", w.okAt===null);
    ok("A 归零后算今日新词", dueBucket(w,T,t0)==="new", dueBucket(w,T,t0));

    /* ============ B. 同一天再进 App：只判一次 ============ */
    var n2=rolloverL1Reset(t0);
    ok("B 同一天只判一次", n2===0, "n="+n2);

    /* ============ C. 第 3 天再进：它已经是新词，不需要也不能再归零 ============ */
    T=D3+5*H;
    var t0c=dayStartOf(T);
    var n3=rolloverL1Reset(t0c);
    ok("C 已是新词的词不再归零", n3===0, "n="+n3);
    ok("C 仍算第 3 天的今日新词", dueBucket(w,T,t0c)==="new", dueBucket(w,T,t0c));
    ok("C learnedAt 没被改成第 3 天", w.learnedAt===D2, w.learnedAt);
    ok("C l1Miss 没被改成 2", (w.l1Miss||0)===1, w.l1Miss);

    /* ============ D. 老存档 l1Miss=2 的词：也归零（例外已删） ============ */
    var w2=mk({learnedAt:D1+9*H, nextReviewAt:D1+10*H, lastResultAt:D1+9*H, okAt:D1+9*H, stage:0, l1Miss:2});
    words=[w2]; settings.resetDay="";
    var n4=rolloverL1Reset(t0c);
    ok("D 老 l1Miss=2 的词也归零", n4===1, "n="+n4);
    ok("D 归零后 nextReviewAt 清空", w2.nextReviewAt===null);

    /* ============ E. 已升到 L2 的词不动 ============ */
    var w3=mk({stage:2, learnedAt:D1, lastResultAt:D1+9*H, nextReviewAt:D1+10*H, okAt:D1+9*H});
    words=[w3]; settings.resetDay="";
    var n5=rolloverL1Reset(t0c);
    ok("E 已升 L2 的词不动", n5===0 && w3.nextReviewAt===D1+10*H, "n="+n5);

    /* ============ F. 今天发的新词不动 ============ */
    var w4=mk({stage:0, learnedAt:D3, lastResultAt:null, nextReviewAt:null});
    words=[w4]; settings.resetDay="";
    var n6=rolloverL1Reset(t0c);
    ok("F 今天新发的不动", n6===0 && w4.learnedAt===D3, "n="+n6);

    /* ============ G. 到期点还没到（没断）不动 ============ */
    var w5=mk({stage:0, learnedAt:D1+9*H, lastResultAt:D1+9*H, nextReviewAt:D3+6*H, okAt:D1+9*H});
    words=[w5]; settings.resetDay="";
    var n7=rolloverL1Reset(t0c);
    ok("G 还没到点的 1 小时档不动", n7===0 && w5.nextReviewAt===D3+6*H, "n="+n7);

    /* ============ H. 0:00~3:59 回来补做，算前一天，不算中断 ============ */
    var w6=mk({stage:0, learnedAt:D1+9*H, lastResultAt:D1+9*H, nextReviewAt:D2+3*H, okAt:D1+9*H});
    words=[w6]; settings.resetDay="";
    T=D2+2*H;                                   /* 第 2 天 02:00，逻辑日还是第 1 天 */
    var n8=rolloverL1Reset(dayStartOf(T));
    ok("H 0~4 点回来做：不算中断", n8===0, "n="+n8);
    T=D2+5*H;                                   /* 过了 4 点还没做 → 才算断 */
    var n9=rolloverL1Reset(dayStartOf(T));
    ok("H 过 4 点还没做：算中断", n9===1, "n="+n9);

    /* ============ I. 同一批里既有没做 1 小时轮的、又有已进 5 小时轮的 ============
       规则 v1.5 5.4 + 5.6：1 小时轮没做完（stage0 的词还在）且碰过（stage1 在）
       → 整批退回 L1 进遗留。已进 5 小时轮的那一个也退回去，进度作废。
       已是新词（没答过）的不动。 */
    var a=mk({stage:0, learnedAt:D1+9*H, lastResultAt:D1+9*H, nextReviewAt:D1+10*H});
    var b=mk({stage:1, learnedAt:D1+9*H, lastResultAt:D1+9*H, nextReviewAt:D1+10*H});
    var c=mk({stage:0, learnedAt:D1+9*H, lastResultAt:null, nextReviewAt:null});
    words=[a,b,c]; settings.resetDay="";
    T=D3+5*H;
    var n10=rolloverL1Reset(dayStartOf(T));
    ok("I 整批处理 2 个（1 个 L1 + 1 个已进 5 小时轮）", n10===2, "n="+n10);
    ok("I 碰过 → 两个都退回 L1", (a.stage|0)===0 && (b.stage|0)===0, a.stage+"/"+b.stage);
    ok("I 到期压到判定日 04:00 之前（落遗留）",
       a.nextReviewAt<dayCutAt(dayStartOf(T)) && b.nextReviewAt<dayCutAt(dayStartOf(T)),
       a.nextReviewAt+" / "+b.nextReviewAt);
    ok("I 已是新词的不动", c.lastResultAt===null && c.learnedAt===D1+9*H);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs;
    return out;
  }
})();
