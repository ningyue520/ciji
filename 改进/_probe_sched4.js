/* 探针 4：清空后精确造数 → 校验三档数字 = 各档列表长度 = 队列条数，并渲染首页截图 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  try{ if(isPhraseMode()) settings.studyMode='word'; }catch(e){}
  var now=Date.now(), t0=todayStart(), D=86400e3;
  var r={};
  /* 全部清成未学，杜绝启动时自动发放的 20 个新词当干扰项 */
  words.forEach(function(w){
    w.learnedAt=null; w.stage=0; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null;
    w.archived=false; w.lapseStage=0; w.relearnOk=0; w.lapseN=0; w.lapseDay=0; w.reviewCount=0; w.lapseStreak=0;
  });
  var W=words, i;
  for(i=0;i<4;i++){ W[i].learnedAt=t0+1000; W[i].stage=0; W[i].nextReviewAt=t0+1000; }                          /* 4 今日新词（没碰） */
  for(i=4;i<6;i++){ W[i].learnedAt=t0-D; W[i].stage=0; W[i].nextReviewAt=t0-D; }                                /* 2 昨天没背完 */
  for(i=6;i<9;i++){ W[i].learnedAt=t0+1000; W[i].stage=2; W[i].nextReviewAt=now-1000; W[i].lastResultAt=now-D; } /* 3 今天到点复习 */
  W[9].learnedAt=t0+1000; W[9].stage=0; W[9].nextReviewAt=t0+1000; W[9].lastResultAt=now-3600e3; W[9].okAt=now-3600e3; /* 已认识的新词 */
  W[10].learnedAt=t0+1000; W[10].stage=0; W[10].nextReviewAt=now+3600e3; W[10].lastResultAt=now-600e3; W[10].okAt=null;   /* 回炉过、还要 1 小时才到点 */

  var nNew=todayPool("new").length, nCar=todayPool("carry").length, nRev=todayPool("review").length;
  var q=buildSession().length;
  r.三档={ 今日新词:nNew, 昨日遗留:nCar, 到期复习:nRev, 队列:q };
  r.判定 = (nNew===4 && nCar===2 && nRev===4 && q===10)
    ? "对：4新词(已认识/回炉的不算) + 2遗留 + 4复习(3个今天到点+1个已认识到期)"
    : "不一致";

  settings.theme="light";
  try{ applyTheme(); }catch(e){}
  try{ renderStartPanel(); }catch(e){ r.renderErr=String(e); }
  return JSON.stringify(r);
})()
