/* 9 档规则「逐条落地」验收探针（2026-11-08 复核）
   专测第一轮 45 项调度探针没覆盖到的 6 组条文边界：
     A 规则 2.3 凌晨 0~4 点不发放新词（且不许重复发）
     B 规则 2.2 到期时刻一律用 04:00 比大小，不用日期标签 00:00
     C 规则 4.1/4.2/4.4 首页三档是统计口径，执行队列是另一套账
     D 规则 11.3 遗留内部顺序：检验态在前，其余按档位低到高
     E 规则 9.2/9.3 欠补偿的词跨 4 点仍走补偿路径，不被当普通漏做
     F 规则 2.5 N>20 剩余的归零词顺延明天，今天不许提前出现
   只改内存里的合成词，不动真实词库；写盘与重绘桩掉；最后还原 Date.now。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 740 x.png 1 - - _probe_9audit.js 3000
*/
(function(){
  var out={}, errs=[], H=3600e3, D=86400e3;
  var realNow=Date.now, realToday=todayStart;
  var t0=dayStartOf(realNow());           /* 逻辑日 00:00 */
  var now=t0+10*H;                        /* 该逻辑日 10:00 */
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    renderAllViews=function(){}; updateMobileHeader=function(){}; bumpStat=function(){};
  }catch(e){ errs.push("桩函数安装失败"); }

  var made=[];
  function mk(o){
    var w={id:"_au_"+(made.length+1), bookIds:["cet6"], word:"audit"+made.length, phonetic:"",
      meanings:[{pos:"n.",text:"核查"}], freq:1, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, l1Miss:0, lapseTotal:0,
      archived:false, createdAt:now, learnedAt:null, lastResultAt:null};
    for(var k in o) w[k]=o[k];
    words.push(w); made.push(w); return w;
  }
  function isP(w){ return String(w.id).indexOf("_au_")===0; }
  function wipe(){
    words.forEach(function(w){
      if(isP(w)) w.archived=true;
      else { w.learnedAt=null; w.lastResultAt=null; w.nextReviewAt=null; w.stage=0; w.okAt=null; w.archived=false; }
    });
  }
  function issued(){ return words.filter(function(w){return !w.archived && w.learnedAt;}).length; }

  try{
    /* ---------- A · 规则 2.3 ---------- */
    wipe();
    Date.now=function(){ return t0+D+2*H; };   /* 次日凌晨 02:00，按 4 点分界仍算这个逻辑日 */
    var before=issued();
    ensureDailyNew(); var n1=issued()-before;
    ensureDailyNew(); var n2=issued()-before;
    ok("A 凌晨 2 点不发新词", n1===0, n1);
    ok("A 凌晨 2 点重复打开也不发", n2===0, n2);
    Date.now=realNow;

    /* ---------- B · 规则 2.2 ---------- */
    wipe();
    var b1=mk({learnedAt:t0-3*D, lastResultAt:t0-3*D, nextReviewAt:t0+2*H, stage:3});
    var b2=mk({learnedAt:t0-3*D, lastResultAt:t0-3*D, nextReviewAt:t0+6*H, stage:3});
    ok("B 到期 02:00（属前一逻辑日）判遗留", dueBucket(b1,now,t0)==="carry", dueBucket(b1,now,t0));
    ok("B 到期 06:00（属今天）判到期复习", dueBucket(b2,now,t0)==="review", dueBucket(b2,now,t0));
    ok("B L1 漏做判据也用 04:00", (function(){
      var r=mk({learnedAt:t0-2*D, lastResultAt:t0-2*D, nextReviewAt:t0+2*H, stage:0, l1Miss:0});
      settings.resetDay=""; rolloverL1Reset(t0);
      return r.learnedAt===t0;   /* 02:00 到期、跨 4 点没做 → 应归零成今日新词 */
    })(), "未归零");

    /* ---------- C · 规则 4.1 / 4.2 / 4.4 ---------- */
    wipe();
    for(var i=0;i<20;i++){
      mk({learnedAt:t0+5*H+i*1000, lastResultAt:(i<12? t0+5*H+i*1000 : null),
          nextReviewAt:(i<12? t0+50*D : t0+5*H+i*1000), stage:(i<12?2:0),
          okAt:(i<12?t0+5*H+i*1000:null)});
    }
    var g=sessionGroups(now,t0).g;
    ok("C 执行队列 fresh = 8（还没答的）", g.fresh.length===8, g.fresh.length);
    /* 真渲染一次首页，读三档行显示的数字 */
    var area=document.getElementById("deckArea");
    if(area){
      Date.now=function(){ return now; };
      todayStart=function(){ return t0; };
      renderStartPanel();
      var shown={};
      area.querySelectorAll(".sp2-item.tap").forEach(function(el){
        shown[el.dataset.tk]=parseInt((el.querySelector(".sp2-v")||{}).textContent||"0",10);
      });
      ok("C 首页「今日新词」= 20（含已答）", shown["new"]===20, JSON.stringify(shown));
      todayStart=realToday; Date.now=realNow;
    }

    /* ---------- D · 规则 11.3 ---------- */
    wipe();
    mk({learnedAt:t0-9*D, lastResultAt:t0-9*D, nextReviewAt:t0-8*D, stage:7});
    mk({learnedAt:t0-9*D, lastResultAt:t0-9*D, nextReviewAt:t0-7*D, stage:1});
    mk({learnedAt:t0-9*D, lastResultAt:t0-9*D, nextReviewAt:t0-6*D, stage:5, inspBase:5});
    var seq=sessionGroups(now,t0).g.carry.map(function(w){return (w.inspBase?"I":"N")+(w.stage|0);}).join(",");
    ok("D 遗留顺序 = 检验态 → 低档 → 高档", seq==="I5,N1,N7", seq);

    /* ---------- E · 规则 9.2 / 9.3 ---------- */
    wipe();
    var e=mk({learnedAt:t0-3*D, lastResultAt:t0-D+6*H, nextReviewAt:t0-D+4*H, stage:2, okAt:t0-D+6*H});
    var ge=sessionGroups(now,t0).g;
    ok("E 跨天欠补偿词仍在 r5，不进普通遗留", ge.r5.indexOf(e)>=0 && ge.carry.indexOf(e)<0,
       ["carry","fresh","r1","seg1","r5","seg2","seg3"].filter(function(k){return ge[k].indexOf(e)>=0;}).join(","));
    ok("E 欠补偿词不参与整批结算", batchKeyOf(e,t0)==="", batchKeyOf(e,t0));
    var normal=mk({learnedAt:t0-3*D, lastResultAt:t0-2*D+6*H, nextReviewAt:t0-D+4*H, stage:2});
    ok("E 正常 L3 不会被误认成欠补偿", !isL2Comp(normal), "误判");

    /* ---------- F · 规则 2.5 ---------- */
    wipe();
    var f=mk({learnedAt:t0+D, lastResultAt:null, nextReviewAt:null, stage:0});
    ok("F 顺延明天的归零词今天不出现", dueBucket(f,now,t0)==="", dueBucket(f,now,t0));
    Date.now=function(){ return t0+D+10*H; };
    ok("F 到了明天它正常出现", dueBucket(f,t0+D+10*H,t0+D)==="new", dueBucket(f,t0+D+10*H,t0+D));
  }catch(err){ out["异常"]=String(err&&err.stack||err); errs.push("异常"); }

  Date.now=realNow; todayStart=realToday;
  settings.resetDay="";
  words=words.filter(function(w){ return !isP(w); });
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  return out;
})();
