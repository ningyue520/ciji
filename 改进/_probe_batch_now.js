/* 诊断探针（只读，不改源码）：当前 v9.3 的「整批结算」到底有没有生效？
   模拟 3 个今日新词在同一会话里依次答完，看三者 nextReviewAt 是不是同一个时刻。
   跑法：node _shot_eval.js "<主程序.html>" 360 740 x.png 1 - - _probe_batch_now.js 4500 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3;
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderStartPanel=function(){}; renderAllViews=function(){}; updateMobileHeader=function(){};
    syncUndoBtns=function(){}; bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  var made=[];
  function mk(){
    var w={id:"_pb_"+(made.length+1), bookIds:["cet6"], word:"pb"+made.length, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:1, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:Date.now(), learnedAt:null, lastResultAt:null};
    words.push(w); made.push(w); return w;
  }
  function cleanup(){ words=words.filter(function(w){ return String(w.id).indexOf("_pb_")!==0; }); }

  try{
    var now=Date.now(), t0=todayStart();
    var a=mk(), b=mk(), c=mk();
    [a,b,c].forEach(function(w){ w.learnedAt=now; w.nextReviewAt=now; });

    mSessionActive=true;
    mQueue=[a,b,c];
    mKeyOf=new Map();
    mNoSettle=new Set();

    function answer(w){
      knowWord(w.id);                                     /* 点击「认识」 */
      var i=mQueue.findIndex(function(x){return String(x.id)===String(w.id);});
      if(i>=0) mQueue.splice(i,1);                        /* removeCard 先 splice */
      settleBatch(w.id);                                  /* 再结算 */
    }
    answer(a); var t1=Date.now();
    answer(b); var t2=Date.now();
    answer(c); var t3=Date.now();

    out["_t1_t2_t3"]=[t1,t2,t3].join(",");
    out["_nr"]=[a.nextReviewAt,b.nextReviewAt,c.nextReviewAt].join(",");
    var maxGap=Math.max(a.nextReviewAt,b.nextReviewAt,c.nextReviewAt)
              -Math.min(a.nextReviewAt,b.nextReviewAt,c.nextReviewAt);
    out["_最大散差ms"]=maxGap;
    ok("三词到期时刻完全一致（整批生效）", maxGap<=1000, "散差 "+maxGap+"ms");
    ok("到期 = 最后一个答完 +1 小时", Math.abs(a.nextReviewAt-t3-H)<3000,
       "差 "+((a.nextReviewAt-t3-H)/1000).toFixed(1)+"s");
    ok("结算后 mKeyOf 已清空", mKeyOf.size===0, "残留 "+mKeyOf.size);

    /* 再验：回炉词现在会不会被单独排 1 小时 */
    var d=mk(); d.learnedAt=now-D_PLACEHOLDER(); d.lastResultAt=now-10*H; d.stage=3; d.nextReviewAt=now;
    mSessionActive=false;                                 /* 关掉会话，看 forgetWord 自己写什么 */
    forgetWord(d.id);
    out["_回炉词档位变化"]="stage="+d.stage+" inspBase="+d.inspBase;
    out["_回炉词到期差小时"]=((d.nextReviewAt-Date.now())/H).toFixed(2);
    ok("回炉不进检验", !d.inspBase, "inspBase="+d.inspBase);
  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }

  function D_PLACEHOLDER(){ return 10*24*3600e3; }
  cleanup();
  mSessionActive=false; mQueue=[]; mKeyOf=new Map(); mNoSettle=new Set();
  out.ALL_PASS=errs.length===0;
  out.bad=errs;
  return out;
})();
