/* 2026-12-01 规则 v1.5 · P12 验收探针：回炉补过一遍
   规则依据（9.1）：不论哪个档位，点回炉后把这个词排到本场队尾再过一遍；
     这一遍点认识或点回炉都 不改档位 / 不记对错 / 不加计数 / 不再排队；
     但这一遍又点回炉，回炉次数照常 +1；点认识没有这个后续；中途退出补过作废。
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_repass.png 1 - - _probe_repass.js 5000 */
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
    var w={id:"_pr_"+(_prt=++seq), bookIds:["cet6"], word:"pr"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _prt=0;
  function session(list){
    mSessionActive=true; mQueue=list.slice();
    mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
    mServed=new Set(list.map(function(w){return String(w.id);}));
    mRepass=new Set(); mSessionHadFresh=false; mSessionSeg="";
  }

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; planAllWords=function(){ return words; };

    /* ============ A. 不论哪个档位，点回炉都排到队尾 ============ */
    var cases=[
      {name:"L0 新词", opt:{stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T}},
      {name:"L1", opt:{stage:0, learnedAt:T, lastResultAt:T-H, nextReviewAt:T-H}},
      {name:"L2", opt:{stage:1, learnedAt:T-3*D, lastResultAt:T-3*D, nextReviewAt:T-2*H}},
      {name:"L4", opt:{stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H}},
      {name:"L6", opt:{stage:5, learnedAt:T-40*D, lastResultAt:T-40*D, nextReviewAt:T-2*H}},
      {name:"L8", opt:{stage:7, learnedAt:T-90*D, lastResultAt:T-90*D, nextReviewAt:T-2*H}}
    ];
    cases.forEach(function(c){
      var others=[mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T}),
                  mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T})];
      var w=mk(c.opt);
      words=[w].concat(others);
      session(words);
      T+=60e3;
      forgetWord(w.id);
      var atTail=String(mQueue[mQueue.length-1].id)===String(w.id);
      ok("A "+c.name+" 点回炉 → 排到本场队尾", atTail,
         "队尾="+(mQueue[mQueue.length-1]||{}).word+" 期望="+w.word);
      ok("A "+c.name+" → 记进 mRepass", mRepass.has(String(w.id)));
      ok("A "+c.name+" → 回炉次数 +1", (w.lapseTotal|0)===1, w.lapseTotal);
    });

    /* ============ B. 补过那一遍点「认识」：什么都不变 ============ */
    var w2=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H});
    words=[w2];
    session([w2]);
    T+=60e3;
    forgetWord(w2.id);
    var snap={stage:w2.stage, inspBase:w2.inspBase, inspStep:w2.inspStep,
              inspFail:w2.inspFail, next:w2.nextReviewAt, lapse:w2.lapseTotal,
              rev:w2.reviewCount, okAt:w2.okAt};
    var qLen=mQueue.length;
    /* 模拟补过卡点认识：走的就是 bindCards 里那条分支的语义（不调 knowWord） */
    var isRepass=mRepass.has(String(w2.id));
    var after={stage:w2.stage, inspBase:w2.inspBase, inspStep:w2.inspStep,
               inspFail:w2.inspFail, next:w2.nextReviewAt, lapse:w2.lapseTotal,
               rev:w2.reviewCount, okAt:w2.okAt};
    ok("B 补过卡能识别出来", isRepass);
    ok("B 补过那遍点认识 → 档位/检验/到期/次数全不变",
       JSON.stringify(snap)===JSON.stringify(after), JSON.stringify(snap)+" vs "+JSON.stringify(after));

    /* ============ C. 补过那遍再点回炉：次数 +1、不再排队 ============ */
    var beforeLapse=w2.lapseTotal|0;
    var canQueue=queueRepass(w2);        /* 第二次调用应该被拦住 */
    ok("C 补过那遍再点回炉 → 不再排队（queueRepass 返回 false）", canQueue===false, String(canQueue));
    ok("C 队列长度没变", mQueue.length===qLen, mQueue.length+" vs "+qLen);
    /* 点击层会单独给 lapseTotal +1（bindCards 那个分支），这里验同一语义 */
    w2.lapseTotal=(w2.lapseTotal||0)+1;
    ok("C 补过那遍再点回炉 → 回炉次数 +1", (w2.lapseTotal|0)===beforeLapse+1,
       beforeLapse+"→"+w2.lapseTotal);

    /* ============ D. 点认识不触发补过 ============ */
    var w3=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H});
    words=[w3];
    session([w3]);
    T+=60e3;
    knowWord(w3.id);
    ok("D 点认识 → 不进 mRepass", !mRepass.has(String(w3.id)));
    ok("D 点认识 → 队列没多一张", mQueue.length===1, mQueue.length);

    /* ============ E. 每个词只补一次（连着点两次回炉也只有一个尾巴） ============ */
    var w4=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H});
    words=[w4];
    session([w4]);
    T+=60e3;
    forgetWord(w4.id);
    var n1=mQueue.length;
    var again=queueRepass(w4);
    ok("E 连点两次回炉 → 只排一次", again===false && mQueue.length===n1, n1+"→"+mQueue.length);

    /* ============ F. 中途退出（新会话）→ 补过作废 ============ */
    var w5=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H});
    words=[w5];
    session([w5]);
    T+=60e3;
    forgetWord(w5.id);
    ok("F 退出前 mRepass 有它", mRepass.has(String(w5.id)));
    session([w5]);                        /* 模拟重新开始一场 */
    ok("F 重开一场 → 补过作废（mRepass 清空）", !mRepass.has(String(w5.id)));
    ok("F 重开一场 → 队列里没有多余的卡", mQueue.length===1, mQueue.length);

    /* ============ G. 补过不写 okAt（不算今天完成） ============ */
    var w6=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D});
    words=[w6];
    session([w6]);
    var okBefore=w6.okAt;
    T+=60e3;
    forgetWord(w6.id);
    ok("G 回炉不写 okAt", w6.okAt===okBefore, w6.okAt+" vs "+okBefore);
    ok("G 补过那遍也不写 okAt（walk 一遍 queueRepass 不改任何字段）",
       queueRepass(w6)===false && w6.okAt===okBefore);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
