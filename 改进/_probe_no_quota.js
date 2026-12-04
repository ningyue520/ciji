/* 2026-11-17 删除「复习额度」验收探针
   验证：①设置页无额度控件 ②首页「到期复习」无（限N）字样
        ③buildSession 不再裁积压老账（全放） ④提前复习按整池走、不受额度截断
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_no_quota.js 4500
   只改内存合成词，写盘/toast/倒计时换空操作，最后还原。 */
(async function(){
  var out={}, errs=[], H=3600e3;
  function ok(name,cond,detail){ out[name]=cond?true:("FAIL:"+(detail===undefined?"":detail)); if(!cond) errs.push(name); }
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var realInStudy=inStudy, realBuild=buildSession, T=0, seq=0;
  function mk(o){
    var w={id:"_pnq_"+(++seq), bookIds:["cet6"], word:"pnq"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseTotal:0, lastResultAt:null, markAt:null,
      archived:false, createdAt:T, learnedAt:null};
    for(var k in o) w[k]=o[k];
    return w;
  }
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    inStudy=function(){ return true; };
    nextReviewIn=function(){ return null; }; nextReviewTs=function(){ return 0; };
    bumpStat=function(){};
    T=dayStartOf(realNow())+9*H;               /* 09:00 */
    Date.now=function(){ return T; };

    /* ① 设置页渲染后不应有任何额度控件/字样 */
    if(typeof renderSettings==='function') renderSettings();
    var hasFold=!!document.getElementById('foldQuota');
    var hasToggle=!!document.getElementById('quotaToggle');
    var setText=document.body.innerText || '';   /* 只看可见文本，排除 script 注释 */
    ok("设置页无 foldQuota 节点", !hasFold);
    ok("设置页无 quotaToggle 节点", !hasToggle);
    ok("设置页可见文本无「复习额度」字样", setText.indexOf('复习额度')<0);

    /* settings 里即使残留旧 reviewQuota 字段也不能影响行为 */
    settings.reviewQuota={on:true,n:1};

    /* ② 首页三行：造 8 个到期老词，看「到期复习」不显示（限1） */
    var ws=[];
    for(var j=0;j<8;j++) ws.push(mk({learnedAt:T-48*H, okAt:T-48*H, nextReviewAt:T-3*H,
      lastResultAt:T-48*H, stage:2, reviewCount:2}));
    words=ws;
    renderStartPanel();
    var reviewRow=document.querySelector('.sp2-item[data-tk="review"]');
    var rowTxt=reviewRow?reviewRow.textContent:'';
    ok("首页「到期复习」无（限N）字样", rowTxt.indexOf('限')<0, rowTxt);

    /* ③ buildSession：开额度(on:true,n:1)也照样把 8 个积压全放，不裁到 1 */
    var q=buildSession();
    var inQ=q.filter(function(w){return w.id && w.id.indexOf('_pnq_')===0;}).length;
    ok("buildSession 不裁积压（8 个全进，不是 1 个）", inQ===8, inQ+" / 队列"+q.length);

    /* ④ 提前复习：造 6 个「没到点但超过门槛」的词，额度 n=1 也不截断，整池 6 个进会话 */
    var pool=[];
    for(var k=0;k<6;k++) pool.push(mk({learnedAt:T-6*H, okAt:T-6*H, nextReviewAt:T+2*H,
      lastResultAt:T-6*H, stage:1}));
    words=pool;
    var early=earlyReviewPool();
    ok("提前复习池=6", early.length===6, early.length);
    startEarlySession();
    ok("提前复习会话整池进（6 个，不受 n=1 截断）", mQueue.length===6, mQueue.length);

    ok("提前复习函数仍在", typeof earlyReviewPool==='function' && typeof startEarlySession==='function' && typeof phEarlyPool==='function');
  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }
  finally{
    Date.now=realNow; words=realWords; inStudy=realInStudy; buildSession=realBuild;
    try{ settings=JSON.parse(realSettings); }catch(e){}
    out["结论"]=errs.length?("失败 "+errs.length+" 项："+errs.join(" / ")):"全部通过";
    out.ALL_PASS=!errs.length; out.bad=errs;
    console.log("注入结果 "+JSON.stringify(out));
    return out;
  }
})();
