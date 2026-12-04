/* 2026-12-01 规则 v1.5 · P10 验收探针：检验改「三步」
   期望值全部来自 唯一规则/规则_现行版.md：
     9.2-1  三步：第 1 步在第二天第 1 场、第 2 步在第 2 场（1 小时轮）、第 3 步在第 3 场（5 小时轮）
     9.2-4  第 1、2 步点回炉：不记失败、不清零、不降档
     9.2-5  第 3 步答对：检验成功、直接升一档；L8 仍 L8
     9.2-6  第 3 步答错：失败 +1；连续两次 → 降一档、清零
     9.2-7  第 3 步答错后，明天从第 1 步重走
     9.3    跨 4 点 = 失败计数保留（不增加）
     9.4    跨 4 点 → 重走完整检验日（回到第 1 步）
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 360 740 _r_probe_inspect_v3.png 1 - - _probe_inspect_v3.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var T=0, seq=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderStartPanel=function(){}; renderAllViews=function(){}; updateMobileHeader=function(){};
    syncUndoBtns=function(){}; bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_p3_"+(_p3t=++seq), bookIds:["cet6"], word:"p3_"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _p3t=0;

  function makeSession(list){
    mSessionActive=true;
    mQueue=list.slice();
    mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
    mServed=new Set(list.map(function(w){return String(w.id);}));
    mSessionHadFresh=false; mSessionSeg="";
  }
  function isDayCut(ts){ return ts && new Date(ts).getHours()===4 && new Date(ts).getMinutes()===0; }
  function dayGap(ts){ return Math.round((dayStartOf(ts)-todayStart())/D); }
  function near(a,b,tol){ return Math.abs(a-b)<=(tol||2000); }

  try{
    var baseDay=dayStartOf(realNow());
    T=baseDay+15*H;                       /* 锁在今天 15:00，避免 0~4 点逻辑日漂移 */
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.dailyQuota={d:String(todayStart()),baseM:0};

    /* ================= A. L4 点回炉 → 进检验第 1 步，等明天 04:00 ================= */
    var a=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T});
    words=[a];
    mSessionActive=false;
    forgetWord(a.id);
    ok("A L4 回炉 → 档位保持 L4", (a.stage|0)===3, "stage="+a.stage);
    ok("A → inspBase=3", (a.inspBase|0)===3, "inspBase="+a.inspBase);
    ok("A → inspStep=0（等第 1 步）", (a.inspStep|0)===0, "inspStep="+a.inspStep);
    ok("A → 第 1 步排在明天 04:00",
       isDayCut(a.nextReviewAt) && dayGap(a.nextReviewAt)===1,
       a.nextReviewAt?("隔"+dayGap(a.nextReviewAt)+"天"+(isDayCut(a.nextReviewAt)?"":"非04:00")):"null");

    /* ================= B. 第 1 步答对 → 第 2 步，不升档、不记失败 ================= */
    /* 构造：今天没有新词（没轮可搭）→ 第 2 步应自己 +1 小时 */
    words=[a];
    a.nextReviewAt=T-1000;               /* 到点，可以做第 1 步 */
    makeSession([a]);
    T+=60e3;
    knowWord(a.id);
    ok("B 第 1 步答对 → inspStep=1", (a.inspStep|0)===1, "inspStep="+a.inspStep);
    ok("B 第 1 步答对 → 档位不动（仍 L4）", (a.stage|0)===3, "stage="+a.stage);
    ok("B 第 1 步答对 → 失败计数不动", (a.inspFail|0)===0, "inspFail="+a.inspFail);
    ok("B 第 1 步答对 → 下一步有到期时刻", !!a.nextReviewAt, String(a.nextReviewAt));

    /* ================= C. 第 1 步答错 → 同样只推进到第 2 步 ================= */
    var c=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
              inspBase:3, inspStep:0, inspFail:0});
    words=[c];
    makeSession([c]);
    T+=60e3;
    forgetWord(c.id);
    ok("C 第 1 步答错 → inspStep=1", (c.inspStep|0)===1, "inspStep="+c.inspStep);
    ok("C 第 1 步答错 → 不记失败", (c.inspFail|0)===0, "inspFail="+c.inspFail);
    ok("C 第 1 步答错 → 档位不动", (c.stage|0)===3, "stage="+c.stage);

    /* ================= D. 第 2 步答对 → 第 3 步 ================= */
    c.nextReviewAt=T-1000;
    T+=60e3;
    knowWord(c.id);
    ok("D 第 2 步答对 → inspStep=2", (c.inspStep|0)===2, "inspStep="+c.inspStep);
    ok("D 第 2 步答对 → 档位不动", (c.stage|0)===3, "stage="+c.stage);
    ok("D 第 2 步答对 → 失败计数不动", (c.inspFail|0)===0, "inspFail="+c.inspFail);

    /* ================= E. 第 2 步答错 → 第 3 步，不记失败 ================= */
    var e1=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
               inspBase:3, inspStep:1, inspFail:0});
    words=[e1];
    makeSession([e1]);
    T+=60e3;
    forgetWord(e1.id);
    ok("E 第 2 步答错 → inspStep=2", (e1.inspStep|0)===2, "inspStep="+e1.inspStep);
    ok("E 第 2 步答错 → 不记失败", (e1.inspFail|0)===0, "inspFail="+e1.inspFail);
    ok("E 第 2 步答错 → 档位不动", (e1.stage|0)===3, "stage="+e1.stage);

    /* ================= F. 第 3 步答对 → 检验成功、升一档 ================= */
    words=[c];                      /* E 段换过 words，这里要把 c 放回去，否则 findWord 找不到 */
    c.nextReviewAt=T-1000;
    T+=60e3;
    knowWord(c.id);
    ok("F 第 3 步答对 → 升一档（L4→L5）", (c.stage|0)===4, "stage="+c.stage);
    ok("F → 检验结束（inspBase 清零）", (c.inspBase|0)===0, "inspBase="+c.inspBase);
    ok("F → 失败计数清零", (c.inspFail|0)===0, "inspFail="+c.inspFail);
    ok("F → 按新档位排到期（L5=6 天）",
       isDayCut(c.nextReviewAt) && dayGap(c.nextReviewAt)===6,
       c.nextReviewAt?("隔"+dayGap(c.nextReviewAt)+"天"):"null");

    /* ================= G. 第 3 步答错（失败 0 次）→ 记 1 次、明天重走第 1 步 ============ */
    var g=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
              inspBase:3, inspStep:2, inspFail:0});
    words=[g];
    makeSession([g]);
    T+=60e3;
    forgetWord(g.id);
    ok("G 第 3 步答错 → 失败 +1", (g.inspFail|0)===1, "inspFail="+g.inspFail);
    ok("G → 明天从第 1 步重走（inspStep=0）", (g.inspStep|0)===0, "inspStep="+g.inspStep);
    ok("G → 仍留在检验（inspBase=3）", (g.inspBase|0)===3, "inspBase="+g.inspBase);
    ok("G → 档位不动", (g.stage|0)===3, "stage="+g.stage);
    ok("G → 到期是明天 04:00",
       isDayCut(g.nextReviewAt) && dayGap(g.nextReviewAt)===1,
       g.nextReviewAt?("隔"+dayGap(g.nextReviewAt)+"天"):"null");

    /* ================= H. 第 3 步答错（已失败 1 次）→ 降一档 ================= */
    var h=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
              inspBase:3, inspStep:2, inspFail:1});
    words=[h];
    makeSession([h]);
    T+=60e3;
    forgetWord(h.id);
    ok("H 连续两次失败 → 降一档（L4→L3）", (h.stage|0)===2, "stage="+h.stage);
    ok("H → 检验结束", (h.inspBase|0)===0, "inspBase="+h.inspBase);
    ok("H → 失败计数清零", (h.inspFail|0)===0, "inspFail="+h.inspFail);

    /* ================= I. L8 第 3 步答对 → 仍 L8 ================= */
    var i8=mk({stage:7, learnedAt:T-90*D, lastResultAt:T-90*D, nextReviewAt:T,
               inspBase:7, inspStep:2, inspFail:0});
    words=[i8];
    makeSession([i8]);
    T+=60e3;
    knowWord(i8.id);
    ok("I L8 第 3 步答对 → 仍 L8（不毕业）", (i8.stage|0)===7, "stage="+i8.stage);
    ok("I → 检验结束", (i8.inspBase|0)===0, "inspBase="+i8.inspBase);
    ok("I → 60 天后 04:00", isDayCut(i8.nextReviewAt) && dayGap(i8.nextReviewAt)===60,
       isDayCut(i8.nextReviewAt)?("隔"+dayGap(i8.nextReviewAt)+"天"):"null");

    /* ================= J. L8 第 3 步答错（已失败 1 次）→ 降 L7 ================= */
    var j8=mk({stage:7, learnedAt:T-90*D, lastResultAt:T-90*D, nextReviewAt:T,
               inspBase:7, inspStep:2, inspFail:1});
    words=[j8];
    makeSession([j8]);
    T+=60e3;
    forgetWord(j8.id);
    ok("J L8 连续两次失败 → 降 L7", (j8.stage|0)===6, "stage="+j8.stage);
    ok("J → 检验结束", (j8.inspBase|0)===0, "inspBase="+j8.inspBase);

    /* ================= K. 第 2 步答错后跨 4 点 → 回到第 1 步，失败不增加 ============ */
    var k=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
              inspBase:3, inspStep:1, inspFail:0});
    words=[k];
    k.nextReviewAt=dayCutAt(todayStart())-H;     /* 昨天到期 */
    settings.resetDay="";
    rolloverL1Reset(todayStart());
    ok("K 跨 4 点 → 回到第 1 步", (k.inspStep|0)===0, "inspStep="+k.inspStep);
    ok("K 跨 4 点 → 失败计数不增加", (k.inspFail|0)===0, "inspFail="+k.inspFail);
    ok("K 跨 4 点 → 进遗留", dueBucket(k, Date.now(), todayStart())==="carry",
       dueBucket(k, Date.now(), todayStart()));

    /* ================= L. 今天有 1 小时轮 → 第 2 步搭那一轮 ================= */
    /* 造：3 个新词今天答完（stage0、LearnedAt 今天、nextReviewAt=+1h），
       再加一个检验词，它的第 2 步应该拿到同一个时刻 */
    var batch=[], bi;
    for(bi=0;bi<3;bi++) batch.push(mk({stage:0, learnedAt:T, lastResultAt:T, nextReviewAt:T+2*H}));
    var lw=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:null,
               inspBase:3, inspStep:1, inspFail:0});
    words=batch.concat([lw]);
    mSessionActive=false;
    syncInspSchedule();
    ok("L 第 2 步搭今天这一轮（= 1 小时轮时刻）",
       near(lw.nextReviewAt, T+2*H, 3000),
       lw.nextReviewAt?((lw.nextReviewAt-T)/H).toFixed(2)+"h":"null");

    /* ================= M. 今天这一轮已经过完 → 第 2 步顺延明天 04:00 =============== */
    /* 让 3 个新词都升到 stage>=1（1 小时轮整轮做完） */
    batch.forEach(function(w){ w.stage=1; w.nextReviewAt=T+5*H; });
    var mw=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:null,
               inspBase:3, inspStep:1, inspFail:0});
    words=batch.concat([mw]);
    syncInspSchedule();
    ok("M 轮已过 → 第 2 步顺延明天 04:00",
       isDayCut(mw.nextReviewAt) && dayGap(mw.nextReviewAt)===1,
       mw.nextReviewAt?(isDayCut(mw.nextReviewAt)?"04:00 隔"+dayGap(mw.nextReviewAt)+"天":"非04:00"):"null");

    /* ================= N. 第 2 步答对、今天没有 5 小时轮 → 第 3 步自己 +5 小时 ========= */
    /* 规则 9.2-3 + 9.5：没有轮可搭时，检验词自己撑起那一场——第 3 步 = 第 2 步做完 +5 小时，
       不是顺延到明天 04:00。这条 2026-12-01 调试台第 13 卡报出来的：
       syncInspSchedule 先判 s3（轮已过）再判 none（今天没批），而「今天没新词」时
       none 和 s3 同时为真，于是永远被排到明天，走不到「自己 +5 小时」那一句。 */
    var nw=mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T,
               inspBase:3, inspStep:1, inspFail:0});
    words=[nw];
    makeSession([nw]);
    T+=60e3;
    knowWord(nw.id);
    ok("N 第 2 步答对 → inspStep=2", (nw.inspStep|0)===2, "inspStep="+nw.inspStep);
    ok("N 今天没轮 → 第 3 步自己 +5 小时",
       near(nw.nextReviewAt, T+5*H, 3000),
       nw.nextReviewAt?(isDayCut(nw.nextReviewAt)?"排到04:00 隔"+dayGap(nw.nextReviewAt)+"天"
                        :((nw.nextReviewAt-T)/H).toFixed(2)+"h"):"null");

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
