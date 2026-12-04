/* 整场会话端到端探针（2026-11-12 审查用）
   模拟真实点击：20 个新词里每 5 个点一次「回炉」，其余点「认识」，
   一路点到结算页出现，检查：
     ① 结算页真的出来了（rsw-k）
     ② 盖章动画类 is-stamping 加上了；庆祝音/盖章音各响一次，且顺序不重叠
     ③ 首页三档数字与队列一致（同一份 sessionGroups）
     ④ 整批计时：20 个词答完后共用同一个到期时刻（回炉词也一样）
     ⑤ 今天记过的词 = 20 个（认识+回炉都算）
   跑法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - 改进/_probe_session_flow.js 4500 */
(async () => {
  const R = {}, ok = [], bad = [];
  const chk = (n, c, e) => { (c ? ok : bad).push(n + (e === undefined ? "" : " → " + e)); };
  const wait = ms => new Promise(r => setTimeout(r, ms));

  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData = function(){};
  const toasts = []; toast = function(t){ toasts.push(String(t)); };
  nextReviewIn = function(){ return null; }; nextReviewTs = function(){ return 0; };

  /* 固定时间：今天 09:00，避免跨 4 点 */
  const T = dayStartOf(Date.now()) + 9*3600e3;
  const realNow = Date.now; Date.now = function(){ return T; };
  settings.theme = 'light'; settings.studyMode = 'word'; settings.dailyNew = 20; settings.reviewTip = false;
  settings.sfxVol = 100; applyTheme();

  /* 音效打点：别真发声 */
  let doneN = 0, stampN = 0, stampAt = 0, doneAt = 0, doneRenders = 0;
  const realStamp = sfxStamp, realDeckDone = renderDeckDone;
  /* 庆祝音不替换（它自带「每会话只响一次」的闸），只在第一次渲染结算页时打点 */
  sfxStamp = function(){ stampN++; stampAt = performance.now(); };
  renderDeckDone = function(a, n){
    doneRenders++;
    if(doneRenders === 1){ doneAt = performance.now(); doneN += 1; }
    return realDeckDone(a, n);
  };

  words.forEach(w => { w.learnedAt = null; w.lastResultAt = null; w.okAt = null;
    w.nextReviewAt = null; w.stage = 0; w.reviewCount = 0; w.lapseTotal = 0; w.archived = false; });
  try{ ensureDailyNew(); }catch(e){ R.ensureErr = String(e); }

  startSession();
  R.队列初始 = mQueue.length;

  let clicks = 0, guard = 0;
  while(guard++ < 60 && !document.getElementById('rswRoot')){
    const w = mQueue[0];
    if(!w) break;
    const card = [...document.querySelectorAll('#deckArea .card')].find(c => c.dataset.id === String(w.id));
    if(!card) break;
    const act = (clicks % 5 === 0) ? 'forget' : 'next';
    const btn = card.querySelector('[data-act="' + act + '"]');
    if(!btn) break;
    btn.click();
    clicks++;
    await wait(320);
  }
  /* 盖章音排在 1.0s，等够时间再核对（1.6s） */
  await wait(1600);

  const root = document.getElementById('rswRoot');
  chk("① 结算页出现", !!root, root ? root.className : "无");
  chk("② 本次真的答过（justFinished）", !!(root && root.classList.contains('rsw-k')));
  chk("② 盖章动画类已加", !!(root && root.classList.contains('is-stamping')));
  R.结算页渲染次数 = doneRenders;
  chk("② 庆祝音有防重播闸（sfxDonePlayed=true）", sfxDonePlayed === true, String(sfxDonePlayed));
  chk("② 盖章音只响一次（渲染两次也不会双响）", stampN === 1, stampN);
  R.音效间隔ms = Math.round(stampAt - doneAt);
  chk("② 盖章音排在庆祝音之后（≥900ms）", (stampAt - doneAt) >= 900, Math.round(stampAt - doneAt));

  /* 整批：20 个词到期时刻应当只有一个值 */
  const picked = words.filter(w => w.lastResultAt && w.lastResultAt >= T - 60e3);
  const times = [...new Set(picked.map(w => w.nextReviewAt))];
  R.本次词数 = picked.length;
  R.到期时刻种类 = times.length;
  R.到期时刻 = times.map(t => new Date(t).toISOString().slice(0,16));
  chk("④ 20 个词共用同一个到期时刻", picked.length === 20 && times.length === 1, picked.length + " 词 / " + times.length + " 个时刻");

  /* 回炉的 4 个词档位不升 */
  const lapsed = picked.filter(w => (w.lapseTotal || 0) > 0);
  R.回炉词数 = lapsed.length;
  chk("④ 回炉词档位仍是 0", lapsed.every(w => (w.stage | 0) === 0), lapsed.map(w => w.stage).join(","));
  chk("④ 回炉词不写 okAt", lapsed.every(w => !w.okAt), lapsed.filter(w => w.okAt).length);

  /* 首页三档与队列一致：先回首页面板再读（结算页上没有这三行）。
     2026-11-12 起：某档为 0 就不画那一行；「今日新词」＝今天名额里还剩几个
     （含昨天发的没答的），所以期望值要按这个口径算，不能拿 g.fresh 直接比。 */
  try{ renderStartPanel(); }catch(e){ R.homeErr = String(e); }
  const t0v = todayStart();
  const g = sessionGroups(Date.now(), t0v).g;
  const backv = planAllWords().filter(w => !w.archived && w.learnedAt && w.learnedAt < t0v && !w.lastResultAt).length;
  const rowVals = [...document.querySelectorAll('.sp2-item .sp2-v')].map(e => +e.textContent);
  R.三档 = { carry: g.carry.length, fresh: g.fresh.length,
    review: g.r1.length + g.seg1.length + g.r5.length + g.seg2.length + g.seg3.length };
  const expVals = [];
  if (R.三档.carry) expVals.push(R.三档.carry);
  if (R.三档.fresh + backv) expVals.push(R.三档.fresh + backv);
  if (R.三档.review) expVals.push(R.三档.review);
  chk("③ 首页三档数字 = 队列数（0 的那档不画）", JSON.stringify(rowVals) === JSON.stringify(expVals),
      JSON.stringify(rowVals) + " vs " + JSON.stringify(expVals));

  /* 今天记过的词 */
  const doneList = poolByKind("done", Date.now(), todayStart());
  R.今天记过 = doneList.length;
  chk("⑤ 今天记过 = 20（认识+回炉都算）", doneList.length === 20, doneList.length);

  /* 首页那行不再是「约 1 分钟」 */
  R.副标题 = (document.querySelector('.sp2-sub') || {}).textContent;

  sfxStamp = realStamp; renderDeckDone = realDeckDone; Date.now = realNow;
  R.通过 = ok.length; R.失败 = bad.length; R.明细通过 = ok; R.明细失败 = bad;
  R.toast = toasts.slice(0, 6);
  return R;
})()
