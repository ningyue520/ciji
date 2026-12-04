/* 2026-11-29 规则 v1.0 · P1 验收探针：今日新词不分来源，统一一个 1 小时起点
   期望值来自 唯一规则/规则_现行版.md 5.5：
     「不管是今天新发的、昨天剩下没答完的，还是因 1 小时档中断而归零退回今天的新词，
       都算作同一批，只有一个 1 小时起点。」
   跑法：cd 改进 && node _shot_eval.js "../下方中文释义版/源码/词记主程序.html" 360 740 _r_probe_batch_v3.png 1 - - _probe_batch_v3.js 4500
   只改内存里的合成词；Date.now / words / settings 最后还原。 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var T=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderStartPanel=function(){}; renderAllViews=function(){}; updateMobileHeader=function(){};
    syncUndoBtns=function(){}; bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  var made=[], seq=0;
  function mk(o){
    var w={id:"_pv3_"+(++seq), bookIds:["cet6"], word:"pv3"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:T, learnedAt:null, lastResultAt:null};
    for(var k in o) w[k]=o[k];
    made.push(w); return w;
  }
  function spread(arr){
    var v=arr.map(function(w){return w.nextReviewAt;});
    return Math.max.apply(null,v)-Math.min.apply(null,v);
  }
  /* 模拟会话里逐张作答：每张之间隔 3 分钟 */
  function runBatch(arr, acts){
    mSessionActive=true;
    mQueue=arr.slice();
    mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
    arr.forEach(function(w,i){
      T+=3*60*1000;
      if(acts && acts[i]) forgetWord(w.id); else knowWord(w.id);
      var j=mQueue.findIndex(function(x){return String(x.id)===String(w.id);});
      if(j>=0) mQueue.splice(j,1);
      settleBatch(w.id);
    });
    mSessionActive=false;
    return T;
  }

  try{
    var baseToday=dayStartOf(realNow());
    T=baseToday+9*H;                       /* 当天 09:00，整场模拟不跨凌晨 4 点 */
    Date.now=function(){ return T; };

    /* ================= A. 三种来源混批：8 归零 + 5 昨天剩 + 7 今天新发 ================= */
    var arr=[];
    var i;
    for(i=0;i<8;i++) arr.push(mk({learnedAt:T, nextReviewAt:null, lastResultAt:null, l1Miss:1}));
    for(i=0;i<5;i++) arr.push(mk({learnedAt:T-D, nextReviewAt:T-D+9*H, lastResultAt:null}));
    for(i=0;i<7;i++) arr.push(mk({learnedAt:T, nextReviewAt:T, lastResultAt:null}));
    /* 故意打乱：先答今天新发 → 再答昨天剩 → 最后答归零词 */
    var order=[];
    for(i=19;i>=13;i--) order.push(arr[i]);
    for(i=8;i<13;i++) order.push(arr[i]);
    for(i=7;i>=0;i--) order.push(arr[i]);
    words=arr.slice();

    var lastT=runBatch(order);
    ok("混批：20 个词到期时刻完全一致", spread(arr)===0, "散差 "+spread(arr)+"ms");
    ok("混批：每个词都等于最后一张 +1 小时",
       arr.every(function(w){return Math.abs(w.nextReviewAt-lastT-H)<1000;}),
       arr.map(function(w){return ((w.nextReviewAt-lastT)/H).toFixed(2);}).join(","));
    ok("混批：每个词都拿到了到期时刻",
       arr.every(function(w){return !!w.nextReviewAt;}),
       arr.filter(function(w){return !w.nextReviewAt;}).length+" 个没写");
    ok("混批：账本结算后清空", mKeyOf.size===0, "残留 "+mKeyOf.size);
    ok("混批：首轮答对不升档", arr.every(function(w){return (w.stage|0)===0;}),
       arr.map(function(w){return w.stage|0;}).join(","));

    /* ================= B. 只答一部分：不能提前结算 ================= */
    var arr2=[];
    for(i=0;i<6;i++) arr2.push(mk({learnedAt:T, nextReviewAt:null, lastResultAt:null, l1Miss:1}));
    for(i=0;i<6;i++) arr2.push(mk({learnedAt:T-D, nextReviewAt:T-D+9*H, lastResultAt:null}));
    for(i=0;i<8;i++) arr2.push(mk({learnedAt:T, nextReviewAt:T, lastResultAt:null}));
    words=arr2.slice();
    mSessionActive=true; mQueue=arr2.slice(); mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
    /* 只答第一个（归零词），然后检查它没有按「自己 +1h」被单独结算 */
    T+=3*60*1000;
    var first=arr2[0];
    knowWord(first.id);
    var j0=mQueue.findIndex(function(x){return String(x.id)===String(first.id);});
    if(j0>=0) mQueue.splice(j0,1);
    settleBatch(first.id);
    ok("只答第一个：账本仍留着这一批", mKeyOf.size===1, "size="+mKeyOf.size);
    ok("只答第一个：批号是当日统一批",
       (mKeyOf.get(String(first.id))||"").indexOf("F|")===0,
       mKeyOf.get(String(first.id)));
    mSessionActive=false;

    /* ================= C. 顺延到明天的词不算今天新词 ================= */
    var tom=mk({learnedAt:T+D, nextReviewAt:T+D, lastResultAt:null});
    ok("顺延明天的词不认今天批", String(batchKeyOf(tom, todayStart())).indexOf("F|")!==0,
       batchKeyOf(tom, todayStart()));

    /* ================= D. 答完之后，批号回到正常档位账本 ================= */
    var w1=arr[0];
    var bkAfter=batchKeyOf(w1, todayStart());
    ok("答过的词不再认「今天新词批」", String(bkAfter).indexOf("F|")!==0, bkAfter);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e));
    out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs;
    return out;
  }
})();
