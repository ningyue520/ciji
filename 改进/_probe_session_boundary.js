/* 2026-11-29 规则 v1.0 · P2 验收探针：一场只做当前这一段
   期望值来自 唯一规则/规则_现行版.md 5.3 / 5.4：
     「一场只做当前这一段（加上本场后面门开的段）。
       开始一场时，只装『遗留 + 新词 + 第一个有词的段』；后面的段即使已经到点，
       也不装进这一场。」「中途不接下一场的 1 小时/5 小时。」
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 360 740 _r_probe_session_boundary.png 1 - - _probe_session_boundary.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings), realPlan=planAllWords;
  var T=0, seq=0, arr=[];

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_pb_"+(++seq), bookIds:["cet6"], word:"pb"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  function ids(list){ return list.map(function(w){return w.id;}); }
  function has(list,id){ return ids(list).indexOf(id)>=0; }
  function reset(list){
    arr=list;
    planAllWords=function(){ return arr; };
  }

  try{
    var t0=dayStartOf(realNow());
    T=t0+15*H;                        /* 当天 15:00 */
    Date.now=function(){ return T; };
    settings.studyMode="word";        /* 探针只测单词流；真实存档可能是短语模式 */

    /* ============ A. 段一 20 + 1 小时 20 同时到点：只装段一 ============ */
    var seg1=[], r1=[];
    var i;
    for(i=0;i<20;i++) seg1.push(mk({stage:2, learnedAt:T-3*D, lastResultAt:T-3*D, nextReviewAt:T-2*H, okAt:T-3*D}));
    for(i=0;i<20;i++) r1.push(mk({stage:0, learnedAt:T, lastResultAt:T-2*H, nextReviewAt:T-1*H, okAt:T-2*H}));
    reset(seg1.concat(r1));
    mSessionActive=false;
    var s1=buildSession();
    ok("A 段一+1小时同时到点：只装段一 20 个", s1.length===20, "装了 "+s1.length+" 个");
    ok("A 不含 1 小时档的词", s1.every(function(w){return (w.stage|0)!==0;}), "混进了 r1 词");
    ok("A 段一一个不少", seg1.every(function(w){return has(s1,w.id);}));

    /* ============ B. 第 1 场：只有今日新词 ============ */
    var fresh=[];
    for(i=0;i<10;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    reset(fresh);
    var s2=buildSession();
    ok("B 第 1 场：装 10 个今日新词", s2.length===10, s2.length);
    ok("B 第 1 场：记下「本场有新词」", mSessionHadFresh===true);

    /* ============ C. 第 1 场做完新词 → 中途接段一 ============ */
    fresh.forEach(function(w){ w.lastResultAt=T-1*H; w.okAt=T-1*H; w.nextReviewAt=T+1*H; });
    var seg1b=[];
    for(i=0;i<8;i++) seg1b.push(mk({stage:2, learnedAt:T-5*D, lastResultAt:T-5*D, nextReviewAt:T-2*H, okAt:T-5*D}));
    reset(fresh.concat(seg1b));
    mSessionActive=true;
    mServed=new Set(fresh.map(function(w){return String(w.id);}));
    try{
      var dg=sessionGroups(T, todayStart());
      out._C_dbg={seg1:dg.g.seg1.length, r1:dg.g.r1.length, fresh:dg.g.fresh.length,
        unans:dg.st.unans, batch:dg.st.batch.length, s1:dg.st.s1, hadFresh:mSessionHadFresh};
    }catch(e){ out._C_dbg=String(e); }
    var more=pullNextSegment();
    ok("C 新词答完：中途接上段一 8 个", more.length===8, more.length);
    ok("C 接上的是段一", more.every(function(w){return (w.stage|0)>=2;}));

    /* ============ D. 段一做完 → 不许再接 1 小时档 ============ */
    mServed=new Set(fresh.concat(seg1b).map(function(w){return String(w.id);}));
    mQueue=fresh.concat(seg1b);
    mSessionActive=true;
    var more2=pullNextSegment();
    ok("D 段一做完：不再接 1 小时档", more2.length===0, "又接了 "+more2.length+" 个");

    /* ============ E. 第 2 场：1 小时 20 + 段二 20 同时有词 → 只装 1 小时 ============ */
    var r1b=[], seg2=[];
    /* 1 小时档等待中 = stage0（新词答过一次、还没升档）；stage1 是等 5 小时那轮 */
    for(i=0;i<20;i++) r1b.push(mk({stage:0, learnedAt:T, lastResultAt:T-1*H, nextReviewAt:T-1*H, okAt:T-1*H}));
    for(i=0;i<20;i++) seg2.push(mk({stage:4, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D}));
    reset(r1b.concat(seg2));
    var s3=buildSession();
    ok("E 1小时+段二同时有词：只装 1 小时 20 个", s3.length===20, "装了 "+s3.length);
    ok("E 不含段二的词", s3.every(function(w){return (w.stage|0)<=1;}));
    ok("E 记下本场段名 r1", mSessionSeg==="r1", mSessionSeg);

    /* ============ F. 1 小时整轮做完 → 中途接段二 ============ */
    r1b.forEach(function(w){ w.stage=1; w.lastResultAt=T; w.nextReviewAt=T+5*H; w.okAt=T; });
    reset(r1b.concat(seg2));
    mSessionActive=true;
    mServed=new Set(r1b.map(function(w){return String(w.id);}));
    var more3=pullNextSegment();
    ok("F 1 小时做完：中途接上段二 20 个", more3.length===20, more3.length);
    ok("F 接上的是段二", more3.every(function(w){return (w.stage|0)>=4;}));

    /* ============ G. 段二做完 → 不许再接 5 小时档 ============ */
    mServed=new Set(r1b.concat(seg2).map(function(w){return String(w.id);}));
    mSessionActive=true;
    mSessionSeg="r1";
    var more4=pullNextSegment();
    ok("G 段二做完：不再接 5 小时档", more4.length===0, "又接了 "+more4.length);

    /* ============ H. 今天压根没有新词 → 仍分三场，一场只装一场该做的 ============
       2026-12-01 规则 v1.5（4.3 + 用户口述）：不是「三段一次走完」了。 */
    var old1=[], old2=[], old3=[];
    for(i=0;i<6;i++) old1.push(mk({stage:2, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    for(i=0;i<5;i++) old2.push(mk({stage:4, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    for(i=0;i<4;i++) old3.push(mk({stage:6, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    reset(old1.concat(old2, old3));
    var s4=buildSession();
    ok("H 没有新词：第 1 场只装段一 6 个（不再一次全装）", s4.length===6, "装了 "+s4.length);
    ok("H 没有新词：段二段三没进第 1 场队",
       s4.every(function(w){return (w.stage|0)<=3;}),
       "档位="+s4.map(function(w){return w.stage;}).join(","));
    settings.stage2OpenAt=0;
    ok("H 没新词：第 2 场的那批（段二 5 个）还在，等第 1 场做完才出",
       sessionGroups(T,todayStart()).g.seg2.length===5,
       "seg2="+sessionGroups(T,todayStart()).g.seg2.length);

    /* ============ I. 遗留永远排最前 ============ */
    var carry1=mk({stage:3, learnedAt:T-20*D, lastResultAt:T-5*D, nextReviewAt:T-2*D, okAt:T-5*D});
    var fresh2=[];
    for(i=0;i<5;i++) fresh2.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T}));
    reset([carry1].concat(fresh2));
    var s5=buildSession();
    ok("I 遗留排最前", s5.length===6 && String(s5[0].id)===String(carry1.id), s5.map(function(w){return w.stage;}).join(","));

    /* ============ J. 段二 + 5 小时档同时有词 → 先做段二 ============ */
    var seg2b=[], r5b=[];
    for(i=0;i<9;i++) seg2b.push(mk({stage:4, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
    /* 5 小时档等待中 = stage1 */
    for(i=0;i<12;i++) r5b.push(mk({stage:1, learnedAt:T, lastResultAt:T-2*H, nextReviewAt:T-1*H, okAt:T-2*H}));
    reset(seg2b.concat(r5b));
    var s6=buildSession();
    ok("J 段二+5小时同时有词：先做段二 9 个", s6.length===9, "装了 "+s6.length);
    ok("J 不装 5 小时档", s6.every(function(w){return (w.stage|0)>=4;}), "混进了低档词");

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords; planAllWords=realPlan;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs;
    return out;
  }
})();
