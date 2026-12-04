/* 9 档规则落地探针（2026-11-08）
   验证：档位映射 / 回炉分流（L0·L1 升档、L2~L8 检验）/ 检验两跳与降档 /
         检验跨 4 点进遗留 / L1 漏做第一次与连续第二次 / 每日配额 M+N / 三段门控 / 队列顺序。
   只改内存里的合成词，不动真实词库；写盘与重绘函数临时换成空操作。 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    renderDeck=function(){}; renderStartPanel=function(){}; renderAllViews=function(){};
    updateMobileHeader=function(){}; syncUndoBtns=function(){}; bumpStat=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  /* 2026-11-30：探针必须自己锁时间。真实时间落在 0:00~4:00 时 todayStart() 还是昨天，
     ensureDailyNew 按规则不发放（配额那条必红），「今天的新词」也会跨到逻辑日的明天。
     锁到当天 09:00，跟其他探针一致。 */
  var realNow9=Date.now;
  var T9=dayStartOf(realNow9())+9*H;
  Date.now=function(){ return T9; };

  var made=[];
  function mk(o){
    var w={id:"_p9_"+(made.length+1), bookIds:["cet6"], word:"probe"+made.length, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:1, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:Date.now(), learnedAt:null, lastResultAt:null};
    for(var k in o) w[k]=o[k];
    words.push(w); made.push(w); return w;
  }
  function isProbe(w){ return String(w.id).indexOf("_p9_")===0; }
  /* 清场：真实词全部「没学过」，合成词全部归档 → 只剩测试要用的那一个 */
  function wipe(){
    words.forEach(function(w){
      if(isProbe(w)){ w.archived=true; }
      else { w.learnedAt=null; w.lastResultAt=null; w.nextReviewAt=null; w.stage=0; w.okAt=null; w.archived=false; }
    });
  }
  function cleanup(){ words=words.filter(function(w){ return !isProbe(w); }); }
  function near(a,b,tol){ return Math.abs(a-b)<=tol; }
  function dayGap(ts){ return Math.round((dayStartOf(ts)-dayStartOf(Date.now()))/D); }
  /* 模拟「到点答题」：把下一次到期设成现在，上次作答按跳数往前推（检验的当前跳靠这个差反推） */
  function dueHop(w, hop){ var n=Date.now(); w.nextReviewAt=n; w.lastResultAt=n-(hop===2?5*H:H); }

  var now=Date.now();

  try{
    /* ---------- 1. 档位映射（规则 L 编号） ---------- */
    ok("L0=没答过的新词", levelOf({stage:0,lastResultAt:null})===0);
    ok("L1=答过一次", levelOf({stage:0,lastResultAt:1})===1);
    ok("L2=stage1", levelOf({stage:1,lastResultAt:1})===2);
    ok("L8=stage7", levelOf({stage:7,lastResultAt:1})===8);
    ok("MAX_STAGE 仍是 7（stage7=L8）", MAX_STAGE===7);

    /* ---------- 2. 认识：正常升档 ---------- */
    var a=mk({learnedAt:now, nextReviewAt:now});
    knowWord(a.id);
    ok("L0 认识 → 等 1 小时", a.stage===0 && near(a.nextReviewAt-Date.now(),H,60e3), [a.stage,(a.nextReviewAt-Date.now())/H].join("/"));
    knowWord(a.id);
    ok("L1 认识 → L2 等 5 小时", a.stage===1 && near(a.nextReviewAt-Date.now(),5*H,60e3), [a.stage,(a.nextReviewAt-Date.now())/H].join("/"));
    var hi=mk({learnedAt:now-D*40, lastResultAt:now-D*40, nextReviewAt:now, stage:6});
    knowWord(hi.id);
    ok("L7 认识 → L8 等 60 天", hi.stage===7 && dayGap(hi.nextReviewAt)===60, [hi.stage,dayGap(hi.nextReviewAt)].join("/"));
    var top=mk({learnedAt:now-D*90, lastResultAt:now-D*90, nextReviewAt:now, stage:7});
    knowWord(top.id);
    ok("L8 认识 → 仍 L8、60 天循环", top.stage===7 && dayGap(top.nextReviewAt)===60, [top.stage,dayGap(top.nextReviewAt)].join("/"));

    /* ---------- 3. 回炉：L0 / L1 升档 ---------- */
    var f0=mk({learnedAt:now, nextReviewAt:now});
    forgetWord(f0.id);
    ok("L0 回炉 → 升 L1、等 1 小时", f0.stage===0 && near(f0.nextReviewAt-Date.now(),H,60e3) && (f0.lapseTotal|0)===1, [f0.stage,f0.lapseTotal].join("/"));
    var f1=mk({learnedAt:now-H*2, lastResultAt:now-H*2, nextReviewAt:now, stage:0});
    forgetWord(f1.id);
    ok("L1 回炉 → 升 L2、等 5 小时", f1.stage===1 && near(f1.nextReviewAt-Date.now(),5*H,60e3), f1.stage);

    /* ---------- 4. 回炉：L2~L8 进检验（2026-12-01 规则 v1.5：三步） ---------- */
    var ins=mk({learnedAt:now-D*20, lastResultAt:now-D*20, nextReviewAt:now, stage:4});   /* L5 */
    forgetWord(ins.id);
    ok("L5 回炉 → 进检验、档位不变、第 1 步排明天 04:00",
       ins.inspBase===4 && ins.stage===4 && (ins.inspStep|0)===0 && ins.inspFail===0
         && dayGap(ins.nextReviewAt)===1 && new Date(ins.nextReviewAt).getHours()===4,
       [ins.inspBase,ins.stage,ins.inspStep,ins.nextReviewAt?dayGap(ins.nextReviewAt):"null"].join("/"));
    ins.nextReviewAt=Date.now();               /* 模拟第 1 步到点 */
    ok("第 1 步到点 → 落 insp1（第 1 场）",
       sessionGroups(Date.now(),todayStart()).g.insp1.indexOf(ins)>=0);

    /* 第 1 步答对 → 第 2 步（不升档、不记失败） */
    knowWord(ins.id);
    ok("第 1 步答对 → 进第 2 步、不升档",
       (ins.inspStep|0)===1 && ins.stage===4 && (ins.inspFail|0)===0,
       ins.inspStep+"/"+ins.stage);
    ok("第 1 步答对 → 有到期时刻（搭轮或自己 +1 小时）", !!ins.nextReviewAt, String(ins.nextReviewAt));
    ins.nextReviewAt=Date.now();               /* 模拟第 2 步到点 */
    ok("第 2 步到点 → 落 r1（第 2 场）",
       sessionGroups(Date.now(),todayStart()).g.r1.indexOf(ins)>=0);

    /* 第 2 步答对 → 第 3 步 */
    knowWord(ins.id);
    ok("第 2 步答对 → 进第 3 步、不升档",
       (ins.inspStep|0)===2 && ins.stage===4 && (ins.inspFail|0)===0,
       ins.inspStep+"/"+ins.stage);
    ins.nextReviewAt=Date.now();               /* 模拟第 3 步到点 */
    ok("第 3 步到点 → 落 r5（第 3 场）",
       sessionGroups(Date.now(),todayStart()).g.r5.indexOf(ins)>=0);

    /* 第 3 步答对 → 升一档、清检验 */
    knowWord(ins.id);
    ok("检验通过 → 升一档（L5→L6）、计数清零",
       ins.stage===5 && ins.inspBase===0 && ins.inspFail===0, [ins.stage,ins.inspBase,ins.inspFail].join("/"));
    ok("升一档后按新档位排到期（L6=14 天）", dayGap(ins.nextReviewAt)===14, dayGap(ins.nextReviewAt));

    /* ---------- 5. 检验：连续两次第 3 步答错 → 降一档 ---------- */
    var fail=mk({learnedAt:now-D*20, lastResultAt:now-D*20, nextReviewAt:now, stage:4});
    forgetWord(fail.id);                       /* 进检验，等第 1 步 */
    fail.nextReviewAt=Date.now();
    forgetWord(fail.id);                       /* 第 1 步答错：不计失败 */
    ok("第 1 步答错 不计失败、进第 2 步",
       (fail.inspFail|0)===0 && (fail.inspStep|0)===1, [fail.inspFail,fail.inspStep].join("/"));
    fail.nextReviewAt=Date.now();
    forgetWord(fail.id);                       /* 第 2 步答错：仍不计失败 */
    ok("第 2 步答错 仍不计失败、进第 3 步",
       (fail.inspFail|0)===0 && (fail.inspStep|0)===2, [fail.inspFail,fail.inspStep].join("/"));
    fail.nextReviewAt=Date.now();
    forgetWord(fail.id);                       /* 第 3 步答错 → 失败 1 */
    ok("第 3 步答错：计数=1、明天从第 1 步重走",
       (fail.inspFail|0)===1 && (fail.inspStep|0)===0
         && dayGap(fail.nextReviewAt)===1 && new Date(fail.nextReviewAt).getHours()===4,
       [fail.inspFail,fail.inspStep].join("/"));
    /* 第二个检验日：前两步过了（这里直接摆到第 3 步），第 3 步再答错 → 失败 2 → 降档 */
    fail.inspStep=2; fail.nextReviewAt=Date.now();
    forgetWord(fail.id);
    ok("连续两次失败 → 降一档（L5→L4）、计数清零",
       fail.stage===3 && fail.inspBase===0 && fail.inspFail===0, [fail.stage,fail.inspBase,fail.inspFail].join("/"));
    ok("降档后按新档位重算到期（L4=2 天）", dayGap(fail.nextReviewAt)===2, dayGap(fail.nextReviewAt));

    /* ---------- 6. 检验跨 4 点 → 进遗留、第二天重走完整检验日 ---------- */
    var cross=mk({learnedAt:now-D*20, lastResultAt:now-H*6, nextReviewAt:now, stage:4});
    forgetWord(cross.id);                      /* 进检验 */
    cross.inspStep=1;                          /* 假设第一天 1 小时那步已经做了 */
    cross.nextReviewAt=todayStart()-H;         /* 昨天到期：模拟跨了 4 点没做完 */
    settings.resetDay="";
    rolloverL1Reset(todayStart());
    ok("检验跨 4 点 → 进遗留", dueBucket(cross,Date.now(),todayStart())==="carry");
    ok("检验跨 4 点 → 1 小时那步作废、从第一步重走", (cross.inspStep|0)===0, cross.inspStep);
    ok("检验跨 4 点 → 失败计数不增加", (cross.inspFail|0)===0, cross.inspFail);
    ok("检验词不在归零判据里（档位不变）", (cross.stage|0)===4);

    /* ---------- 7. L1 漏做：每次都归零（2026-11-29 删掉连续第二次例外） ---------- */
    var d0=todayStart();
    var miss=mk({learnedAt:d0-D, lastResultAt:d0-H*5, nextReviewAt:d0-H*3, stage:0});
    settings.resetDay="";
    rolloverL1Reset(d0);
    ok("第一次 L1 漏做 → 归零当今日新词",
       miss.learnedAt===d0 && miss.lastResultAt===null && miss.stage===0 && (miss.l1Miss|0)===1,
       [miss.learnedAt===d0,miss.l1Miss].join("/"));
    ok("第一次漏做 → 不再写「暂停发新词」", !settings.newPausedDay);
    miss.learnedAt=d0-D; miss.lastResultAt=d0-H*5; miss.nextReviewAt=d0-H*3;
    settings.resetDay="";
    rolloverL1Reset(d0);
    ok("连续第二次 L1 漏做 → 仍然归零（没有例外）",
       (miss.l1Miss|0)===1 && miss.learnedAt===d0, [miss.l1Miss,miss.learnedAt===d0].join("/"));
    ok("连续第二次 → 仍然当今日新词", dueBucket(miss,Date.now(),d0)==="new");
    miss.nextReviewAt=Date.now()-1000;
    knowWord(miss.id);
    ok("归零词答完 → 只到 L1（新词第一次不升档）", (miss.stage|0)===0, miss.stage);

    /* ---------- 8. 每日配额 M + N ---------- */
    (function(){
      wipe();
      var d1=todayStart();
      settings.resetDay=String(d1);   /* 跳过归零逻辑，单独测配额 */
      settings.dailyNew=20;
      settings.dailyQuota={d:"",used:0};   /* 清掉上一次运行残留的冻结基数 */
      var i;
      for(i=0;i<5;i++) mk({learnedAt:d1-D, lastResultAt:null, nextReviewAt:d1-D});   /* M=5：昨天没答完 */
      for(i=0;i<8;i++) mk({learnedAt:d1, lastResultAt:null, nextReviewAt:null});     /* N=8：今天归零词 */
      ensureDailyNew();
      var issued=0, issuedIds=[];
      words.forEach(function(w){
        if(!isProbe(w) && w.learnedAt && w.learnedAt>d1 && w.learnedAt<d1+D){
          issued++; issuedIds.push(((w.learnedAt-d1)/H).toFixed(1)+"h");
        }
      });
      var stillN=0;
      words.forEach(function(w){ if(isProbe(w) && !w.archived && w.learnedAt===d1) stillN++; });
      ok("M=5 + N=8 → 从待学池取 7、总数 20", issued===7 && stillN===8,
         "issued="+issued+" stillN="+stillN+" ["+issuedIds.slice(0,20).join(",")+"]");
    })();

    /* ---------- 9. 三段门控：锚点是「那轮过完」不是时间 ---------- */
    (function(){
      wipe();
      settings.resetDay=String(todayStart());
      var tt=todayStart(), nn=Date.now();
      var b1=mk({learnedAt:nn, lastResultAt:null, nextReviewAt:nn, stage:0});
      ok("新词没答完 → 段一不开", newBatchState(nn,tt).s1===false);
      b1.lastResultAt=nn;
      var sB=newBatchState(nn,tt);
      ok("新词答完但 1 小时那轮没过 → 段二不开", sB.s1===true && sB.s2===false, [sB.s1,sB.s2].join("/"));
      b1.stage=1;                        /* 模拟 1 小时那轮过完 */
      var sC=newBatchState(nn,tt);
      ok("1 小时那轮过完 → 段二开、段三还不开", sC.s2===true && sC.s3===false, [sC.s2,sC.s3].join("/"));
      b1.stage=2;                        /* 模拟 5 小时那轮过完 */
      ok("5 小时那轮过完 → 段三开", newBatchState(nn,tt).s3===true);
    })();

    /* ---------- 10. 队列顺序：段一在 1 小时档之前 ---------- */
    (function(){
      wipe();
      var nn=Date.now(), tt=todayStart();
      /* 段一：stage2 的 1 天档词（到期在过去，且新词批已答完才会开门） */
      var s1w=mk({learnedAt:nn-D*3, lastResultAt:nn-D*2, nextReviewAt:nn-D, stage:2});
      var r1w=mk({learnedAt:nn, lastResultAt:nn-H*2, nextReviewAt:nn-H, stage:0});
      var order=buildSession();
      var iSeg=order.indexOf(s1w), iR1=order.indexOf(r1w);
      ok("段一排在 1 小时档之前", iSeg>=0 && iR1>=0 && iSeg<iR1, [iSeg,iR1].join("/"));
    })();

    /* ---------- 11. 提前复习排除检验词 ---------- */
    (function(){
      wipe();
      var it=mk({learnedAt:Date.now()-30*D, lastResultAt:Date.now()-30*D, nextReviewAt:Date.now()+10*D, stage:3, inspBase:3});
      settings.earlyMinH=2;
      ok("检验词不进提前复习", earlyReviewPool().indexOf(it)<0);
    })();

    /* ---------- 12. 整批计时范围：全部整批（2026-11-29 规则 5.5 / 9.5） ---------- */
    (function(){
      var tt=todayStart();
      var now=Date.now();
      var f={stage:0, learnedAt:now, inspBase:0, lastResultAt:null, nextReviewAt:now};
      ok("今日新词整批（统一按逻辑日认批）", batchKeyOf(f, tt)==="F|"+tt+"|0|1", batchKeyOf(f, tt));
      var r1={stage:0, learnedAt:tt-D, inspBase:0, lastResultAt:now, nextReviewAt:now-H};
      ok("1 小时档那轮整批", batchKeyOf(r1, tt).indexOf("B|")===0, batchKeyOf(r1, tt));
      var r5={stage:1, learnedAt:tt-D, inspBase:0, lastResultAt:now, nextReviewAt:now-H};
      ok("5 小时档那轮整批", batchKeyOf(r5, tt).indexOf("B|")===0, batchKeyOf(r5, tt));
      var ip={stage:4, learnedAt:tt-D, inspBase:4, inspStep:1, lastResultAt:now, nextReviewAt:now-H};
      ok("检验词搭轮整批", batchKeyOf(ip, tt)==="B|"+(now-H)+"|0|0", batchKeyOf(ip, tt));
      var s1={stage:3, learnedAt:tt-D, inspBase:0, lastResultAt:now, nextReviewAt:now-D};
      ok("段一整批", batchKeyOf(s1, tt).indexOf("B|")===0, batchKeyOf(s1, tt));
      var s2={stage:5, learnedAt:tt-D, inspBase:0, lastResultAt:now, nextReviewAt:now-D};
      ok("段二整批", batchKeyOf(s2, tt).indexOf("B|")===0, batchKeyOf(s2, tt));
      var s3={stage:7, learnedAt:tt-D, inspBase:0, lastResultAt:now, nextReviewAt:now-D};
      ok("段三整批", batchKeyOf(s3, tt).indexOf("B|")===0, batchKeyOf(s3, tt));
    })();
  }catch(e){
    out["异常"]=String(e&&e.stack||e);
    errs.push("异常");
  }

  Date.now=realNow9;
  cleanup();
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  return out;
})();
