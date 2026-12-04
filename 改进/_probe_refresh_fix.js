/* 2026-11-19 诊断3：对照实验 —— refreshToday 重置 baseM 能否救回新词
   同一场景跑两遍：
     A) 现状：刷新只重设 q.d/q.used，不动 q.baseM  → 预期 need=0，补不出
     B) 若重置 q.baseM=undefined（让 ensureDailyNew 用当天实时遗留重算）→ 预期 need=20，发出新词
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_refresh_fix.js 4500
*/
(async function(){
  var out={};
  function mk(i){ return {id:'rf_'+i, bookIds:['cet6'], word:'rfword'+i, phonetic:'', meanings:[{pos:'n.',text:'诊断'}],
      freq:i, mark:0, stage:0, nextReviewAt:null, reviewCount:0, lapseStreak:0, okAt:null,
      lapseTotal:0, lastResultAt:null, markAt:null, archived:false, learnedAt:null, l1Miss:0, createdAt:0}; }
  function freshN(){ var t0=todayStart(), g=sessionGroups(Date.now(),t0,null,words).g; return g.fresh.length; }
  var Y0=new Date(2026,10,10,9,0,0).getTime();
  var T1=new Date(2026,10,11,8,0,0).getTime();
  var T2=new Date(2026,10,11,10,0,0).getTime();
  var realNow=Date.now;
  function setup(quota){
    settings.studyMode='word'; settings.dailyNew=quota; settings.order='freq';
    settings.dailyQuota={d:'',used:0}; settings.resetDay='';
    words.length=0; for(var i=0;i<200;i++) words.push(mk(i));
    Date.now=function(){return Y0;};
    for(var j=0;j<quota;j++){ words[j].learnedAt=Y0; words[j].nextReviewAt=Y0; }  // 昨天发 quota 个全没答
    Date.now=function(){return T1;}; ensureDailyNew();                              // 今早首次打开（baseM 冻结）
    var t0=todayStart();
    words.forEach(function(w){ if(!w.archived&&w.learnedAt&&w.learnedAt<t0&&!w.lastResultAt){
      w.lastResultAt=T2; w.okAt=T2; w.stage=1; w.nextReviewAt=T2+3600000; } });     // 把遗留答完
    Date.now=function(){return T2;};
  }
  function refreshWith(resetBaseM){
    var tt0=todayStart(), released=0, relIds=[];
    words.forEach(function(w){
      if(!w.learnedAt||w.archived||!(w.learnedAt>=tt0)) return;
      var done=w.lastResultAt&&w.lastResultAt>=tt0;
      if(!done){ w.learnedAt=null; w.stage=0; w.nextReviewAt=null; released++; relIds.push(w.id); }
    });
    __refreshSkip=relIds.length?new Set(relIds):null;
    var studied=words.filter(function(w){return !w.archived&&w.learnedAt>=tt0&&w.lastResultAt&&w.lastResultAt>=tt0;}).length;
    var q=settings.dailyQuota||{d:'',used:0};
    q.d=String(tt0); q.used=studied;
    if(resetBaseM){ delete q.baseM; }        // 对照：重置冻结名额
    settings.dailyQuota=q;
    saveData(); ensureDailyNew();
    return {released:released, studied:studied, fresh:freshN(), baseM:(settings.dailyQuota||{}).baseM};
  }
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; inStudy=function(){return true;};

    // A 现状
    setup(20); out.A_current = refreshWith(false);
    // B 重置 baseM
    setup(20); out.B_resetBaseM = refreshWith(true);
    // C 小配额场景（dailyNew=10，昨天遗留 10 个 → 占满）
    setup(10); out.C_smallQuota_current = refreshWith(false);
    setup(10); out.D_smallQuota_reset = refreshWith(true);

    out.verdict =
      'A(现状 20份额): fresh='+out.A_current.fresh+' baseM='+out.A_current.baseM+
      ' | B(重置): fresh='+out.B_resetBaseM.fresh+' baseM='+out.B_resetBaseM.baseM+
      ' | C(10份额现状): fresh='+out.C_smallQuota_current.fresh+
      ' | D(10份额重置): fresh='+out.D_smallQuota_reset.fresh;
    out.conclusion = (out.A_current.fresh===0 && out.B_resetBaseM.fresh>0)
      ? '确认修法有效：现状刷新补不出新词，重置 baseM 后能补出'
      : '结论见 verdict，需人工判断';
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{ Date.now=realNow; return out; }
})()
