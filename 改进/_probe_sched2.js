/* 调度改版验证探针：造 12 种词状态，逐一确认分档 / 回炉 / 连对恢复 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  try{ if(isPhraseMode()) settings.studyMode='word'; }catch(e){}
  var now=Date.now(), t0=todayStart(), D=86400e3, H=3600e3;
  var W=words.filter(function(w){ return !w.archived; });
  var r={}, errs=[];
  function reset(w){
    w.learnedAt=null; w.stage=0; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null;
    w.archived=false; w.lapseStage=0; w.relearnOk=0; w.lapseN=0; w.lapseDay=0; w.reviewCount=0; w.lapseStreak=0;
  }
  function idOf(w){ return String(w.id); }

  var a=W[0], b=W[1], c=W[2], d=W[3], e=W[4], f=W[5];
  W.slice(0,12).forEach(reset);
  a.learnedAt=t0+1000; a.stage=0; a.nextReviewAt=t0+1000;                                   /* 今日新词，没碰 */
  b.learnedAt=t0-D;    b.stage=0; b.nextReviewAt=t0-D;                                     /* 昨天发了没背完 */
  c.learnedAt=t0+1000; c.stage=1; c.nextReviewAt=now-1000; c.lastResultAt=now-6*H;          /* 今天 L1 到点（5 小时那轮） */
  d.learnedAt=t0-5*D;  d.stage=4; d.nextReviewAt=now-2*D;  d.lastResultAt=now-6*D;          /* 老词逾期两天 */
  e.learnedAt=t0+1000; e.stage=2; e.nextReviewAt=now-1000; e.lastResultAt=now-D;            /* 今天 L2 到点 */
  f.learnedAt=t0+1000; f.stage=1; f.nextReviewAt=now+5*H;  f.lastResultAt=now;              /* 未到点 */

  r.分档={
    "今日新词_没碰":dueBucket(a,now,t0), "昨天没背完":dueBucket(b,now,t0),
    "今天L1到点":dueBucket(c,now,t0),   "老词逾期":dueBucket(d,now,t0),
    "今天L2到点":dueBucket(e,now,t0),   "未到点":dueBucket(f,now,t0)
  };
  var sess=buildSession().map(idOf);
  r.进队列={
    "今日新词":sess.indexOf(idOf(a))>=0, "昨天没背完":sess.indexOf(idOf(b))>=0,
    "今天L1到点":sess.indexOf(idOf(c))>=0, "老词逾期":sess.indexOf(idOf(d))>=0,
    "今天L2到点":sess.indexOf(idOf(e))>=0, "未到点(应false)":sess.indexOf(idOf(f))>=0
  };
  ["今日新词","昨天没背完","今天L1到点","老词逾期","今天L2到点"].forEach(function(k){
    if(!r.进队列[k]) errs.push("漏档:"+k);
  });
  if(r.进队列["未到点(应false)"]) errs.push("未到点被提前取");

  /* 新词第一次回炉 */
  var g=W[6]; reset(g); g.learnedAt=t0+1000; g.stage=0; g.nextReviewAt=t0+1000;
  forgetWord(g.id);
  r.回炉新词={ 档位:g.stage, 归来落点:g.lapseStage, 几分钟后:Math.round((g.nextReviewAt-now)/60000),
               写了okAt:!!g.okAt, 当天第几次:g.lapseN, 现在算哪档:dueBucket(g,now,t0) };
  if(r.回炉新词.档位!==0) errs.push("回炉没归零");
  if(r.回炉新词.几分钟后!==60) errs.push("回炉新词不是1小时");
  if(r.回炉新词.写了okAt) errs.push("回炉被写成完成");
  g.nextReviewAt=now-1000;
  r.回炉新词_一小时后=dueBucket(g,now,t0);

  /* 当天第二次回炉 */
  forgetWord(g.id);
  r.回炉第二次={ 当天第几次:g.lapseN, 是明天0点:(g.nextReviewAt===t0+D), 档位:g.stage };
  if(!r.回炉第二次.是明天0点) errs.push("第二次回炉没排到明天");

  /* 60 天档回炉 → 连对两次 */
  var h=W[7]; reset(h); h.learnedAt=t0-100*D; h.stage=7; h.nextReviewAt=now-1000; h.lastResultAt=now-100*D; h.reviewCount=20;
  forgetWord(h.id);
  r.回炉60天={ 档位:h.stage, 归来落点:h.lapseStage, 期望落点:6 };
  if(h.lapseStage!==6) errs.push("60天档没降到30天档");
  h.nextReviewAt=now-1; knowWord(h.id);
  r.连对第一次={ 档位:h.stage, 连续计数:h.relearnOk, 几小时后:Math.round((h.nextReviewAt-now)/H) };
  if(h.relearnOk!==1) errs.push("连对计数没加");
  h.nextReviewAt=now-1; knowWord(h.id);
  r.连对第二次={ 档位:h.stage, 归来落点:h.lapseStage, 连续计数:h.relearnOk, 几天后:Math.round((h.nextReviewAt-now)/D) };
  if(h.stage!==6) errs.push("连对两次没回到30天档");
  if(Math.round((h.nextReviewAt-now)/D)!==30) errs.push("回档后间隔不是30天");
  if(h.lapseStage!==0) errs.push("回档后记录没清");

  /* 30 天档 → 降到 14 天档（L5） */
  var m=W[8]; reset(m); m.learnedAt=t0-40*D; m.stage=6; m.nextReviewAt=now-1000; m.lastResultAt=now-40*D;
  forgetWord(m.id);
  r.回炉30天={ 归来落点:m.lapseStage, 期望:5 };
  if(m.lapseStage!==5) errs.push("30天档没降到14天档");

  /* 14 天档 → 原样回去，不降 */
  var k=W[9]; reset(k); k.learnedAt=t0-20*D; k.stage=5; k.nextReviewAt=now-1000; k.lastResultAt=now-20*D;
  forgetWord(k.id);
  r.回炉14天={ 归来落点:k.lapseStage, 期望:5 };
  if(k.lapseStage!==5) errs.push("14天档被多降了一档");

  /* 1 天档（L2）→ 没有可降，原样 */
  var p=W[10]; reset(p); p.learnedAt=t0-3*D; p.stage=2; p.nextReviewAt=now-1000; p.lastResultAt=now-3*D;
  forgetWord(p.id);
  r.回炉1天={ 归来落点:p.lapseStage, 期望:2 };

  /* 「今日完成」不认回炉 */
  var z=W[11]; reset(z); z.learnedAt=t0+1000; z.stage=0; z.nextReviewAt=t0+1000;
  forgetWord(z.id);
  var tp=getTodayPool();
  r.今日完成={ 回炉词被算完成:tp.done.map(idOf).indexOf(idOf(z))>=0 };
  if(r.今日完成.回炉词被算完成) errs.push("回炉仍被算今日完成");

  r.结论 = errs.length ? ("有问题: "+errs.join(" / ")) : "全部通过";
  return JSON.stringify(r);
})()
