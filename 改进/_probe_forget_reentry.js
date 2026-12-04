/* 回炉「立即再出现」专项探针 V2（2026-11-26）
   目的：用户说点回炉后「立马进入当日复习、第二遍又记了一遍」。
   本探针逐步记录：队列原始序列、是否含重复 id、点一张回炉后队列怎么变、
   退出会话回首页三档数字怎么变、这个词此刻判什么桶。
   只输出事实，不做断言。
   跑法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - _probe_forget_reentry.js 6000 */
(async () => {
  const R = {}, log = [];
  const wait = ms => new Promise(r => setTimeout(r, ms));
  try { hideHelpTip(); cancelTipPending(); _tipShownThisSession = true; } catch (e) {}
  saveData = function () {}; toast = function () {};

  const T = dayStartOf(Date.now()) + 9 * 3600e3;
  const realNow = Date.now; Date.now = function () { return T; };
  settings.theme = 'light'; settings.studyMode = 'word';
  settings.dailyNew = 20; settings.reviewTip = false;

  words.forEach(w => { w.learnedAt = null; w.lastResultAt = null; w.okAt = null;
    w.nextReviewAt = null; w.stage = 0; w.reviewCount = 0; w.lapseTotal = 0;
    w.lapseStreak = 0; w.archived = false; w.inspBase = 0; w.inspFail = 0; });
  ensureDailyNew();
  startSession();

  const ids0 = mQueue.map(w => String(w.id));
  const uniq0 = [...new Set(ids0)];
  R.队列长度 = ids0.length;
  R.队列唯一词数 = uniq0.length;
  R.队列有重复 = ids0.length !== uniq0.length;
  log.push("队列 " + ids0.length + " 张卡 / " + uniq0.length + " 个词，重复=" + R.队列有重复);

  const target = mQueue[0];
  R.测试词 = target ? target.word : null;
  R.测试词档 = target ? (target.stage | 0) : null;
  R.测试词在原队列出现次数 = target ? ids0.filter(x => x === String(target.id)).length : 0;

  /* 点「回炉」 */
  if (target) {
    const card = [...document.querySelectorAll('#deckArea .card')].find(c => c.dataset.id === String(target.id));
    const btn = card && card.querySelector('[data-act="forget"]');
    if (btn) { btn.click(); await wait(900); }
    R.点后_mQueue还有这个词吗 = mQueue.some(w => String(w.id) === String(target.id));
    R.点后_词状态 = {
      档: target.stage | 0,
      回炉次数: target.lapseTotal,
      距现在: Math.round((target.nextReviewAt - T) / 60e3) + "分钟",
      判桶: dueBucket(target, T, todayStart()),
      在今日新词桶: sessionGroups(T, todayStart()).g.fresh.some(w => String(w.id) === String(target.id)),
      在r1桶: sessionGroups(T, todayStart()).g.r1.some(w => String(w.id) === String(target.id))
    };
    log.push("点回炉后：队列里还在=" + R.点后_mQueue还有这个词吗
      + "，到期 +" + R.点后_词状态.距现在 + "，判桶=" + (R.点后_词状态.判桶 || "(空=还没到点)"));
  }

  /* 退出会话回首页，看三档 */
  try { exitSession(); } catch (e) { log.push("exitSession err " + e); }
  await wait(200);
  try { renderStartPanel(); } catch (e) {}
  R.首页三档 = [...document.querySelectorAll('.sp2-item .sp2-v')].map(e => e.textContent);

  /* 重新开始一场会话，看这个词会不会立刻又在队列里 */
  startSession();
  const ids1 = mQueue.map(w => String(w.id));
  R.重开会话_队列长度 = ids1.length;
  R.重开会话_含测试词 = target ? ids1.some(x => x === String(target.id)) : null;
  R.重开会话_测试词位置 = target ? ids1.indexOf(String(target.id)) : null;
  log.push("重开会话：队列 " + ids1.length + " 张，测试词在不在=" + R.重开会话_含测试词
    + (R.重开会话_含测试词 ? "（第 " + (R.重开会话_测试词位置 + 1) + " 张）" : ""));

  Date.now = realNow;
  R.日志 = log;
  return R;
})()
