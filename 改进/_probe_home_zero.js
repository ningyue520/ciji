/* 首页「全部答完」态检查：三档都是 0 时，格子条 / 三行 / 按钮是否还在、有没有溢出。
   跑法：node 改进/_shot_eval.js <html> 324 740 改进/_shot_zero.png 1 - - 改进/_probe_home_zero.js 4500 */
(async () => {
  const R = {};
  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData=function(){}; toast=function(){};
  nextReviewIn=function(){return null;}; nextReviewTs=function(){return 0;};
  keepNoticeBanner=function(){}; 
  const T=dayStartOf(Date.now())+9*3600e3;
  const realNow=Date.now; Date.now=function(){return T;};
  settings.theme='light'; settings.studyMode='word'; settings.dailyNew=20; applyTheme();
  /* 20 个词：今天答过、已到档位、下一轮还没到点 → 三档全 0 */
  words.forEach(w=>{ w.learnedAt=null; w.lastResultAt=null; w.okAt=null; w.nextReviewAt=null; w.stage=0; w.archived=false; });
  const pick=words.slice(0,20);
  pick.forEach((w,i)=>{
    w.learnedAt=T-3600e3; w.lastResultAt=T-600e3; w.okAt=T-600e3;
    w.stage=1; w.nextReviewAt=T+3600e3; w.reviewCount=1;
  });
  try{ ensureDailyNew(); }catch(e){}
  try{ renderStartPanel(); }catch(e){ R.renderErr=String(e); }
  const area=document.getElementById('deckArea');
  const rows=[...area.querySelectorAll('.sp2-item')].map(el=>({
    k:el.querySelector('.sp2-k').textContent.trim(),
    v:el.querySelector('.sp2-v').textContent.trim(),
    on:el.querySelectorAll('.sp2-cells i.on').length
  }));
  R.hero=(area.querySelector('.sp2-num')||{}).textContent;
  R.sub=(area.querySelector('.sp2-sub')||{}).textContent;
  R.rows=rows;
  R.有开始键=!!document.getElementById('spStart');
  R.有提前复习=!!document.getElementById('spEarly');
  R.页面高=area.scrollHeight;
  R.视口高=window.innerHeight;
  R.溢出=area.scrollHeight>window.innerHeight;
  R.顶栏=(document.getElementById('mhLearned')||{}).textContent+" / "+(document.getElementById('mhDaily')||{}).textContent;
  return R;
})()
