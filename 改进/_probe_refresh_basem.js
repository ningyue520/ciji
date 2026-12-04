/* 2026-11-19 诊断2：点刷新也补不出新词 —— 是否 refreshToday 没重置 baseM
   复现路径：昨天遗留 20 个没答 → 今早首次打开(baseM 冻结=20、need=0 不发)
            → 把遗留全部答完 → 点「重新排」(refreshToday) → 看是否仍 freshN=0
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_refresh_basem.js 4500
*/
(async function(){
  var out={};
  function mk(i){ return {id:'rb_'+i, bookIds:['cet6'], word:'rbword'+i, phonetic:'', meanings:[{pos:'n.',text:'诊断'}],
      freq:i, mark:0, stage:0, nextReviewAt:null, reviewCount:0, lapseStreak:0, okAt:null,
      lapseTotal:0, lastResultAt:null, markAt:null, archived:false, learnedAt:null, l1Miss:0, createdAt:0}; }
  function snap(tag){
    var t0=todayStart(), now=Date.now(), src=words;
    var g=sessionGroups(now,t0,null,src).g;
    var freshN=g.fresh.length;
    var backN=src.filter(w=>!w.archived&&w.learnedAt&&w.learnedAt<t0&&!w.lastResultAt).length;
    var carryL1=g.carry.length;
    var dueLong=g.r1.length+g.seg1.length+g.r5.length+g.seg2.length+g.seg3.length;
    var q=settings.dailyQuota||{};
    return {tag:tag, hour:new Date(now).getHours(), freshN:freshN, backN:backN, todayNew:freshN+backN,
      carryL1:carryL1, dueLong:dueLong, baseM:q.baseM, used:q.used, qd:q.d,
      unlearned:src.filter(w=>!w.archived&&!w.learnedAt).length,
      onlyDue:(freshN+backN===0&&carryL1===0&&dueLong>0)};
  }
  var Y0=new Date(2026,10,10,9,0,0).getTime();
  var T1=new Date(2026,10,11,8,0,0).getTime();
  var T2=new Date(2026,10,11,10,0,0).getTime();
  var realNow=Date.now;
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; inStudy=function(){return true;};
    settings.studyMode='word'; settings.dailyNew=20; settings.order='freq';
    settings.dailyQuota={d:'',used:0}; settings.resetDay='';
    words.length=0; for(var i=0;i<200;i++) words.push(mk(i));
    // 昨天发 20 个，全没答
    Date.now=function(){return Y0;};
    for(var j=0;j<20;j++){ words[j].learnedAt=Y0; words[j].nextReviewAt=Y0; }

    // 今早首次打开 → baseM 冻结=20，need=0
    Date.now=function(){return T1;};
    ensureDailyNew();
    out.open=snap('今早首次打开');

    // 把昨天遗留全部答完（今天答的）
    var t0=todayStart(), n=0;
    words.forEach(function(w){
      if(!w.archived && w.learnedAt && w.learnedAt<t0 && !w.lastResultAt){
        w.lastResultAt=T2; w.okAt=T2; w.stage=1; w.nextReviewAt=T2+3600000; n++;
      }
    });
    out.answered=n;

    // 答完后三档（此时 baseM 仍=20）
    Date.now=function(){return T2;};
    out.afterAnswer=snap('答完遗留后');

    // 点「重新排」：直接复现 refreshToday 单词语句（不依赖 DOM 重绘）
    (function refreshWordCore(){
      var tt0=todayStart(), quota=settings.dailyNew||20, released=0, relIds=[];
      words.forEach(function(w){
        if(!w.learnedAt||w.archived||!(w.learnedAt>=tt0)) return;
        var done=w.lastResultAt&&w.lastResultAt>=tt0;
        if(!done){ w.learnedAt=null; w.stage=0; w.nextReviewAt=null; released++; relIds.push(w.id); }
      });
      __refreshSkip=relIds.length?new Set(relIds):null;
      var studied=words.filter(function(w){return !w.archived&&w.learnedAt>=tt0&&w.lastResultAt&&w.lastResultAt>=tt0;}).length;
      var q=settings.dailyQuota||{d:'',used:0};
      q.d=String(tt0); q.used=studied;          // ← 注意：没重置 q.baseM！
      settings.dailyQuota=q;
      saveData();
      ensureDailyNew();
      return {released:released, studied:studied};
    })();
    out.afterRefresh=snap('点重新排后');

    out.conclusion = out.afterRefresh.onlyDue
      ? '复现：点刷新后仍 freshN=0+backN=0 → 只剩到期复习，刷新补不出新词（baseM 未重置）'
      : ('刷新后 todayNew='+out.afterRefresh.todayNew+' baseM='+out.afterRefresh.baseM);
    out.verdict = (out.afterRefresh.baseM===20 && out.afterRefresh.todayNew===0)
      ? '确认：refreshToday 未重置 baseM，冻结值 20 继续占满名额 → need=0'
      : '需再查';
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{ Date.now=realNow; return out; }
})()
