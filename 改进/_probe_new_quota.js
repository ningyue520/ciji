/* 新词名额验收探针（2026-11-20 按规则 2.5 / 3.1 A / 4.2 改期望）
   规则：每天新词池 20 个；昨天没答完的新词先顶名额，剩下才补新的；
   记掉一个占名额的，当天不松名额、不再补新词。
   与旧口径（102 表 B4）的唯一差别：这批「昨天没答完的新词」只算**今日新词**，
   不再同时算进「昨日遗留」—— 所以遗留栏是 0，今日新词栏是 20。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_new_quota.js 6000
   只改内存里的合成词，写盘/toast/倒计时全换空操作，最后还原。 */
(function(){
  var out={}, errs=[], H=3600e3;
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var realInStudy=inStudy, T=0, seq=0;
  function mk(o){
    var w={id:"_pnq_"+(++seq), bookIds:["cet6"], word:"pnq"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseTotal:0, lastResultAt:null, markAt:null,
      archived:false, createdAt:T, learnedAt:null};
    for(var k in o) w[k]=o[k];
    return w;
  }
  function num(kind){ var e=document.querySelector('.sp2-item[data-tk="'+kind+'"] .sp2-v'); return e?+e.textContent.trim():0; }
  function heroNum(){ var e=document.querySelector('.sp2-num'); return e?+e.textContent.trim():-1; }
  function cellsOn(){ var e=document.querySelector('.sp2-cells'); return e?e.querySelectorAll('i.on').length:-1; }
  function liveN(){ return words.filter(function(w){return !w.archived;}).length; }

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    inStudy=function(){ return true; };
    nextReviewIn=function(){ return null; }; nextReviewTs=function(){ return 0; };
    bumpStat=function(){};
    T=dayStartOf(realNow())+9*H;               /* 09:00，稳稳在 4 点之后 */
    Date.now=function(){ return T; };
    settings.dailyNew=20; settings.studyMode="word"; settings.dailyQuota={d:"",used:0};
    var t0=dayStartOf(T), tPrev=t0-3*H;

    /* 10 个昨天发的、一次都没答的（占名额），20 个今天还没发的。
       每个词的 learnedAt 错开一点，纯粹是让数据更像真实发放。 */
    var ws=[];
    for(var i=0;i<10;i++) ws.push(mk({learnedAt:tPrev-i*60e3, nextReviewAt:tPrev-i*60e3}));
    for(var j=0;j<20;j++) ws.push(mk({}));
    words=ws;

    renderStartPanel();                         /* 里面会真跑 ensureDailyNew */
    var issued=words.filter(function(w){return w.learnedAt && w.learnedAt>=t0 && w.learnedAt<=T;}).length;
    var g1=sessionGroups(T,t0,null,planAllWords()).g;
    ok("遗留先顶名额：今天只补发 10 个", issued===10, issued+" / carry="+g1.carry.length+" fresh="+g1.fresh.length);
    ok("名额记下 baseM=10", settings.dailyQuota.baseM===10, JSON.stringify(settings.dailyQuota));
    ok("只补发 10 个，待学池还剩 10 个没动", words.filter(function(w){return !w.learnedAt;}).length===10,
       words.filter(function(w){return !w.learnedAt;}).length);
    ok("首页·今日新词 = 新发 10 + 占名额遗留 10 = 20", num("new")===20, num("new"));
    ok("首页·昨日遗留 = 0（昨天没答的新词只算今日新词）", num("carry")===0, num("carry"));
    ok("首页·大字去重后仍是 20（不是 30）", heroNum()===20, heroNum());
    ok("首页·刚开始满格 20", cellsOn()===20, cellsOn());
    ok("点进今日新词的名单也是 20 条", poolByKind("new",T,t0,words).length===20, poolByKind("new",T,t0,words).length);

    /* 记掉 3 个占名额的遗留：不该补发新词 */
    var before=words.filter(function(w){return !w.learnedAt;}).length;   /* 待学池里还没发出去的有几个 */
    for(var k=0;k<3;k++){
      var w=ws[k];
      w.lastResultAt=T; w.okAt=T; w.nextReviewAt=T+5*H; w.stage=1;
    }
    renderStartPanel();
    var g2=sessionGroups(T,t0,null,planAllWords()).g;
    var afterPool=words.filter(function(w){return !w.learnedAt;}).length;
    ok("答掉 3 个遗留后不再补发新词", afterPool===before, before+"→"+afterPool);
    ok("baseM 没有被答题改掉（仍 10）", settings.dailyQuota.baseM===10, settings.dailyQuota.baseM);
    ok("首页·今日新词跟着一起减到 17", num("new")===17, num("new"));
    ok("首页·昨日遗留仍是 0（这批词不进遗留栏）", num("carry")===0, num("carry")+" / g.carry="+g2.carry.length);
    ok("首页·大字 17（去重，不是 24）", heroNum()===17, heroNum());
    ok("首页·格子剩 17 格", cellsOn()===17, cellsOn());
    ok("今日新词名单与新词栏同数（17）", poolByKind("new",T,t0,words).length===num("new"),
       poolByKind("new",T,t0,words).length+" vs "+num("new"));

    /* 同一逻辑日内再算一次，也不能补 */
    ensureDailyNew();
    ok("同一天反复算都不补发", words.filter(function(w){return !w.learnedAt;}).length===before,
       words.filter(function(w){return !w.learnedAt;}).length);

    /* 换到第二天：名额重新按当时的遗留算 */
    T=t0+24*H+9*H;
    Date.now=function(){ return T; };
    renderStartPanel();
    /* 第二天：7 个老遗留 + 昨天发了没答的 10 个，全算占名额 = 17 */
    ok("第二天 baseM 按当时遗留重算（7 老遗留 + 昨天没答的 10 个）", settings.dailyQuota.baseM===17,
       settings.dailyQuota.baseM);

  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }
  Date.now=realNow; words=realWords; inStudy=realInStudy;
  try{ settings=JSON.parse(realSettings); }catch(e){}
  out["结论"]=errs.length?("失败 "+errs.length+" 项："+errs.join(" / ")):"全部通过";
  out.ALL_PASS=!errs.length; out.bad=errs;
  console.log("注入结果 "+JSON.stringify(out));
  return out;
})();
