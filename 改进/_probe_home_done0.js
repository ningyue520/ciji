/* 探针：把今天发放的新词全部标成「已答对」，造出 total=0 的首页（只改内存，不写存档）。
   作为表达式直接执行：末尾返回一段字符串，_shot_eval 会把它打印成「注入结果」。 */
(function(){
  try{
    const t0 = todayStart();
    const now = Date.now();
    let n = 0;
    words.forEach(w=>{
      if(w.archived) return;
      if(w.learnedAt && w.learnedAt>=t0 && !w.okAt){
        w.okAt = now-60000;
        w.lastResultAt = now-60000;
        w.nextReviewAt = now + 3*3600*1000;   /* 推到未来，别立刻变成「到期复习」 */
        n++;
      }
    });
    const after = words.filter(w=>dueBucket(w,Date.now(),t0)!=="").length;
    renderStartPanel();
    const heroTxt = (document.querySelector(".sp2-num")||{}).textContent||"?";
    const unitTxt = (document.querySelector(".sp2-unit")||{}).textContent||"?";
    const rows = document.querySelectorAll(".sp2-item.tap").length;
    return "marked="+n+" remaining="+after+" hero="+heroTxt+" unit="+unitTxt+" rows="+rows;
  }catch(e){ return "ERR "+e.message; }
})()
