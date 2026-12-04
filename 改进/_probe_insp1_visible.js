/* 2026-12-01 规则 v1.5 · P11 验收探针：第 1 场能看到检验第 1 步
   规则依据：
     4.1  开场装「遗留 + 新词 + 检验第 1 步 + 第一个有词的段」
     7.1  到期复习那一行 = 当前这一项，检验词算在里面
     9.5  每一场都看得到检验词
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_insp1_visible.png 1 - - _probe_insp1_visible.js 5000 */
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
    var w={id:"_pv_"+(_pvt=++seq), bookIds:["cet6"], word:"pv"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _pvt=0;

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.segDenom=null;
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    ensureDailyNew=function(){}; ensurePhDaily=function(){};
    planAllWords=function(){ return words; };

    /* A. 3 个检验第 1 步 + 10 个段一，首页应把检验词算进「到期复习」 */
    var insp=[], seg1=[], i;
    for(i=0;i<3;i++) insp.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-H, okAt:T-10*D, inspBase:3, inspStep:0, inspFail:0}));
    for(i=0;i<10;i++) seg1.push(mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D}));
    words=insp.concat(seg1);

    var g=sessionGroups(T, todayStart()).g;
    ok("A 3 个检验词落进 insp1", g.insp1.length===3, "insp1="+g.insp1.length);
    ok("A 不进段一/段二/段三", g.seg2.length===0 && g.seg3.length===0);

    /* B. currentSegment 优先返回 insp1 */
    ok("B 当前段 = insp1（排在段一前面）", currentSegment(g)==="insp1", currentSegment(g));

    /* C. 首页数字：P15 起到期复习按「这一场」加总 —— 检验第 1 步 + 段一 = 3 + 10 */
    var hn=homeNumbers(g, todayStart());
    ok("C 到期复习分子 = 13（检验 3 + 段一 10，按场合计）", hn.dueCur===13, "dueCur="+hn.dueCur);
    ok("C 当前场 = s1", hn.seg==="s1", hn.seg);

    /* D. buildSession 开场就带检验词，且排在新词之后、段一之前 */
    var fresh=[];
    for(i=0;i<2;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    words=fresh.concat(insp, seg1);
    var q=buildSession();
    ok("D 开场队列装了检验词", q.filter(function(w){return (w.inspBase|0)>0;}).length===3,
       "队列里检验词 " + q.filter(function(w){return (w.inspBase|0)>0;}).length);
    var idNew=q.findIndex(function(w){return (w.stage|0)===0 && !w.lastResultAt;});
    var idInsp=q.findIndex(function(w){return (w.inspBase|0)>0;});
    ok("D 检验词排在新词之后", idInsp>idNew, "new@"+idNew+" insp@"+idInsp);
    ok("D 段一没提前进队（新词没答完，门没开）",
       q.filter(function(w){return (w.stage|0)===2;}).length===0,
       "段一 " + q.filter(function(w){return (w.stage|0)===2;}).length);

    /* E. 只有检验词、没有新词：第 1 场也能看到它 */
    words=insp.slice();
    var q2=buildSession();
    ok("E 只有检验词时队列不为空", q2.length===3, "长度="+q2.length);

    /* F. 检验词跨 4 点 → 进遗留，不退归零 */
    var cross=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
      inspBase:3, inspStep:0, inspFail:0});
    cross.nextReviewAt=dayCutAt(todayStart())-H;
    words=[cross];
    ok("F 检验词跨 4 点 → 落 carry", dueBucket(cross, T, todayStart())==="carry",
       dueBucket(cross, T, todayStart()));
    ok("F 跨 4 点不归零（档位仍 L4）", (cross.stage|0)===3, "stage="+cross.stage);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
