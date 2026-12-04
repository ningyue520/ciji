/* 2026-12-01 规则 v1.5 · P15 验收探针：首页「到期复习」按场加总一笔（A 口径）
   规则依据（7.3）：
     · 这一场 = 检验步 + 那一轮的词 + 那一段的词，全部加总
     · 分母在这一场第一次进首页时定下，之后只增不减
     · 门刚开的段加进来时，分子分母同步加
     · 换场重新起一笔账
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_home_fraction_v2.png 1 - - _probe_home_fraction_v2.js 5000 */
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
    var w={id:"_hf_"+(_hft=++seq), bookIds:["cet6"], word:"hf"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _hft=0;
  function frac(g){ var hn=homeNumbers(g, todayStart()); return hn.dueCur+"/"+hn.dueDenom; }

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.stage2OpenAt=0; settings.segDenom=null;
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; planAllWords=function(){ return words; };

    /* ============ A. 3 个检验词 + 10 个段一：刚进第 1 场只算检验词 ============ */
    var insp=[], seg1=[], fresh=[], i;
    for(i=0;i<3;i++) insp.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:0, inspFail:0}));
    for(i=0;i<10;i++) seg1.push(mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D}));
    for(i=0;i<5;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    words=fresh.concat(insp, seg1);

    var g1=sessionGroups(T,todayStart()).g;
    ok("A 新词没答完 → 段一门没开", g1.seg1.length===0, "seg1="+g1.seg1.length);
    ok("A 到期复习 = 3/3（只有检验词）", frac(g1)==="3/3", frac(g1));

    /* ============ B. 新词答完、段一开门 → 13/13（分子分母同步加） ============ */
    fresh.forEach(function(w){ w.lastResultAt=T-H; w.stage=0; w.nextReviewAt=T+H; });
    var g2=sessionGroups(T,todayStart()).g;
    ok("B 段一开门 10 个", g2.seg1.length===10, "seg1="+g2.seg1.length);
    ok("B 到期复习 = 13/13", frac(g2)==="13/13", frac(g2));

    /* ============ C. 做完 3 个检验词 → 10/13（分母不动） ============ */
    insp.forEach(function(w){ w.inspBase=0; w.inspStep=0; w.stage=4; w.nextReviewAt=dueDayAt(T,6); });
    var g3=sessionGroups(T,todayStart()).g;
    ok("C 到期复习 = 10/13", frac(g3)==="10/13", frac(g3));

    /* ============ D. 再做掉 4 个段一 → 6/13（分母仍不动） ============ */
    seg1.slice(0,4).forEach(function(w){ w.stage=3; w.nextReviewAt=dueDayAt(T,2); });
    var g4=sessionGroups(T,todayStart()).g;
    ok("D 还剩 6 个 → 6/13", frac(g4)==="6/13", frac(g4));

    /* ============ E. 全做完 → 0/13，这一行消失 ============ */
    seg1.slice(4).forEach(function(w){ w.stage=3; w.nextReviewAt=dueDayAt(T,2); });
    var g5=sessionGroups(T,todayStart()).g;
    var hn5=homeNumbers(g5, todayStart());
    ok("E 这一场清空 → 分子 0", hn5.dueCur===0, hn5.dueCur);
    ok("E 大字只剩余留+新词", hn5.total===0, hn5.total);

    /* ============ F. 换到第 2 场 → 重新起一笔账 ============ */
    var r1=[];
    for(i=0;i<20;i++) r1.push(mk({stage:0, learnedAt:T, lastResultAt:T-H, nextReviewAt:T-2*H, okAt:T-H}));
    words=r1;
    var g6=sessionGroups(T,todayStart()).g;
    ok("F 第 2 场 20 个 → 20/20（新起账）", frac(g6)==="20/20", frac(g6));

    /* ============ G. 第 2 场做掉 5 个 → 15/20 ============ */
    r1.slice(0,5).forEach(function(w){ w.stage=1; w.nextReviewAt=T+5*H; });
    var g7=sessionGroups(T,todayStart()).g;
    ok("G 第 2 场做掉 5 个 → 15/20", frac(g7)==="15/20", frac(g7));

    /* ============ H. 大字 = 遗留 + 新词 + 这一场 ============ */
    var hcarry=[mk({stage:3, learnedAt:T-20*D, lastResultAt:T-5*D, nextReviewAt:T-2*D, okAt:T-5*D})];
    var hfresh=[];
    for(i=0;i<4;i++) hfresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    var hseg=[];
    for(i=0;i<6;i++) hseg.push(mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D}));
    words=hcarry.concat(hfresh, hseg);
    var g8=sessionGroups(T,todayStart()).g;
    var hn8=homeNumbers(g8, todayStart());
    ok("H 大字 = 1 遗留 + 4 新词 + 0 到期（段一门没开）= 5", hn8.total===5, "total="+hn8.total);
    ok("H 到期复习这一行为空", hn8.dueCur===0, hn8.dueCur);

    /* ============ I. 「剩余」名单跟首页数字逐条一致 ============ */
    words=r1;
    var g9=sessionGroups(T,todayStart()).g;
    var hn9=homeNumbers(g9, todayStart());
    var list9=poolByKind("review", T, todayStart());
    ok("I 名单条数 = 首页分子", list9.length===hn9.dueCur, list9.length+" vs "+hn9.dueCur);

    /* ============ J. 跨天分母重置 ============ */
    settings.segDenom={d:"1999-01-01", s1:99, s2:99, s3:99};
    var g10=sessionGroups(T,todayStart()).g;
    var hn10=homeNumbers(g10, todayStart());
    ok("J 跨天 → 分母不沿用 99", hn10.dueDenom!==99, "dueDenom="+hn10.dueDenom);
    ok("J 跨天 → 分母 = 今天的实际数", hn10.dueDenom===hn10.dueCur, hn10.dueDenom+" vs "+hn10.dueCur);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
