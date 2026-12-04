/* 卡面展开释义的橙字密度检查（v9.4 改成每词性最多标 3 个重要义项）
   跑法：node 改进/_shot_eval.js <html> 324 740 _shot_card.png 1 - - 改进/_shot_v94_card.js 6000 */
(async () => {
  const R={}, wait=ms=>new Promise(r=>setTimeout(r,ms));
  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData=function(){}; toast=function(){}; voiceWarn=function(){};
  const T=dayStartOf(Date.now())+9*3600e3;
  Date.now=function(){ return T; };
  settings.theme="light"; settings.studyMode="word"; settings.dailyNew=20; settings.reviewTip=false;
  try{ applyTheme(); }catch(e){}
  words.forEach(w=>{ w.learnedAt=null; w.lastResultAt=null; w.okAt=null; w.nextReviewAt=null;
    w.stage=0; w.reviewCount=0; w.lapseTotal=0; w.archived=false; });
  try{ ensureDailyNew(); }catch(e){ R.ensureErr=String(e); }
  startSession();
  await wait(600);
  const cards=[...document.querySelectorAll("#deckArea .card")];
  R.卡片数=cards.length;
  const c0=cards[0];
  if(c0){
    const w=findWord(c0.dataset.id);
    R.第一个词=w?w.word:"?";
    try{ revealMean(c0, w); }catch(e){ R.revealErr=String(e); }
    await wait(500);
    const keys=[...c0.querySelectorAll(".mean .key")].map(k=>k.textContent);
    R.第一张橙字=keys;
    R.第一张义项=[...c0.querySelectorAll(".mean .sense")].map(s=>s.textContent);
    const m=c0.querySelector(".mean");
    R.释义框高=m?Math.round(m.getBoundingClientRect().height):0;
    R.视口高=innerHeight;
    R.溢出=m? (m.scrollHeight>m.clientHeight+2):null;
  }
  if(cards[1]){
    const w1=findWord(cards[1].dataset.id);
    try{ revealMean(cards[1], w1); }catch(e){}
    await wait(400);
    R.第二张橙字=[...cards[1].querySelectorAll(".mean .key")].map(k=>k.textContent);
  }
  await wait(300);
  return R;
})();
