/* 2026-12-01 规则 v1.5 · P16 验收探针：「全部」页 8 组
   规则依据（7.4）：检验第 1/2/3 步 → 1 小时轮 → 5 小时轮 → 段一 → 段二 → 段三，
   检验词单独列、排最前；检验词不受门控，不标「等待中」。
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_all_segments_v2.png 1 - - _probe_all_segments_v2.js 5000 */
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
    var w={id:"_as_"+(_ast=++seq), bookIds:["cet6"], word:"as"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _ast=0;

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.stage2OpenAt=0; settings.segDenom=null;
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; planAllWords=function(){ return words; };

    var arr=[], i;
    /* 检验第 1 步 2 个 */
    for(i=0;i<2;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:0, inspFail:0}));
    /* 检验第 2 步 3 个（混在 r1） */
    for(i=0;i<3;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:1, inspFail:0}));
    /* 普通 r1 5 个 */
    for(i=0;i<5;i++) arr.push(mk({stage:0, learnedAt:T-5*D, lastResultAt:T-3*H, nextReviewAt:T-2*H, okAt:T-3*H}));
    /* 检验第 3 步 2 个（混在 r5） */
    for(i=0;i<2;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-30*H,
      nextReviewAt:T-2*H, okAt:T-30*H, inspBase:3, inspStep:2, inspFail:0}));
    /* 普通 r5 4 个 */
    for(i=0;i<4;i++) arr.push(mk({stage:1, learnedAt:T-5*D, lastResultAt:T-30*H, nextReviewAt:T-2*H, okAt:T-30*H}));
    /* 段一 3 / 段二 2 / 段三 1 */
    for(i=0;i<3;i++) arr.push(mk({stage:2, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    for(i=0;i<2;i++) arr.push(mk({stage:4, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    for(i=0;i<1;i++) arr.push(mk({stage:6, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    words=arr;

    var segs=reviewSegments(T, todayStart());
    var keys=segs.map(function(s){ return s.key; }).join(",");
    ok("A 8 组、顺序是 检验1/2/3 → 1小时轮 → 5小时轮 → 段一二三",
       keys==="insp1,insp2,insp3,r1,r5,seg1,seg2,seg3", keys);
    ok("A 组数 = 8", segs.length===8, segs.length);

    var by={}; segs.forEach(function(s){ by[s.key]=s; });
    ok("B 检验第 1 步 2 个", by.insp1.n===2, by.insp1.n);
    ok("C 检验第 2 步 3 个（从 r1 拆出来）", by.insp2.n===3, by.insp2.n);
    ok("D 检验第 3 步 2 个（从 r5 拆出来）", by.insp3.n===2, by.insp3.n);
    ok("E 1 小时轮只剩 5 个普通词（不含检验词）", by.r1.n===5, by.r1.n);
    ok("F 5 小时轮只剩 4 个普通词（不含检验词）", by.r5.n===4, by.r5.n);
    ok("G 段一 3 / 段二 2 / 段三 1",
       by.seg1.n===3 && by.seg2.n===2 && by.seg3.n===1,
       by.seg1.n+"/"+by.seg2.n+"/"+by.seg3.n);

    /* H. 不丢不重：8 组总数 = 全部词的到点数 */
    var total=segs.reduce(function(a,s){ return a+s.n; },0);
    var uniq={};
    segs.forEach(function(s){ s.list.forEach(function(w){ uniq[String(w.id)]=1; }); });
    ok("H 8 组加起来 = 13+", total===22, "total="+total);
    ok("H 没有重复词", Object.keys(uniq).length===total, Object.keys(uniq).length+" vs "+total);

    /* I. 检验组不标等待中（就算三道门全关） */
    /* 造一个段一还没开门的场景：今天有没答完的新词 */
    var fresh=[mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null})];
    words=fresh.concat(arr);
    var segs2=reviewSegments(T, todayStart());
    var by2={}; segs2.forEach(function(s){ by2[s.key]=s; });
    ok("I 段一门没开 → 段一标等待中", by2.seg1.wait===true, String(by2.seg1.wait));
    ok("I 检验第 1 步不标等待中（检验词不受门控）", by2.insp1.wait===false, String(by2.insp1.wait));

    /* J. 「全部」名单条数 = 各组之和（不丢词）。
       注意 poolByKind 默认是「剩余」= 当前这一场，要切到 all 才是 8 组合并的名单。 */
    var oldMode=todayListMode;
    todayListMode="all";
    var all=poolByKind("review", T, todayStart(), words);
    todayListMode=oldMode;
    var sum=segs2.reduce(function(a,s){ return a+s.n; },0);
    ok("J 全部页名单条数 = 8 组之和", all.length===sum, all.length+" vs "+sum);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
