/* 探针 3：存量修复（被每小时推后的词能否归位）+ 首页三档数字与队列一致性 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  try{ if(isPhraseMode()) settings.studyMode='word'; }catch(e){}
  var now=Date.now(), t0=todayStart(), D=86400e3;
  var W=words.filter(function(w){ return !w.archived; });
  var r={};
  function reset(w){
    w.learnedAt=null; w.stage=0; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null;
    w.archived=false; w.lapseStage=0; w.relearnOk=0; w.lapseN=0; w.lapseDay=0; w.reviewCount=0; w.lapseStreak=0;
  }
  W.slice(0,10).forEach(reset);

  /* 造一个「被每小时推后」的词：跨天 + L0 + 下次在一小时内 */
  var q=W[0]; reset(q); q.learnedAt=t0-D; q.stage=0; q.nextReviewAt=now+3600e3; q.lastResultAt=now-20*3600e3;
  var qid=String(q.id);
  saveData(); flushSave();
  var beforeMin=Math.round((q.nextReviewAt-now)/60000);
  loadData();
  var q2=words.filter(function(w){ return String(w.id)===qid; })[0];
  r.存量修复={
    修复前_分钟后:beforeMin,
    修复后_分钟后:q2?Math.round((q2.nextReviewAt-Date.now())/60000):null,
    已归位:!!(q2 && q2.nextReviewAt<=Date.now()+2000),
    落档:q2?dueBucket(q2,Date.now(),t0):null
  };

  /* 首页三档数字 vs todayPool 列表长度 */
  var W2=words.filter(function(w){ return !w.archived; });
  W2.slice(0,10).forEach(reset);
  var i;
  for(i=0;i<4;i++){ var w=W2[i]; w.learnedAt=t0+1000; w.stage=0; w.nextReviewAt=t0+1000; }               /* 4 个今日新词 */
  for(i=4;i<6;i++){ var v=W2[i]; v.learnedAt=t0-D; v.stage=0; v.nextReviewAt=t0-D; }                      /* 2 个昨天没背完 */
  for(i=6;i<9;i++){ var u=W2[i]; u.learnedAt=t0+1000; u.stage=2; u.nextReviewAt=now-1000; u.lastResultAt=now-D; } /* 3 个今天到点复习 */
  W2[9].learnedAt=t0+1000; W2[9].stage=0; W2[9].nextReviewAt=t0+1000; W2[9].lastResultAt=now-1000; W2[9].okAt=now-1000; /* 1 个今天已认识 */
  /* 三档加起来必须等于队列长度（这是唯一的硬约束：没有词掉进缝里） */
  var nNew=todayPool("new").length, nCar=todayPool("carry").length, nRev=todayPool("review").length;
  var q=buildSession().length;
  r.三档={ 今日新词:nNew, 昨日遗留:nCar, 到期复习:nRev, 合计:nNew+nCar+nRev, 队列:q };
  r.三档一致 = (nNew+nCar+nRev===q) ? "对：三档合计 = 队列长度，没有词掉出任何一档"
                                    : "不一致，有词掉档，需检查";
  return JSON.stringify(r);
})()
