/* 2026-11-29 规则 v1.0 · P3 验收探针：段二/段三的门 = 那一轮真正过完
   期望值来自 唯一规则/规则_现行版.md 5.2：
     「1 小时那轮真正过完 → 段二；5 小时那轮真正过完 → 段三。」
   「过完」= 今天这批新词里每一个都过了这一档，不是「有一个过了」。
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 360 740 _r_probe_gate_round.png 1 - - _probe_gate_round.js 4500 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var T=0, seq=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_pg_"+(_pgt=++seq), bookIds:["cet6"], word:"pg"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:T, learnedAt:T, lastResultAt:null};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _pgt=0;

  try{
    var t0=dayStartOf(realNow());
    T=t0+9*H;
    Date.now=function(){ return T; };

    /* A. 20 个新词，一个都没答 */
    var a=[]; for(var i=0;i<20;i++) a.push(mk({}));
    var s=newBatchState(T,t0,a);
    ok("A 全部未答：段一关", s.s1===false, "s1="+s.s1);
    ok("A 全部未答：段二关", s.s2===false);
    ok("A 全部未答：段三关", s.s3===false);

    /* B. 答了 19 个，还剩 1 个没答 */
    a.forEach(function(w,i){ if(i<19){ w.lastResultAt=T; } });
    s=newBatchState(T,t0,a);
    ok("B 剩 1 个未答：段一关", s.s1===false, "unans="+s.unans);
    ok("B 剩 1 个未答：段二关", s.s2===false);

    /* C. 20 个都答完，都还在 stage0（等 1 小时） */
    a.forEach(function(w){ w.lastResultAt=T; });
    s=newBatchState(T,t0,a);
    ok("C 新词全答完：段一开", s.s1===true);
    ok("C 新词全答完：段二仍关（1 小时档没做）", s.s2===false);

    /* D. 只有 1 个过了 1 小时档 */
    a[0].stage=1; a[0].lastResultAt=T+60e3;
    s=newBatchState(T,t0,a);
    ok("D 1 小时只做 1 个：段二仍关", s.s2===false, "s2="+s.s2);

    /* E. 19 个过了、还差 1 个 */
    for(i=0;i<19;i++){ a[i].stage=1; a[i].lastResultAt=T+60e3; }
    s=newBatchState(T,t0,a);
    ok("E 1 小时差 1 个：段二仍关", s.s2===false);

    /* F. 20 个全过 1 小时档 */
    a[19].stage=1; a[19].lastResultAt=T+60e3;
    s=newBatchState(T,t0,a);
    ok("F 1 小时整轮过完：段二开", s.s2===true);
    ok("F 1 小时整轮过完：段三仍关（5 小时档没做）", s.s3===false);

    /* G. 5 小时档只做 1 个 */
    a[0].stage=2; a[0].lastResultAt=T+120e3;
    s=newBatchState(T,t0,a);
    ok("G 5 小时只做 1 个：段三仍关", s.s3===false, "s3="+s.s3);

    /* H. 20 个全过 5 小时档 */
    a.forEach(function(w){ w.stage=2; w.lastResultAt=T+120e3; });
    s=newBatchState(T,t0,a);
    ok("H 5 小时整轮过完：段三开", s.s3===true);

    /* I. 今天没有新词 → 三段全开 */
    s=newBatchState(T,t0,[]);
    ok("I 没有新词：段一开", s.s1===true && s.none===true);
    ok("I 没有新词：段二开", s.s2===true);
    ok("I 没有新词：段三开", s.s3===true);

    /* J. 归档一个词后，按剩余 19 个重算 */
    var j=[]; for(i=0;i<19;i++) j.push(mk({lastResultAt:T, stage:1}));
    j.push(mk({lastResultAt:T, stage:0, archived:true}));
    s=newBatchState(T,t0,j);
    ok("J 归档词不计入分母：段二开", s.s2===true, "batch="+s.batch.length);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs;
    return out;
  }
})();
