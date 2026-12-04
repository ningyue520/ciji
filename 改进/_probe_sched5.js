/* 三段复习 + 4 点分界 + 整批计时 的验证探针（2026-11-06）
   只读函数、只改内存里的词状态，不写存档。 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  try{ if(isPhraseMode()) settings.studyMode='word'; }catch(e){}
  var now=Date.now(), t0=todayStart(), H=3600e3, D=86400e3;
  var r={}, errs=[];

  /* ---------- 1. 一天的分界（凌晨 4 点） ----------
     ⚠ 2026-11-07 修：原来的写法用「今天 2 点 / 明天 5 点」相对日历日断言，
     在凌晨 0~4 点跑会整体错位一天（此时逻辑日还是昨天，9 点属于第 1 天不是第 0 天），
     于是分出 5 条假的「天数错」。改成拿逻辑日零点 dNow 往前/后构造时刻，
     与「现在几点」无关，凌晨跑也稳。 */
  var dNow=dayStartOf(now), dStart4=dNow+4*H;   /* 本逻辑日的 00:00 与 04:00 */
  function at(h,m){ var d=new Date(); d.setHours(h,m||0,0,0); return d.getTime(); }
  r.分界={
    "凌晨2点仍属当前逻辑日": dayStartOf(dStart4+22*H)===dNow,
    "4点整进入新逻辑日":     dayStartOf(dStart4+24*H)===dNow+D,
    "次日3点仍属当前逻辑日": dayStartOf(dStart4+23*H)===dNow,
    "次日5点已属次日":       dayStartOf(dStart4+25*H)===dNow+D
  };
  if(!r.分界["凌晨2点仍属当前逻辑日"]) errs.push("凌晨2点没归到前一天");
  if(!r.分界["次日5点已属次日"]) errs.push("早上5点没算新的一天");

  /* ---------- 2. 隔天档落点 = 目标日 04:00 ---------- */
  var nine=at(9);
  function hm(ts){ var d=new Date(ts); return d.getHours()+":"+String(d.getMinutes()).padStart(2,'0'); }
  function dayOff(ts){ return Math.round((dayStartOf(ts)-t0)/D); }
  r.落点={
    "9点答1天档": [dayOff(nextAtFor(2,nine)), hm(nextAtFor(2,nine))],
    "23点答1天档": [dayOff(nextAtFor(2,at(23))), hm(nextAtFor(2,at(23)))],
    "9点答2天档": [dayOff(nextAtFor(3,nine)), hm(nextAtFor(3,nine))],
    "9点答60天档": [dayOff(nextAtFor(7,nine)), hm(nextAtFor(7,nine))],
    "9点答1小时档": [dayOff(nextAtFor(0,nine)), hm(nextAtFor(0,nine))],
    "9点答5小时档": [dayOff(nextAtFor(1,nine)), hm(nextAtFor(1,nine))]
  };
  [[2,1],[3,2],[7,60]].forEach(function(p){
    var v=nextAtFor(p[0],nine), off=dayOff(v)-dayOff(nine);
    if(off!==p[1]) errs.push("天数错:"+p[0]+"档→"+off+"天");
    if(hm(v)!=="4:00") errs.push("落点不是4:00:"+p[0]+"档→"+hm(v));
  });
  if(nextAtFor(0,nine)!==nine+H) errs.push("1小时档被改成按天");
  if(nextAtFor(1,nine)!==nine+5*H) errs.push("5小时档被改成按天");

  /* ---------- 3. 三段门控 ---------- */
  words.forEach(function(w){
    w.learnedAt=null; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null;
    w.stage=0; w.archived=false;
  });
  var W=words.slice(0,40);
  function mk(i,opt){
    var w=W[i];
    w.learnedAt=opt.learnedAt; w.stage=opt.stage;
    w.nextReviewAt=opt.nextReviewAt; w.lastResultAt=opt.lastResultAt||null;
    w.okAt=opt.lastResultAt||null;
    return w;
  }
  var nw=[mk(0,{learnedAt:t0+1000,stage:0,nextReviewAt:t0+1000}),
          mk(1,{learnedAt:t0+1000,stage:0,nextReviewAt:t0+1000}),
          mk(2,{learnedAt:t0+1000,stage:0,nextReviewAt:t0+1000})];
  mk(3,{learnedAt:t0-D,stage:0,nextReviewAt:t0-D});
  mk(4,{learnedAt:t0-5*D,stage:2,nextReviewAt:now-1000,lastResultAt:now-D});
  mk(5,{learnedAt:t0-5*D,stage:3,nextReviewAt:now-1000,lastResultAt:now-D});
  mk(6,{learnedAt:t0-20*D,stage:4,nextReviewAt:now-1000,lastResultAt:now-6*D});
  mk(7,{learnedAt:t0-20*D,stage:5,nextReviewAt:now-1000,lastResultAt:now-6*D});
  mk(8,{learnedAt:t0-60*D,stage:6,nextReviewAt:now-1000,lastResultAt:now-30*D});
  mk(9,{learnedAt:t0-90*D,stage:7,nextReviewAt:now-1000,lastResultAt:now-60*D});
  mk(10,{learnedAt:t0-5*D,stage:2,nextReviewAt:now+3*H,lastResultAt:now-D});

  function snap(tag){
    var g=sessionGroups(now,t0).g;
    return {tag:tag, 遗留:g.carry.length, 新词:g.fresh.length,
            一小时:g.r1.length, 段一:g.seg1.length,
            五小时:g.r5.length, 段二:g.seg2.length, 段三:g.seg3.length};
  }
  r.门控=[snap("新词还没记")];
  if(r.门控[0].段一!==0) errs.push("新词没记完就放出了段一");

  nw.forEach(function(w){ w.lastResultAt=now; w.okAt=now; w.nextReviewAt=now+H; });
  r.门控.push(snap("新词刚记完"));
  if(r.门控[1].段一!==2) errs.push("新词记完段一没解锁（应 2 个）");
  if(r.门控[1].段二!==0) errs.push("1 小时档没到点就放了段二");

  nw.forEach(function(w){ w.lastResultAt=now-2*H; w.nextReviewAt=now-1*H; });
  r.门控.push(snap("1小时后"));
  if(r.门控[2].段二!==2) errs.push("1 小时档过了段二没解锁");

  nw.forEach(function(w){ w.lastResultAt=now-7*H; w.nextReviewAt=now-2*H; });
  r.门控.push(snap("6小时后"));
  if(r.门控[3].段三!==2) errs.push("5 小时档过了段三没解锁");

  nw.forEach(function(w){ w.learnedAt=null; w.lastResultAt=null; w.nextReviewAt=null; w.stage=0; });
  r.门控.push(snap("今天没有新词"));
  if(r.门控[4].段二!==2 || r.门控[4].段三!==2) errs.push("没新词时三段没全开");

  /* ---------- 4. 队列顺序 ---------- */
  /* 新词 7 小时前记完、当前 5 小时档也到点 → 三段全开，一次看清全部顺序 */
  nw.forEach(function(w){ w.learnedAt=t0+1000; w.lastResultAt=now-7*H; w.okAt=now-7*H; w.stage=1; w.nextReviewAt=now-2*H; });
  var q=buildSession();
  var _gf=sessionGroups(now,t0).g;
  var homeFull=_gf.carry.length+_gf.fresh.length+_gf.r1.length+_gf.seg1.length+_gf.r5.length+_gf.seg2.length+_gf.seg3.length;
  var pos={};
  q.forEach(function(w,i){ pos[String(w.id)]=i; });
  r.顺序={
    遗留在最前: pos[String(W[3].id)]===0,
    段一在五小时档前: pos[String(W[4].id)]<pos[String(W[0].id)],
    五小时档在段二前: pos[String(W[0].id)]<pos[String(W[6].id)],
    段二在段三前: pos[String(W[6].id)]<pos[String(W[8].id)],
    未到点不在队列: pos[String(W[10].id)]===undefined
  };
  if(!r.顺序.遗留在最前) errs.push("遗留没排最前");
  if(!r.顺序.段一在五小时档前) errs.push("段一没排到 5 小时档前面");
  if(!r.顺序.段二在段三前) errs.push("段落顺序错");
  if(!r.顺序.未到点不在队列) errs.push("未到点的词进了队列");

  /* 新词还没答时：队列只给 遗留 + 新词，后面三段一律不出 */
  nw.forEach(function(w){ w.lastResultAt=null; w.okAt=null; w.stage=0; w.nextReviewAt=t0+1000; });
  var q0=buildSession();
  r.新词没答时队列={
    长度:q0.length, 只有遗留和新词:q0.every(function(w){ return String(w.id)===String(W[3].id)||String(w.id)===String(W[0].id)||String(w.id)===String(W[1].id)||String(w.id)===String(W[2].id); })
  };
  if(q0.length!==4) errs.push("新词没答时队列应只有 4 张（1 遗留 + 3 新词），实为 "+q0.length);

  /* ---------- 5. 首页计数 = 队列长度 ---------- */
  var _gl=sessionGroups(now,t0).g;
  var homeLocked=_gl.carry.length+_gl.fresh.length+_gl.r1.length+_gl.seg1.length+_gl.r5.length+_gl.seg2.length+_gl.seg3.length;
  r.首页与队列一致={全开时:homeFull+"="+q.length, 锁段时:homeLocked+"="+q0.length,
                   相等:homeFull===q.length && homeLocked===q0.length};
  if(homeFull!==q.length) errs.push("全开时首页数 "+homeFull+" ≠ 队列数 "+q.length);
  if(homeLocked!==q0.length) errs.push("锁段时首页数 "+homeLocked+" ≠ 队列数 "+q0.length);

  /* ---------- 6. 整批计时：一批共用一个起算点 ---------- */
  function batchRun(list, stageAfter){
    mSessionActive=true;
    mQueue=list.slice();
    mKeyOf=new Map();
    mServed=new Set(list.map(function(w){ return String(w.id); }));
    var at=[];
    list.forEach(function(w){
      mKeyOf.set(String(w.id), batchKeyOf(w,t0));
      w.lastResultAt=Date.now(); w.stage=stageAfter;   /* 模拟答完升到这一档 */
      var i=mQueue.findIndex(function(x){ return String(x.id)===String(w.id); });
      if(i>=0) mQueue.splice(i,1);
      settleBatch(w.id);
      at.push(w.nextReviewAt);
    });
    mSessionActive=false;
    return at;
  }
  var b1=[W[20],W[21],W[22]];
  b1.forEach(function(w){ w.learnedAt=t0+1000; w.stage=0; w.nextReviewAt=t0+1000; w.lastResultAt=null; w.okAt=null; });
  var at1=batchRun(b1,0);
  r.整批_新词批={
    三个时间戳: at1.map(function(v){ return v-at1[0]; }),
    全部一致: at1.every(function(v){ return v===at1[0]; }),
    都在1小时后: Math.abs((at1[0]-Date.now())-H)<2000
  };
  if(!r.整批_新词批.全部一致) errs.push("新词批的到期时刻没统一");
  if(!r.整批_新词批.都在1小时后) errs.push("新词批不是 1 小时后");

  var b2=[W[23],W[24],W[25]];
  b2.forEach(function(w){ w.learnedAt=t0-5*D; w.stage=1; w.nextReviewAt=now-1000; w.lastResultAt=now-6*H; w.okAt=now-6*H; });
  var at2=batchRun(b2,2);
  r.整批_5小时批={
    全部一致: at2.every(function(v){ return v===at2[0]; }),
    落明天4点: dayOff(at2[0])===1 && hm(at2[0])==="4:00"
  };
  if(!r.整批_5小时批.全部一致) errs.push("5 小时批的到期时刻没统一");
  if(!r.整批_5小时批.落明天4点) errs.push("5 小时批没落到明天 4:00");

  /* ---------- 7. 遗留两条：1 小时档归零 / 5 小时档补做不漂移 ---------- */
  var r1w=W[30];
  r1w.learnedAt=t0-D; r1w.stage=0; r1w.lastResultAt=t0-D+1000; r1w.okAt=t0-D+1000;
  r1w.nextReviewAt=t0-D+1000+H; r1w.archived=false;
  settings.resetDay=undefined; settings.newPausedDay=undefined;
  var resetN=rolloverL1Reset(t0);
  r.归零={
    命中数:resetN,
    退回新词:dueBucket(r1w,now,t0)==="new",
    档位:r1w.stage,
    今日暂停发新词:settings.newPausedDay===String(t0)
  };
  if(resetN<1) errs.push("1 小时档中断没被抓到");
  if(r.归零.退回新词!==true) errs.push("归零后没进今日新词");
  if(!r.归零.今日暂停发新词) errs.push("归零后没暂停发新词");

  /* stage=1 的遗留不该被归零（那是 5 小时档，走补做） */
  var r2w=W[31];
  r2w.learnedAt=t0-3*D; r2w.stage=1; r2w.lastResultAt=t0-D+1000; r2w.okAt=t0-D+1000;
  r2w.nextReviewAt=t0-D; r2w.archived=false;
  settings.resetDay=undefined;
  var resetN2=rolloverL1Reset(t0);
  r.归零_不动五小时档={
    档位仍然是1: r2w.stage===1,
    仍然算遗留: dueBucket(r2w,now,t0)==="carry"
  };
  if(!r.归零_不动五小时档.档位仍然是1) errs.push("5 小时档遗留被误归零");
  if(!r.归零_不动五小时档.仍然算遗留) errs.push("5 小时档遗留没进遗留");

  /* 补做：连对一次 → 记昨天 5 小时档完成 → L2，且到期点在今天 04:00 */
  mSessionActive=false;
  knowWord(r2w.id);
  r.补做={
    档位:r2w.stage,
    到期是今天4点: dayOff(r2w.nextReviewAt)===0 && hm(r2w.nextReviewAt)==="4:00",
    今天还要再出现一遍: dueBucket(r2w,now,t0)==="review"
  };
  if(r.补做.档位!==2) errs.push("补做后档位不是 L2");
  if(!r.补做.到期是今天4点) errs.push("补做后的到期点没压到今天 04:00");
  if(!r.补做.今天还要再出现一遍) errs.push("补做后今天没再出现一遍");

  /* ---------- 8. 会话内接续：记完新词，段一自动接上 ---------- */
  words.forEach(function(w){ w.learnedAt=null; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null; w.stage=0; w.archived=false; });
  var S=words.slice(50,60);
  S[0].learnedAt=t0+1000; S[0].nextReviewAt=t0+1000;                 /* 今日新词 ×3 */
  S[1].learnedAt=t0+1000; S[1].nextReviewAt=t0+1000;
  S[2].learnedAt=t0+1000; S[2].nextReviewAt=t0+1000;
  S[3].learnedAt=t0-5*D; S[3].stage=2; S[3].nextReviewAt=now-1000; S[3].lastResultAt=now-D; S[3].okAt=now-D;
  S[4].learnedAt=t0-6*D; S[4].stage=3; S[4].nextReviewAt=now-1000; S[4].lastResultAt=now-D; S[4].okAt=now-D;

  mSessionActive=true;
  mQueue=[S[0],S[1],S[2]];
  mServed=new Set(mQueue.map(function(w){ return String(w.id); }));
  mKeyOf=new Map(); mNoSettle=new Set(); mLearned=0;
  var seg1Before=sessionGroups(now,t0).g.seg1.length;
  /* 依次答完这三张（模拟 认识） */
  [S[0],S[1],S[2]].forEach(function(w){
    mKeyOf.set(String(w.id), batchKeyOf(w,t0));
    w.lastResultAt=Date.now(); w.okAt=Date.now(); w.stage=0; w.nextReviewAt=nextAtFor(0,Date.now()); w.reviewCount=(w.reviewCount||0)+1;
    var i=mQueue.findIndex(function(x){ return String(x.id)===String(w.id); });
    if(i>=0) mQueue.splice(i,1);
    settleBatch(w.id);
  });
  var more=pullNextSegment();
  r.会话接续={
    记新词前段一:seg1Before,
    记完之后接进来:more.length,
    批次是否统一: S[0].nextReviewAt===S[1].nextReviewAt && S[1].nextReviewAt===S[2].nextReviewAt,
    距现在几分钟: Math.round((S[0].nextReviewAt-Date.now())/60000)
  };
  if(more.length!==2) errs.push("新词记完后段一没接进会话（接进来 "+more.length+" 张）");
  if(!r.会话接续.批次是否统一) errs.push("新词批到期时刻没统一");
  mSessionActive=false;

  r.errs=errs;
  return r;
})();
