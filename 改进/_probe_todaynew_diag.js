/* 2026-11-19 诊断：baseM 冻结 + 答完遗留 → 今日新词行消失（单词独有、短语没有）
   场景：昨天遗留 30 个没答 → 今天首次打开(baseM 冻结、超额的顺延、need=0 不发新词)
        → 用户把今天的遗留都答完 → 今日新词行 freshN=0 + backN=0 → 消失，只剩到期复习。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_todaynew_diag.js 4500
*/
(async function(){
  var out={};
  function mk(i){ return {id:'dg_'+i, bookIds:['cet6'], word:'dgword'+i, phonetic:'', meanings:[{pos:'n.',text:'诊断'}],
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
      carryL1:carryL1, dueLong:dueLong, baseM:q.baseM, needCalc:20-(q.baseM||0),
      onlyDue:(freshN+backN===0&&carryL1===0&&dueLong>0)};
  }
  var Y0=new Date(2026,10,10,9,0,0).getTime();    // 昨天发词
  var T1=new Date(2026,10,11,8,0,0).getTime();    // 今早首次打开
  var T2=new Date(2026,10,11,10,0,0).getTime();   // 今早答完遗留
  var realNow=Date.now;
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; inStudy=function(){return true;};
    settings.studyMode='word'; settings.dailyNew=20; settings.order='freq';
    settings.dailyQuota={d:'',used:0}; settings.resetDay='';
    words.length=0; for(var i=0;i<200;i++) words.push(mk(i));
    // 昨天发 30 个新词，全没答
    Date.now=function(){return Y0;};
    for(var j=0;j<30;j++){ words[j].learnedAt=Y0; words[j].nextReviewAt=Y0; }

    // 今早首次打开：baseM 冻结，超额顺延，need=0
    Date.now=function(){return T1;};
    ensureDailyNew();
    out.open=snap('今早首次打开');

    // 把今天还在遗留里的（没答的、learnedAt<t0）全部答完
    var t0=todayStart(), n=0;
    words.forEach(function(w){
      if(!w.archived && w.learnedAt && w.learnedAt<t0 && !w.lastResultAt){
        w.lastResultAt=T2; w.okAt=T2; w.stage=1; w.nextReviewAt=T2+900000; n++;
      }
    });
    Date.now=function(){return T2;};
    out.answered=n;
    out.after=snap('答完遗留后');

    out.conclusion = out.after.onlyDue
      ? '复现：答完遗留后 freshN=0+backN=0 → 今日新词行消失，只剩到期复习（baseM 冻结导致今天不发新词）'
      : ('未复现：after.todayNew='+out.after.todayNew+' baseM='+out.after.baseM);
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{ Date.now=realNow; return out; }
})()
