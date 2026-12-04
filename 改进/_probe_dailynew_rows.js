/* 2026-11-20 验收：按规则 2.5 / 3.1 / 4.2 / 8.1 重写「每天发新词」之后的首页三行
   要点：
     · 每天打开必须有一批新词（待学池够就 20 个）
     · 昨天没答完的新词 → 算今天的「今日新词」，不进昨日遗留
     · 今日新词是递减进度：答一个少一个，答完全部 → 这一行整行消失
     · 不再有「整批拉回」占满名额导致只剩到期复习
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_dailynew_rows.js 5000
*/
(async function(){
  var out={cases:[]};
  var Y=new Date(2026,10,10,9,0,0).getTime();
  var T=new Date(2026,10,11,8,0,0).getTime();
  var realNow=Date.now;

  function mk(i){
    return {id:'dn_'+i, bookIds:['cet6'], word:'dnword'+i, phonetic:'',
      meanings:[{pos:'n.',text:'验收'}], freq:i, mark:0, stage:0, nextReviewAt:null,
      reviewCount:0, lapseStreak:0, okAt:null, lapseTotal:0, lastResultAt:null,
      markAt:null, archived:false, learnedAt:null, l1Miss:0, createdAt:0};
  }
  function snap(tag){
    var t0=todayStart(), now=Date.now(), src=words;
    var g=sessionGroups(now,t0,null,src).g;
    var carry=g.carry.length, fresh=g.fresh.length;
    var due=g.r1.length+g.seg1.length+g.r5.length+g.seg2.length+g.seg3.length;
    var q=settings.dailyQuota||{};
    return {tag:tag, 今日新词:fresh, 昨日遗留:carry, 到期复习:due,
            大字:carry+fresh+due, baseM:q.baseM};
  }
  function reset(){
    settings.dailyQuota={d:'',used:0}; settings.resetDay='';
    words.length=0; for(var i=0;i<300;i++) words.push(mk(i));
    settings.studyMode='word'; settings.dailyNew=20; settings.order='freq';
  }
  function run(name, setup, answerAll){
    reset();
    setup();
    Date.now=function(){return T;};
    var c={name:name};
    ensureDailyNew();
    c.open=snap('新的一天打开');
    if(answerAll){
      var t0=todayStart(), now=Date.now();
      var g=sessionGroups(now,t0,null,words).g;
      g.fresh.forEach(function(w){ w.lastResultAt=now; w.okAt=now; w.reviewCount=(w.reviewCount||0)+1; w.nextReviewAt=now+3600e3; w.stage=0; });
      c.afterAnswerAll=snap('把今日新词全部答完');
    }
    out.cases.push(c);
  }

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; inStudy=function(){return true;};

    /* A 昨天 20 个全部答完（正常收工） */
    run('A 昨天20个全部答完', function(){
      for(var i=0;i<20;i++){ var w=words[i]; w.learnedAt=Y; w.lastResultAt=Y+7200e3; w.stage=2; w.nextReviewAt=T+86400e3; }
    }, true);

    /* B 昨天剩 5 个没答 */
    run('B 昨天剩5个没答', function(){
      for(var i=0;i<20;i++){
        var w=words[i]; w.learnedAt=Y;
        if(i<5){ w.lastResultAt=null; w.stage=0; w.nextReviewAt=Y; }
        else { w.lastResultAt=Y+7200e3; w.stage=2; w.nextReviewAt=T+86400e3; }
      }
    }, false);

    /* C 昨天剩 10 个没答 */
    run('C 昨天剩10个没答', function(){
      for(var i=0;i<20;i++){
        var w=words[i]; w.learnedAt=Y;
        if(i<10){ w.lastResultAt=null; w.stage=0; w.nextReviewAt=Y; }
        else { w.lastResultAt=Y+7200e3; w.stage=2; w.nextReviewAt=T+86400e3; }
      }
    }, false);

    /* D 昨天剩 20 个没答（占满名额） */
    run('D 昨天剩20个没答（占满）', function(){
      for(var i=0;i<20;i++){ var w=words[i]; w.learnedAt=Y; w.lastResultAt=null; w.stage=0; w.nextReviewAt=Y; }
    }, false);

    /* E 昨天剩 25 个没答（超额，多的顺延明天） */
    run('E 昨天剩25个没答（超额顺延）', function(){
      for(var i=0;i<25;i++){ var w=words[i]; w.learnedAt=Y; w.lastResultAt=null; w.stage=0; w.nextReviewAt=Y; }
    }, false);

    /* F 一轮只做一半：10 个到 stage1、10 个还留 stage0（旧版这里会被整批拉回、只剩到期复习） */
    run('F 一轮只做一半（10到stage1/10留stage0）', function(){
      for(var i=0;i<20;i++){
        var w=words[i]; w.learnedAt=Y; w.nextReviewAt=Y+3600e3; w.lastResultAt=Y+600000;
        w.stage = i<10 ? 1 : 0;
      }
    }, false);

    /* G 5 小时档漏做（昨天做完 1 小时那轮、5 小时那轮没做） */
    run('G 5小时档整批漏做', function(){
      for(var i=0;i<20;i++){ var w=words[i]; w.learnedAt=Y; w.lastResultAt=Y+3600e3; w.stage=1; w.nextReviewAt=Y+3600e3; }
    }, false);

    out.judge={
      A_每天有20: out.cases[0].open.今日新词===20,
      A_答完消失: out.cases[0].afterAnswerAll.今日新词===0 && out.cases[0].afterAnswerAll.昨日遗留===0,
      B_补足到20: out.cases[1].open.今日新词===20,
      C_补足到20: out.cases[2].open.今日新词===20,
      D_占满也显示20: out.cases[3].open.今日新词===20,
      E_超额仍20: out.cases[4].open.今日新词===20,
      F_不再只剩到期复习: out.cases[5].open.今日新词>0,
      G_漏做仍有新词: out.cases[6].open.今日新词>0
    };
    out.ALL_PASS = Object.keys(out.judge).every(function(k){ return out.judge[k]; });
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{ Date.now=realNow; return out; }
})()
