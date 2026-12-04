/* 2026-11-11 新口径验收探针：回炉跟批走 + 整批计时 + 取消检验
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 740 x.png 1 - - _probe_batch_v2.js 4500
   只改内存里的合成词，不碰真实词库；写盘与重绘全换空操作；最后把 Date.now / words 还原。 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var T=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderStartPanel=function(){}; renderAllViews=function(){}; updateMobileHeader=function(){};
    syncUndoBtns=function(){}; bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  var made=[], seq=0;
  function mk(o){
    var w={id:"_pv2_"+(++seq), bookIds:["cet6"], word:"pv2"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:T, learnedAt:null, lastResultAt:null};
    for(var k in o) w[k]=o[k];
    made.push(w); return w;
  }
  function sameAt(arr){
    var v=arr.map(function(w){return w.nextReviewAt;});
    return Math.max.apply(null,v)-Math.min.apply(null,v);
  }
  /* 模拟会话里逐张作答：每张之间隔 3 分钟；act 为 true 表示这一张点「回炉」 */
  function runBatch(arr, acts){
    mSessionActive=true;
    mQueue=arr.slice();
    mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
    arr.forEach(function(w,i){
      T+=3*60*1000;
      if(acts && acts[i]) forgetWord(w.id); else knowWord(w.id);
      var j=mQueue.findIndex(function(x){return String(x.id)===String(w.id);});
      if(j>=0) mQueue.splice(j,1);
      settleBatch(w.id);
    });
    mSessionActive=false;
  }

  try{
    var baseToday=dayStartOf(realNow());
    T=baseToday+9*H;                       /* 当天 09:00，整场模拟不跨凌晨 4 点 */
    Date.now=function(){ return T; };

    /* ---------- A. 九档阶梯、间隔表、分界都没动 ---------- */
    ok("间隔表仍是 8 段", typeof INTERVALS!=="undefined" && INTERVALS.length===8, INTERVALS&&INTERVALS.length);
    ok("MAX_STAGE 仍是 7（L8）", MAX_STAGE===7);
    ok("4 点分界没变", DAY_CUT_HOUR===4 && typeof dayCutAt==="function");
    ok("L0→1h / L1→5h", INTERVALS[0]===H && INTERVALS[1]===5*H);
    ok("1 天档走目标日 04:00", isDayCut(nextAtFor(2,T)));

    /* ---------- B. 20 个新词陆续答完，整批共用一个到期时刻 ---------- */
    var fresh=[];
    for(var i=0;i<20;i++) fresh.push(mk({learnedAt:T, nextReviewAt:T}));
    words=fresh.slice();
    runBatch(fresh);
    var lastT=T;
    ok("新词批 20 词到期时刻完全一致", sameAt(fresh)===0, "散差 "+sameAt(fresh)+"ms");
    ok("到期 = 最后一张答完 +1 小时", Math.abs(fresh[0].nextReviewAt-lastT-H)<1000,
       ((fresh[0].nextReviewAt-lastT)/H).toFixed(3)+"h");
    ok("新词首轮答对不升档", fresh.every(function(w){return (w.stage|0)===0;}));
    ok("批号账本结算后清空", mKeyOf.size===0, "残留 "+mKeyOf.size);

    /* ---------- C. 1 小时那轮：混着 3 个回炉，整批仍一起 5 小时后回来 ---------- */
    var at1=fresh[0].nextReviewAt;
    T=at1;
    fresh.forEach(function(w){ w.nextReviewAt=at1; });
    var acts=[]; for(var k=0;k<20;k++) acts.push(k===2||k===7||k===15);
    var okAtBefore=fresh[2].okAt;
    runBatch(fresh, acts);
    var lastT2=T;
    ok("混回炉：20 词到期时刻仍完全一致", sameAt(fresh)===0, "散差 "+sameAt(fresh)+"ms");
    ok("混回炉：到期 = 最后一张 +5 小时", Math.abs(fresh[0].nextReviewAt-lastT2-5*H)<1000,
       ((fresh[0].nextReviewAt-lastT2)/H).toFixed(3)+"h");
    ok("没有任何词被单独排 1 小时", sameAt(fresh)===0 && Math.abs(fresh[2].nextReviewAt-lastT2-H)>1000);
    ok("L1 回炉 = 当认识升 L2（stage1）", [2,7,15].every(function(i){return (fresh[i].stage|0)===1;}));
    ok("回炉 3 个词 lapseTotal 各 +1", [2,7,15].every(function(i){return fresh[i].lapseTotal===1;}));
    ok("回炉不写 okAt（不算今天完成）", fresh[2].okAt===okAtBefore);
    ok("回炉不写 mark（收藏分离）", fresh[2].mark===0);
    ok("L1 回炉不进检验", (fresh[2].inspBase|0)===0);
    ok("答对的 17 个词升到 stage1", fresh.filter(function(w,i){return !acts[i];}).every(function(w){return (w.stage|0)===1;}));
    ok("回炉词和答对词拿到同一个到期时刻", fresh[2].nextReviewAt===fresh[0].nextReviewAt);

    /* ---------- D. 5 小时那轮：整批落到目标日 04:00，不回落 1h/5h ---------- */
    var at2=fresh[0].nextReviewAt;
    T=at2 + 5*H - 20*3*60*1000;           /* 留出 20×3 分钟的作答时间 */
    fresh.forEach(function(w){ w.nextReviewAt=at2; });
    runBatch(fresh);
    ok("5 小时轮整批到期一致", sameAt(fresh)===0, "散差 "+sameAt(fresh)+"ms");
    ok("5 小时轮到期是某个 04:00（1 天档）", isDayCut(fresh[0].nextReviewAt), String(fresh[0].nextReviewAt));
    ok("5 小时轮不再产生任何 1h/5h 时刻", fresh.every(function(w){return isDayCut(w.nextReviewAt);}));

    /* ---------- E. 高档位回炉：进检验、档位不动、等排轮（规则 9.1 / 9.5） ---------- */
    var hi=mk({learnedAt:T-30*D, lastResultAt:T-30*D, stage:5, nextReviewAt:T, okAt:T-30*D});
    words=[hi];
    mSessionActive=false;
    forgetWord(hi.id);
    ok("高档回炉档位不变", (hi.stage|0)===5, "stage="+hi.stage);
    ok("高档回炉进检验", (hi.inspBase|0)===5, "inspBase="+hi.inspBase);
    /* 2026-12-01 规则 v1.5 改三步：进检验的第 1 步固定排「明天 04:00」，不再等排轮 */
    ok("高档回炉第 1 步排明天 04:00", isDayCut(hi.nextReviewAt) && Math.round((dayStartOf(hi.nextReviewAt)-todayStart())/D)===1, hi.nextReviewAt?("隔"+Math.round((dayStartOf(hi.nextReviewAt)-todayStart())/D)+"天"):"null");
    ok("高档回炉第 1 步=第 1 场那步", (hi.inspStep|0)===0, hi.inspStep);
    ok("高档回炉 okAt 不变", hi.okAt===T-30*D);
    ok("高档回炉 lapseTotal +1", hi.lapseTotal===1);
    /* 连按三次：第 1 次进检验（等第 1 步）；第 2 次第 1 步答错 → 第 2 步；
       第 3 次第 2 步答错 → 第 3 步。前两步都不记失败（规则 v1.5 三步）。档位始终不动。 */
    forgetWord(hi.id); forgetWord(hi.id);
    ok("连按三次回炉档位仍不动", (hi.stage|0)===5);
    ok("连按三次回炉次数 = 3", hi.lapseTotal===3);
    ok("连按三次：失败一次都没记（前两步不算失败）", (hi.inspFail|0)===0, hi.inspFail);
    ok("连按三次：走到第 3 步（等第 3 场）", (hi.inspStep|0)===2,
       "step="+hi.inspStep+" at="+hi.nextReviewAt);

    /* ---------- F. 老存档里的检验字段：新规则下按检验处理 ---------- */
    var old=mk({learnedAt:T-30*D, lastResultAt:T-30*D, stage:4, nextReviewAt:T,
                inspBase:6, inspFail:1});
    words=[old];
    var gr=sessionGroups(T, todayStart(), null, [old]).g;
    ok("老存档 inspBase 残留：按检验第 1 步进第 1 场", gr.insp1.length===1 && gr.r1.length===0 && gr.r5.length===0,
       "insp1="+gr.insp1.length+" r1="+gr.r1.length+" r5="+gr.r5.length);
    ok("检验词不进段二/段三", gr.seg2.length===0 && gr.seg3.length===0,
       "seg2="+gr.seg2.length+" seg3="+gr.seg3.length);

    /* ---------- G. 昨天剩的新词超过 20：只做前 20，其余顺延明天 ---------- */
    var t0=todayStart(), tNext=t0+D;
    var leftovers=[];
    for(var q=0;q<25;q++) leftovers.push(mk({learnedAt:t0-D, nextReviewAt:t0-D, stage:0}));
    words=leftovers.slice();
    settings.dailyNew=20; settings.resetDay="";
    ensureDailyNew();
    var stillToday=leftovers.filter(function(w){return w.learnedAt<t0 && !w.lastResultAt;}).length;
    var pushed=leftovers.filter(function(w){return w.learnedAt===tNext;}).length;
    ok("昨天剩 25 个只留 20 个在今天", stillToday===20, "今天="+stillToday);
    ok("多出的 5 个顺延到明天（没丢）", pushed===5, "顺延="+pushed);
    ok("顺延词今天不出现", leftovers.filter(function(w){return w.learnedAt===tNext;})
       .every(function(w){return dueBucket(w,T,t0)==="";}));
    ok("词总数一个没少", words.length===25, "len="+words.length);

    /* ---------- H. 一天只有一轮 1 小时、一轮 5 小时 ---------- */
    /* B 段统一 +1h、C 段统一 +5h、D 段统一 04:00：三批各一个唯一到期时刻 */
    var f2=[]; for(var z=0;z<6;z++) f2.push(mk({learnedAt:T, nextReviewAt:T}));
    words=f2.slice();
    T=baseToday+9*H;
    runBatch(f2);
    var uniq1={}; f2.forEach(function(w){uniq1[w.nextReviewAt]=1;});
    ok("新词批只有 1 个到期时刻", Object.keys(uniq1).length===1, Object.keys(uniq1).length);
    var a3=f2[0].nextReviewAt; T=a3; f2.forEach(function(w){w.nextReviewAt=a3;});
    runBatch(f2);
    var uniq2={}; f2.forEach(function(w){uniq2[w.nextReviewAt]=1;});
    ok("1 小时轮只有 1 个到期时刻", Object.keys(uniq2).length===1, Object.keys(uniq2).length);

  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }

  /* 还原全局，避免污染同页后续逻辑 */
  Date.now=realNow; words=realWords;
  try{ settings=JSON.parse(realSettings); }catch(e){}
  mSessionActive=false; mQueue=[]; mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  out.ALL_PASS=errs.length===0;
  out.bad=errs;
  return out;
})();
