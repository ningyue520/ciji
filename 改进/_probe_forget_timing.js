/* 回炉后「什么时候再出现」诊断探针（2026-11-26）
   用户反馈：点回炉后「立马进入当日复习」，第二遍又记了一遍；
   疑问：这样之后 1 小时那次还会不会正常出现？后面逻辑有没有乱？

   本探针只读诊断，不改断言（全部输出事实），重点回答四件事：
     A. L0 新词点回炉 → stage 变没变、nextReviewAt 距今多久、dueBucket 判成什么
     B. 同批其它卡答完后，settleBatch 会不会把回炉词的到期时刻改掉
     C. 整场会话里同一个词会不会出现第二遍（重复出卡）
     D. L1/L2 回炉词到期时刻落在哪（符不符合规则 7.3 的 +5 小时 / 检验 1h→5h）
   跑法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - 改进/_probe_forget_timing.js 6000 */
(async () => {
  const R = {}, log = [];
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const fmt = ms => ms === null || ms === undefined ? String(ms)
    : (Math.abs(ms) < 3600e3 ? Math.round(ms / 60e3) + "分钟" : Math.round(ms / 3600e3 * 10) / 10 + "小时");

  try { hideHelpTip(); cancelTipPending(); _tipShownThisSession = true; } catch (e) {}
  saveData = function () {};
  toast = function () {};

  /* 固定今天 09:00，绝不跨 4 点 */
  const T = dayStartOf(Date.now()) + 9 * 3600e3;
  const realNow = Date.now; Date.now = function () { return T; };
  settings.theme = 'light'; settings.studyMode = 'word';
  settings.dailyNew = 20; settings.reviewTip = false;

  /* ---------- 场景 A：L0 新词单独点回炉 ---------- */
  words.forEach(w => { w.learnedAt = null; w.lastResultAt = null; w.okAt = null;
    w.nextReviewAt = null; w.stage = 0; w.reviewCount = 0; w.lapseTotal = 0;
    w.lapseStreak = 0; w.archived = false; });
  ensureDailyNew();

  const a = words.find(w => w.learnedAt && !w.lastResultAt);
  if (a) {
    R.A_前 = { stage: a.stage | 0, lastResult: !!a.lastResultAt, next: a.nextReviewAt };
    forgetWord(a.id);
    R.A_后 = {
      stage: a.stage | 0,
      lapseTotal: a.lapseTotal,
      next距现在: fmt(a.nextReviewAt - T),
      nextReviewAt: a.nextReviewAt,
      判桶: dueBucket(a, T, todayStart())
    };
    log.push("A: L0 新词点回炉 → stage=" + (a.stage | 0) + "，到期在 " + fmt(a.nextReviewAt - T) + " 后，判桶=" + dueBucket(a, T, todayStart()));
  }

  /* ---------- 场景 C：整场会话里会不会重复出卡 ---------- */
  words.forEach(w => { w.learnedAt = null; w.lastResultAt = null; w.okAt = null;
    w.nextReviewAt = null; w.stage = 0; w.reviewCount = 0; w.lapseTotal = 0;
    w.lapseStreak = 0; w.archived = false; });
  ensureDailyNew();
  startSession();

  const seen = {};            /* id → 出卡次数 */
  const forgetIds = [];
  const realRenderDeck = renderDeck;
  renderDeck = function () {
    const r = realRenderDeck.apply(this, arguments);
    try {
      (mQueue || []).forEach(w => {
        const k = String(w.id);
        seen[k] = (seen[k] || 0) + 1;
      });
    } catch (e) {}
    return r;
  };

  let clicks = 0, guard = 0;
  while (guard++ < 80 && !document.getElementById('rswRoot')) {
    const w = mQueue[0];
    if (!w) break;
    const card = [...document.querySelectorAll('#deckArea .card')].find(c => c.dataset.id === String(w.id));
    if (!card) break;
    const act = (clicks % 4 === 0) ? 'forget' : 'next';
    const btn = card.querySelector('[data-act="' + act + '"]');
    if (!btn) break;
    if (act === 'forget') forgetIds.push(String(w.id));
    btn.click();
    clicks++;
    await wait(320);
  }
  await wait(1200);
  renderDeck = realRenderDeck;

  const dup = Object.keys(seen).filter(k => seen[k] > 1);
  R.C_出卡统计 = { 词数: Object.keys(seen).length, 最大出卡次数: Math.max.apply(null, Object.keys(seen).map(k => seen[k]).concat([0])) };
  R.C_重复出卡的词 = dup.length;
  R.C_重复明细 = dup.slice(0, 5).map(k => {
    const w = words.find(x => String(x.id) === k) || {};
    return (w.word || k) + "×" + seen[k];
  });
  log.push("C: " + Object.keys(seen).length + " 个词出过卡，重复出卡 " + dup.length + " 个"
    + (dup.length ? "（" + R.C_重复明细.join("、") + "）" : ""));

  /* ---------- 场景 B：回炉词在整批结算后的到期时刻 ---------- */
  const lapsed = words.filter(w => (w.lapseTotal || 0) > 0 && forgetIds.indexOf(String(w.id)) >= 0);
  R.B_回炉词 = lapsed.map(w => ({
    词: w.word,
    档: w.stage | 0,
    距现在: fmt(w.nextReviewAt - T),
    时刻: new Date(w.nextReviewAt).toISOString().slice(5, 16),
    判桶: dueBucket(w, T, todayStart())
  }));
  const allAt = [...new Set(words.filter(w => w.lastResultAt && w.lastResultAt >= T - 60e3).map(w => w.nextReviewAt))];
  R.B_本批到期时刻种类 = allAt.length;
  R.B_到期时刻 = allAt.map(t => new Date(t).toISOString().slice(5, 16));
  log.push("B: 本批 " + allAt.length + " 个到期时刻 → " + R.B_到期时刻.join(" | "));

  /* ---------- 场景 D：L1 / L2 回炉该落在哪 ---------- */
  R.D = {};
  [1, 2].forEach(st => {
    const w = words[0];
    w.stage = st; w.lastResultAt = T - 3600e3; w.learnedAt = T - 86400e3;
    w.nextReviewAt = T - 60e3; w.lapseTotal = 0; w.archived = false;
    forgetWord(w.id);
    R.D["L" + st + "_回炉后"] = { 档: w.stage | 0, 距现在: fmt(w.nextReviewAt - T), 判桶: dueBucket(w, T, todayStart()) };
    log.push("D: L" + st + " 回炉 → stage=" + (w.stage | 0) + "，到期在 " + fmt(w.nextReviewAt - T) + " 后");
  });

  Date.now = realNow;
  R.日志 = log;
  return R;
})()
