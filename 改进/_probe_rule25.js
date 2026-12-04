/* 2026-11-19 对照实验：规则2.5「补足到20」 vs 现状 baseM 冻结；单词 vs 短语
   测三种遗留量：M=5 / M=10 / M=20，看今天 freshN 是多少、今日新词行数字是多少；
   再测「答完遗留后」是否只剩到期复习。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_rule25.js 4500
*/
(async function(){
  var out={word:[], phNote:'短语 ensurePhDaily 无 baseM：每天补到 N 条，遗留不占名额'};
  function mk(i){ return {id:'r25_'+i, bookIds:['cet6'], word:'rw'+i, phonetic:'', meanings:[{pos:'n.',text:'诊断'}],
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
    return {tag:tag, freshN:freshN, backN:backN, todayNew:freshN+backN, carryL1:carryL1, dueLong:dueLong,
      baseM:q.baseM, need:20-(q.baseM||0), onlyDue:(freshN+backN===0&&carryL1===0&&dueLong>0)};
  }
  var Y0=new Date(2026,10,10,9,0,0).getTime();
  var T1=new Date(2026,10,11,8,0,0).getTime();
  var realNow=Date.now;
  function run(M){   // 昨天发20个，只答完(20-M)个 → 遗留 M 个
    settings.studyMode='word'; settings.dailyNew=20; settings.order='freq';
    settings.dailyQuota={d:'',used:0}; settings.resetDay='';
    words.length=0; for(var i=0;i<300;i++) words.push(mk(i));
    Date.now=function(){return Y0;};
    for(var j=0;j<20;j++){ words[j].learnedAt=Y0; words[j].nextReviewAt=Y0; }
    // 答完前 (20-M) 个，留 M 个没答
    for(var k=0;k<20-M;k++){ words[k].lastResultAt=Y0+3600000; words[k].okAt=Y0+3600000; words[k].stage=1;
      words[k].nextReviewAt=new Date(2026,10,10,10,0,0).getTime(); }
    Date.now=function(){return T1;}; ensureDailyNew();
    var s=snap('M='+M);
    // 再把遗留答完，看是否只剩到期复习
    var t0=todayStart();
    words.forEach(function(w){ if(!w.archived&&w.learnedAt&&w.learnedAt<t0&&!w.lastResultAt){
      w.lastResultAt=T1+3600000; w.okAt=T1+3600000; w.stage=1; w.nextReviewAt=T1+3600000; } });
    var s2=snap('M='+M+' 答完遗留后');
    return {open:s, afterAnswer:s2};
  }
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; inStudy=function(){return true;};
    out.word.push(run(5));
    out.word.push(run(10));
    out.word.push(run(20));
    out.verdict = out.word.map(function(r){
      return r.open.tag+': 打开时fresh='+r.open.freshN+'(应'+(20-parseInt(r.open.tag.slice(2)))+') todayNew='+r.open.todayNew
        +' | 答完遗留后 todayNew='+r.afterAnswer.todayNew+(r.afterAnswer.onlyDue?' 【只剩到期复习】':'');
    }).join('\n');
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{ Date.now=realNow; return out; }
})()
