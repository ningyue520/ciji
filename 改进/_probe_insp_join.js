/* 验证「检验第 1 步到底搭不搭当天那一轮」
   2026-11-30 用户质疑：L2 回炉显示「1 小时后进检验第 1 步」，是不是多开了一档。
   2026-12-01 规则 v1.6 改成三步：第 1 步固定在**第二天第 1 场**（规则 9.2-1），
   不再搭当天任何一轮 —— 搭轮的是第 2 步（1 小时轮）和第 3 步（5 小时轮）。
   所以这里改判「不管今天轮到哪一步，第 1 步一律明天 04:00」：
     A 今天有 1 小时轮还没过 → 仍是明天 04:00（不搭轮）
     B 今天压根没有新词/没有轮 → 仍是明天 04:00
     C 今天这一轮已经过完 → 明天 04:00
   跑法：cd 改进 && node _shot_eval.js "<主程序>" 360 740 x.png 1 - - _probe_insp_join.js 5000 */
(function () {
  var out = {}, errs = [];
  function ok(n, c, d) { out[n] = c ? true : (d === undefined ? 'FAIL' : String(d)); if (!c) errs.push(n); }
  var H = 3600e3, D = 86400e3;
  var realNow = Date.now, realWords = words, realSettings = JSON.stringify(settings);
  var T = 0, seq = 0;

  try {
    saveData = function () {}; toast = function () {}; renderAll = function () {}; renderDeck = function () {};
    renderStartPanel = function () {}; renderAllViews = function () {}; updateMobileHeader = function () {};
    syncUndoBtns = function () {}; bumpStat = function () {}; pushUndo = function () {};
  } catch (e) { errs.push('桩函数:' + e.message); }

  function mk(o) {
    var w = { id: '_pj_' + (++seq), bookIds: ['cet6'], word: 'pj' + seq, phonetic: '',
      meanings: [{ pos: 'n.', text: '探针' }], freq: seq, mark: 0, stage: 0, nextReviewAt: null, reviewCount: 1,
      lapseStreak: 0, okAt: T, lapseStage: 0, relearnOk: 0, inspBase: 0, inspFail: 0, inspStep: 0,
      l1Miss: 0, lapseTotal: 0, archived: false, createdAt: T - 30 * D, learnedAt: T - 30 * D, lastResultAt: T - 30 * D };
    for (var k in o) w[k] = o[k];
    return w;
  }

  try {
    T = dayStartOf(realNow()) + 15 * H;
    Date.now = function () { return T; };
    var t0 = dayStartOf(T);

    /* ---------- A. 今天有 20 个新词已答完，1 小时轮到点还剩 20 分钟 ---------- */
    var anchor = T + 20 * 60e3;                       /* 批到期时刻 */
    var fresh = [];
    for (var i = 0; i < 20; i++) fresh.push(mk({ stage: 0, learnedAt: t0, lastResultAt: anchor - H, nextReviewAt: anchor, okAt: anchor - H }));
    var a = mk({ stage: 1, learnedAt: T - 6 * D, lastResultAt: T - 30 * H, nextReviewAt: T, okAt: T - 30 * H });
    words = fresh.concat([a]);
    forgetWord(a.id);
    syncInspSchedule();
    ok('A 有轮未过：第 1 步仍是明天 04:00，不搭今天这一轮（规则 9.2-1）',
      Math.abs(a.nextReviewAt - dueDayAt(T, 1)) < 1000,
      ((a.nextReviewAt - T) / 60e3).toFixed(0) + ' 分钟后');

    /* ---------- B. 今天一个新词都没有 ---------- */
    var b = mk({ stage: 1, learnedAt: T - 6 * D, lastResultAt: T - 30 * H, nextReviewAt: T, okAt: T - 30 * H });
    words = [b];
    forgetWord(b.id);
    syncInspSchedule();
    ok('B 没有轮：第 1 步仍是明天 04:00（规则 9.2-1）',
      Math.abs(b.nextReviewAt - dueDayAt(T, 1)) < 1000,
      ((b.nextReviewAt - T) / H).toFixed(2) + 'h');

    /* ---------- C. 今天这一轮已经过完（新词都升到 stage1 了） ---------- */
    var done = [];
    for (var j = 0; j < 20; j++) done.push(mk({ stage: 1, learnedAt: t0, lastResultAt: T - 2 * H, nextReviewAt: T - H, okAt: T - 2 * H }));
    var c = mk({ stage: 1, learnedAt: T - 6 * D, lastResultAt: T - 30 * H, nextReviewAt: T, okAt: T - 30 * H });
    words = done.concat([c]);
    forgetWord(c.id);
    syncInspSchedule();
    ok('C 轮已过：顺延明天 04:00（规则 9.2.2）', Math.abs(c.nextReviewAt - dueDayAt(T, 1)) < 1000 && isDayCut(c.nextReviewAt), new Date(c.nextReviewAt).toLocaleString());
  } catch (e) { out._err = e.message + ' @ ' + e.stack; }

  Date.now = realNow;
  try { words = realWords; } catch (e) {}
  try { var o = JSON.parse(realSettings); Object.keys(settings).forEach(function (k) { delete settings[k]; }); Object.keys(o).forEach(function (k) { settings[k] = o[k]; }); } catch (e) {}
  out._errs = errs;
  return out;
})();
