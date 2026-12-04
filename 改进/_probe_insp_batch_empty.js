/* 2026-11-30 用户质疑：「这是常规的有新词的情况，都出错了」
   场景：今天的新词批已经过完 1 小时档、正处在 5 小时档（第 3 场），
        在这时点其中一个词的回炉。
   期望（规则 9.2.2）：今天这一轮已经过了 → 顺延明天 04:00。
   怀疑：newBatchState 把检验词排除出 batch，若这一批只剩它，batch 变空 → 误判「今天没有轮」→ 自己 +1 小时。
   跑法：cd 改进 && node _shot_eval.js "<主程序>" 360 740 x.png 1 - - _probe_insp_batch_empty.js 5000 */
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
    var w = { id: '_pk_' + (++seq), bookIds: ['cet6'], word: 'pk' + seq, phonetic: '',
      meanings: [{ pos: 'n.', text: '探针' }], freq: seq, mark: 0, stage: 0, nextReviewAt: null, reviewCount: 1,
      lapseStreak: 0, okAt: T, lapseStage: 0, relearnOk: 0, inspBase: 0, inspFail: 0, inspStep: 0,
      l1Miss: 0, lapseTotal: 0, archived: false, createdAt: T - 30 * D, learnedAt: T - 30 * D, lastResultAt: T - 30 * D };
    for (var k in o) w[k] = o[k];
    return w;
  }

  function batchWords(n, t0) {
    /* 今天发的 n 个新词，1 小时档已过完（stage=1），现在 5 小时档到点 */
    var a = [];
    for (var i = 0; i < n; i++) {
      a.push(mk({ stage: 1, learnedAt: t0, lastResultAt: T - 2 * H, nextReviewAt: T, okAt: T - 2 * H }));
    }
    return a;
  }

  try {
    T = dayStartOf(realNow()) + 15 * H;
    Date.now = function () { return T; };
    var t0 = dayStartOf(T);
    var tomorrow = dueDayAt(T, 1);

    /* ---------- A. 常规：今天 20 个新词，回炉其中一个 ---------- */
    var arrA = batchWords(20, t0);
    words = arrA;
    var a = arrA[3];
    forgetWord(a.id);
    syncInspSchedule();
    ok('A 20 词批 + 回炉其中一个 → 明天 04:00（规则 9.2.2）',
      Math.abs(a.nextReviewAt - tomorrow) < 1000,
      a.nextReviewAt === tomorrow ? '明天04:00' : ((a.nextReviewAt - T) / H).toFixed(2) + 'h 后');

    /* ---------- B. 这批只有 1 个词（配额小 / 今天只剩 1 个） ---------- */
    var arrB = batchWords(1, t0);
    words = arrB;
    var b = arrB[0];
    forgetWord(b.id);
    syncInspSchedule();
    ok('B 1 词批 + 回炉它自己 → 明天 04:00（同上，不该因为只剩它就算「没轮」）',
      Math.abs(b.nextReviewAt - tomorrow) < 1000,
      b.nextReviewAt === tomorrow ? '明天04:00' : ((b.nextReviewAt - T) / H).toFixed(2) + 'h 后');

    /* ---------- C. 今天有批但还没到 1 小时轮（正常第 2 场前） ---------- */
    /* 2026-12-01 规则 v1.6：第 1 步固定在明天第 1 场，不搭当天任何一轮（规则 9.2-1）。
       原来这里期望「搭 30 分钟后那一轮」是两步检验时的老口径，已改。 */
    var arrC = [];
    for (var i = 0; i < 20; i++) arrC.push(mk({ stage: 0, learnedAt: t0, lastResultAt: T - 30 * 60e3, nextReviewAt: T + 30 * 60e3, okAt: T - 30 * 60e3 }));
    words = arrC;
    var c = mk({ stage: 1, learnedAt: T - 6 * D, lastResultAt: T - 30 * H, nextReviewAt: T, okAt: T - 30 * H });
    words = arrC.concat([c]);
    forgetWord(c.id);
    syncInspSchedule();
    ok('C 批还没到点 → 第 1 步仍是明天 04:00，不多开一轮',
      Math.abs(c.nextReviewAt - tomorrow) < 1000,
      ((c.nextReviewAt - T) / 60e3).toFixed(0) + ' 分钟后');

    /* ---------- D. 今天真的一个新词都没有 ---------- */
    var d = mk({ stage: 1, learnedAt: T - 6 * D, lastResultAt: T - 30 * H, nextReviewAt: T, okAt: T - 30 * H });
    words = [d];
    forgetWord(d.id);
    syncInspSchedule();
    ok('D 真的没有新词 → 第 1 步仍是明天 04:00（规则 9.2-1）',
      Math.abs(d.nextReviewAt - tomorrow) < 1000,
      ((d.nextReviewAt - T) / H).toFixed(2) + 'h 后');
  } catch (e) { out._err = e.message + ' @ ' + e.stack; }

  Date.now = realNow;
  try { words = realWords; } catch (e) {}
  try { var o = JSON.parse(realSettings); Object.keys(settings).forEach(function (k) { delete settings[k]; }); Object.keys(o).forEach(function (k) { settings[k] = o[k]; }); } catch (e) {}
  out._errs = errs;
  return out;
})();
