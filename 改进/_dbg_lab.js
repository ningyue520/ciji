/* 词记 · 调试实验室（2026-11-30）
   ------------------------------------------------------------------
   给用户自己点：一条一条按「认识 / 回炉」，当场看到这个词变成什么、去哪儿。
   点完按「复制报告」，把文本发给 AI 核验。

   三条铁律：
   1) 绝不写真实存档：saveData 置空、ensureDailyNew 置空，每跑一条都把 settings 还原。
   2) 期望值从 `唯一规则/规则_现行版.md` 抄，不照实现反写。
   3) 只比三项（档位 / 到期 / 检验状态），其余照实记录。不一致才标「≠」，不假装通过。

   三类卡（2026-12-01 按规则 v1.6 三步检验重写判卷标准）：
   · 单词卡 17：一个词 + 认识/回炉 → 变成什么
   · 判定卡 14：一个词，自动判定它现在该落哪个队列（跨 4 点归零也在这里）
   · 整批卡 13：一次跑一组词，验整批计时、门控、场边界、检验搭轮、首页分数
*/
(function () {
  'use strict';
  if (window.__DBG_LAB_LOADED) return;
  window.__DBG_LAB_LOADED = true;

  /* ================= 0. 存档隔离 ================= */
  var REAL_WORDS = words;
  var SETTINGS_SNAP = {};
  try { SETTINGS_SNAP = JSON.parse(JSON.stringify(settings)); } catch (e) { SETTINGS_SNAP = {}; }
  var _saveData = saveData;
  var _flushSave = (typeof flushSave === 'function') ? flushSave : null;
  var _ensureDailyNew = ensureDailyNew;
  var _ensurePhDaily = (typeof ensurePhDaily === 'function') ? ensurePhDaily : null;
  var _toast = (typeof toast === 'function') ? toast : null;

  /* 两条写档通道都要掐：
     saveData  → 改内存 + 排 600ms 定时器
     flushSave → 真写 localStorage，切后台（visibilitychange）和关页面（pagehide）都会调它
     只掐第一条的话，调试台开着时切个后台就会把调试状态写进真实存档。 */
  try { saveData = function () {}; } catch (e) {}
  if (_flushSave) { try { flushSave = function () {}; } catch (e) {} }
  try { ensureDailyNew = function () { return 0; }; } catch (e) {}
  if (_ensurePhDaily) { try { ensurePhDaily = function () { return 0; }; } catch (e) {} }
  var toastLog = [];
  try { toast = function (m) { toastLog.push(String(m)); }; } catch (e) {}

  function restoreSettings() {
    try {
      Object.keys(settings).forEach(function (k) { delete settings[k]; });
      Object.keys(SETTINGS_SNAP).forEach(function (k) {
        var v = SETTINGS_SNAP[k];
        try { settings[k] = JSON.parse(JSON.stringify(v)); } catch (e) { settings[k] = v; }
      });
    } catch (e) {}
  }

  /* ================= 1. 时间 ================= */
  var H = 3600e3, D = 86400e3;
  var BASE = (function () {
    var d = new Date();
    if (d.getHours() < 4) d.setDate(d.getDate() - 1);
    d.setHours(15, 0, 0, 0);          /* 统一从「今天 15:00」看，三种来源都能摆出来 */
    return d.getTime();
  })();
  var __T = BASE;
  Date.now = function () { return __T; };
  var T0 = dayStartOf(BASE);
  var CUT = dayCutAt(T0);

  /* ================= 2. 造词与读状态 ================= */
  var SEQ = 0;
  function mk(o) {
    SEQ++;
    var w = {
      id: '_dl' + SEQ, bookIds: ['dbg'], word: '调试词' + SEQ, phonetic: '',
      meanings: [{ pos: 'n.', text: '调试用' }], freq: 0, mark: 0,
      stage: 0, nextReviewAt: null, reviewCount: 0, lapseStreak: 0, okAt: null,
      lapseStage: 0, relearnOk: 0, inspBase: 0, inspFail: 0, inspStep: 0,
      l1Miss: 0, lapseTotal: 0, archived: false, createdAt: BASE - 40 * D,
      learnedAt: BASE - 40 * D, lastResultAt: null, markAt: 0
    };
    if (o) Object.keys(o).forEach(function (k) { w[k] = o[k]; });
    return w;
  }

  /* 档位显示口径：stage0 且没答过 = L0；答过一次的 stage0 = L1（代码 stage = L-1） */
  function lvOf(w) {
    var s = w.stage | 0;
    if (s === 0 && !w.lastResultAt) return 'L0';
    return 'L' + (s + 1);
  }
  function inspOf(w) {
    if (!((w.inspBase | 0) > 0)) return '—';
    var st = w.inspStep | 0;
    var s = '检验' + (st + 1) + '步';
    var f = w.inspFail | 0;
    return s + (f ? '·失败' + f : '');
  }
  function dueOf(ts) {
    if (ts === null || ts === undefined) return '未排轮';
    var d = new Date(ts);
    if (d.getHours() === 4 && d.getMinutes() === 0) {
      var dd = Math.round((dayStartOf(ts) - T0) / D);
      if (dd === 0) return '今天04:00';
      if (dd === 1) return '明天04:00';
      return dd + '天后04:00';
    }
    var dm = Math.round((ts - BASE) / 60000);
    if (dm <= 0) return '已到点';
    if (Math.abs(dm - 60) <= 2) return '+1小时';
    if (Math.abs(dm - 300) <= 4) return '+5小时';
    if (dm < 150) return '+' + dm + '分钟';
    return '+' + Math.round(dm / 6) / 10 + '小时';
  }

  var WHERE_CN = {
    fresh: '今日新词', r1: '1小时档', r5: '5小时档',
    seg1: '段一', seg2: '段二', seg3: '段三', carry: '昨日遗留'
  };
  function whereOf(w) {
    var out = '';
    try {
      var st = newBatchState(__T, T0, [w]);
      var g = sessionGroups(__T, T0, st, [w]).g;
      ['fresh', 'r1', 'r5', 'seg1', 'seg2', 'seg3', 'carry'].forEach(function (k) {
        if (g[k] && g[k].length) out = WHERE_CN[k];
      });
      if (!out) {
        if (w.nextReviewAt === null || w.nextReviewAt === undefined) out = '未排轮';
        else if (w.nextReviewAt > __T) out = '未到点';
        else out = '不显示';
      }
    } catch (e) { out = '读不到（' + e.message + '）'; }
    return out;
  }
  function snap(w) {
    return {
      lv: lvOf(w), due: dueOf(w.nextReviewAt), insp: inspOf(w),
      where: whereOf(w),
      okAt: !!w.okAt, lapse: w.lapseTotal | 0, l1: w.l1Miss | 0,
      learnedToday: w.learnedAt === T0,
      lastNull: !w.lastResultAt
    };
  }

  /* ================= 3. 跑一条 ================= */
  function resetEnv() {
    restoreSettings();
    __T = BASE;
    toastLog = [];
    try { mSessionActive = false; } catch (e) {}
    try { mQueue = []; mCursor = 0; } catch (e) {}
    try { mKeyOf = new Map(); } catch (e) {}
    try { mBatchBase = new Map(); } catch (e) {}
    try { mNoSettle = new Set(); } catch (e) {}
    try { mForget = {}; } catch (e) {}
    try { mServed = new Set(); } catch (e) {}
    try { settings.resetDay = ''; } catch (e) {}
  }

  /* kind: know | forget | judge | rollover */
  function runOne(init, kind) {
    resetEnv();
    var w = mk(typeof init === 'function' ? init() : init);
    words = [w];
    var err = '';
    try {
      if (kind === 'know' || kind === 'forget') {
        var oldNR = (typeof mobileNoRender !== 'undefined') ? mobileNoRender : false;
        try { mobileNoRender = true; } catch (e) {}
        try {
          if (kind === 'know') knowWord(w.id); else forgetWord(w.id);
        } finally {
          try { mobileNoRender = oldNR; } catch (e) {}
        }
        /* 真实 App 里首页渲染会兜底排轮（renderStartPanel → syncInspSchedule），这里照做 */
        try { renderStartPanel(); } catch (e2) { err = '首页渲染报错：' + e2.message; }
      } else if (kind === 'rollover') {
        try { rolloverL1Reset(T0); } catch (e3) { err = '归零判定报错：' + e3.message; }
        try { renderStartPanel(); } catch (e4) {}
      } else {
        try { renderStartPanel(); } catch (e5) { err = '首页渲染报错：' + e5.message; }
      }
    } catch (e) { err = String((e && e.message) || e); }
    var s = snap(w);
    s.err = err;
    s.toast = toastLog.slice();
    return { w: w, s: s };
  }

  /* ================= 4. 用例：单词卡 ================= */
  /* 期望三项：lv 档位 / due 到期 / insp 检验状态。抄自规则 v1.0 第 2、9 章。 */

  function newToday() { return { stage: 0, learnedAt: T0, lastResultAt: null, nextReviewAt: T0 }; }
  function newYester() { return { stage: 0, learnedAt: T0 - D, lastResultAt: null, nextReviewAt: T0 - D }; }
  function newRolled() { return { stage: 0, learnedAt: T0, lastResultAt: null, nextReviewAt: null, l1Miss: 1, lapseTotal: 1 }; }
  function r1Due() { return { stage: 0, learnedAt: T0, lastResultAt: BASE - H, nextReviewAt: BASE }; }
  function r5Due() { return { stage: 1, learnedAt: T0, lastResultAt: BASE - 5 * H, nextReviewAt: BASE }; }
  function dueStage(st, days) { return { stage: st, learnedAt: BASE - days * D, lastResultAt: BASE - days * D, nextReviewAt: BASE }; }
  function insp1h() { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 2 * H, nextReviewAt: BASE, inspBase: 2, inspStep: 0, inspFail: 0 }; }
  function insp2nd(f) { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 5 * H, nextReviewAt: BASE, inspBase: 2, inspStep: 1, inspFail: f | 0 }; }
  function insp3rd(f) { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 5 * H, nextReviewAt: BASE, inspBase: 2, inspStep: 2, inspFail: f | 0 }; }
  function inspL8F1() { return { stage: 7, learnedAt: BASE - 90 * D, lastResultAt: BASE - 5 * H, nextReviewAt: BASE, inspBase: 7, inspStep: 2, inspFail: 1 }; }
  function carryR5() { return { stage: 1, learnedAt: BASE - 6 * D, lastResultAt: BASE - 30 * H, nextReviewAt: CUT - 6 * H }; }

  var CARDS = [
    {
      id: 1, label: '今日新词', init: newToday,
      initTxt: 'L0 · 今天发的、一次没答过',
      know: { lv: 'L1', due: '+1小时', insp: '—' },
      forget: { lv: 'L1', due: '+1小时', insp: '—' },
      note: '规则 9.1：L0 回炉跟认识一样升一档，不检验'
    },
    {
      id: 2, label: '昨天剩的新词', init: newYester,
      initTxt: 'L0 · 昨天发了没答完，今天占名额',
      know: { lv: 'L1', due: '+1小时', insp: '—' },
      forget: { lv: 'L1', due: '+1小时', insp: '—' },
      note: '规则 2.5：没答过的新词永远算今日新词，结果应与第 1 条完全一样'
    },
    {
      id: 3, label: '归零退回的新词', init: newRolled,
      initTxt: 'L0 · 1 小时档整日没做，退回来重学',
      know: { lv: 'L1', due: '+1小时', insp: '—' },
      forget: { lv: 'L1', due: '+1小时', insp: '—' },
      note: '与第 1、2 条结果应当一模一样（三种来源一批）'
    },
    {
      id: 4, label: '1 小时档', init: r1Due,
      initTxt: 'L1 · 今天答过一次，1 小时已到点',
      know: { lv: 'L2', due: '+5小时', insp: '—' },
      forget: { lv: 'L2', due: '+5小时', insp: '—' },
      note: '规则 9.1：L1 回炉也升一档——回炉不等于原地不动'
    },
    {
      id: 5, label: '5 小时档', init: r5Due,
      initTxt: 'L2 · 今天这批的 1 小时档已经过完，5 小时已到点',
      know: { lv: 'L3', due: '明天04:00', insp: '—' },
      forget: { lv: 'L2', due: '明天04:00', insp: '检验1步' },
      note: 'L2 起回炉进检验、档位不动。今天这一轮已经过完 → 检验第 1 步顺延明天 04:00（规则 9.2.2），不是自己再排一小时'
    },
    {
      id: 6, label: '段一 · 1 天档', init: function () { return dueStage(2, 3); },
      initTxt: 'L3 · 到期到了（今天没有别的新词）',
      know: { lv: 'L4', due: '2天后04:00', insp: '—' },
      forget: { lv: 'L3', due: '明天04:00', insp: '检验1步' },
      note: 'L2~L8 回炉一律进检验第 1 步，固定第二天第 1 场（规则 9.2-1），档位先不动'
    },
    {
      id: 7, label: '段一 · 2 天档', init: function () { return dueStage(3, 4); },
      initTxt: 'L4 · 到期到了（今天没有别的新词）',
      know: { lv: 'L5', due: '6天后04:00', insp: '—' },
      forget: { lv: 'L4', due: '明天04:00', insp: '检验1步' },
      note: '同上：档位不动，第 1 步明天第 1 场'
    },
    {
      id: 8, label: '段二 · 6 天档', init: function () { return dueStage(4, 7); },
      initTxt: 'L5 · 到期到了（今天没有别的新词）',
      know: { lv: 'L6', due: '14天后04:00', insp: '—' },
      forget: { lv: 'L5', due: '明天04:00', insp: '检验1步' },
      note: ''
    },
    {
      id: 9, label: '段二 · 14 天档', init: function () { return dueStage(5, 15); },
      initTxt: 'L6 · 到期到了（今天没有别的新词）',
      know: { lv: 'L7', due: '30天后04:00', insp: '—' },
      forget: { lv: 'L6', due: '明天04:00', insp: '检验1步' },
      note: ''
    },
    {
      id: 10, label: '段三 · 30 天档', init: function () { return dueStage(6, 31); },
      initTxt: 'L7 · 到期到了（今天没有别的新词）',
      know: { lv: 'L8', due: '60天后04:00', insp: '—' },
      forget: { lv: 'L7', due: '明天04:00', insp: '检验1步' },
      note: ''
    },
    {
      id: 11, label: '段三 · 60 天档', init: function () { return dueStage(7, 61); },
      initTxt: 'L8 · 到期到了（今天没有别的新词；最高档不毕业）',
      know: { lv: 'L8', due: '60天后04:00', insp: '—' },
      forget: { lv: 'L8', due: '明天04:00', insp: '检验1步' },
      note: '规则 2：L8 不毕业，认识仍 L8、60 天循环；回炉照样进检验'
    },
    {
      id: 12, label: '检验 · 第 1 步', init: insp1h,
      initTxt: 'L3 检验中 · 正等第 1 步（第二天第 1 场）',
      know: { lv: 'L3', due: '+1小时', insp: '检验2步' },
      forget: { lv: 'L3', due: '+1小时', insp: '检验2步' },
      note: '规则 9.2-4：第 1 步答错不算失败、不降档，跟答对一样推进；今天没轮可搭 → 第 2 步自己 +1 小时（9.5）'
    },
    {
      id: 13, label: '检验 · 第 2 步', init: function () { return insp2nd(0); },
      initTxt: 'L3 检验中 · 正等第 2 步（1 小时轮那一场）',
      know: { lv: 'L3', due: '+5小时', insp: '检验3步' },
      forget: { lv: 'L3', due: '+5小时', insp: '检验3步' },
      note: '第 2 步答错同样不算失败；今天没 5 小时轮可搭 → 第 3 步自己 +5 小时（规则 9.2-3）'
    },
    {
      id: 14, label: '检验 · 第 3 步（还没失败过）', init: function () { return insp3rd(0); },
      initTxt: 'L3 检验中 · 正等第 3 步，失败 0 次',
      know: { lv: 'L4', due: '2天后04:00', insp: '—' },
      forget: { lv: 'L3', due: '明天04:00', insp: '检验1步·失败1' },
      note: '规则 9.2-5/6：第 3 步答对直接升一档；答错记一次失败，明天从第 1 步重走'
    },
    {
      id: 15, label: '检验 · 第 3 步（已失败 1 次）', init: function () { return insp3rd(1); },
      initTxt: 'L3 检验中 · 正等第 3 步，失败 1 次',
      know: { lv: 'L4', due: '2天后04:00', insp: '—' },
      forget: { lv: 'L2', due: '+5小时', insp: '—' },
      note: '规则 9.6：连续两次检验失败 → 降一档（L3→L2），失败计数清零、检验结束'
    },
    {
      id: 16, label: '检验 · L8 的第 3 步（已失败 1 次）', init: inspL8F1,
      initTxt: 'L8 检验中 · 正等第 3 步，失败 1 次',
      know: { lv: 'L8', due: '60天后04:00', insp: '—' },
      forget: { lv: 'L7', due: '30天后04:00', insp: '—' },
      note: '规则 15：L8 没有例外，答对仍 L8（60 天循环），连续两次失败照样降 L7'
    },
    {
      id: 17, label: '昨日遗留 · 5 小时档漏做', init: carryR5,
      initTxt: 'L2 · 昨天该做 5 小时档没做，今天补',
      know: { lv: 'L3', due: '今天04:00', insp: '—' },
      forget: { lv: 'L2', due: '明天04:00', insp: '检验1步' },
      note: '规则 11：补做记昨天完成，到期压到今天 04:00 → 今天在 5 小时档那一轮再补一遍'
    }
  ];

  /* ================= 5. 用例：判定卡（自动跑） ================= */
  function rolloverR1() { return { stage: 0, learnedAt: T0 - D, lastResultAt: BASE - 30 * H, nextReviewAt: CUT - 6 * H }; }
  function rolloverToday() { return { stage: 0, learnedAt: T0 + 2 * H, lastResultAt: BASE - 2 * H, nextReviewAt: CUT - 1 * H }; }
  function waitingR1() { return { stage: 0, learnedAt: T0, lastResultAt: BASE - H, nextReviewAt: BASE + 2 * H }; }
  function l2Old() { return { stage: 1, learnedAt: BASE - 10 * D, lastResultAt: BASE - 30 * H, nextReviewAt: CUT - 6 * H }; }
  function inspCross() { return { stage: 2, learnedAt: BASE - 5 * D, lastResultAt: BASE - 26 * H, nextReviewAt: CUT - 6 * H, inspBase: 2, inspStep: 1, inspFail: 1 }; }
  function inspTomorrow() { return { stage: 2, learnedAt: BASE - 5 * D, lastResultAt: BASE - 3 * H, nextReviewAt: dueDayAt(BASE, 1), inspBase: 2, inspStep: 0, inspFail: 0 }; }

  var JUDGES = [
    { id: 'J1', label: '今日新词', init: newToday, initTxt: 'L0 · 今天发、没答过', exp: '今日新词', kind: 'judge' },
    { id: 'J2', label: '昨天剩的新词', init: newYester, initTxt: 'L0 · 昨天发、没答过', exp: '今日新词', kind: 'judge' },
    { id: 'J3', label: '1 小时档到点', init: r1Due, initTxt: 'L1 · 已到点', exp: '1小时档', kind: 'judge' },
    { id: 'J4', label: '5 小时档到点', init: r5Due, initTxt: 'L2 · 已到点', exp: '5小时档', kind: 'judge' },
    { id: 'J5', label: '段一 1 天档到点', init: function () { return dueStage(2, 3); }, initTxt: 'L3 · 已到点', exp: '段一', kind: 'judge' },
    { id: 'J6', label: '段二 6 天档到点', init: function () { return dueStage(4, 7); }, initTxt: 'L5 · 已到点', exp: '段二', kind: 'judge' },
    { id: 'J7', label: '段三 30 天档到点', init: function () { return dueStage(6, 31); }, initTxt: 'L7 · 已到点', exp: '段三', kind: 'judge' },
    { id: 'J8', label: '5 小时档整日没做', init: carryR5, initTxt: 'L2 · 到期在昨天', exp: '昨日遗留', kind: 'judge' },
    { id: 'J9', label: 'L5 整日没做', init: function () { return { stage: 4, learnedAt: BASE - 20 * D, lastResultAt: BASE - 30 * H, nextReviewAt: CUT - 6 * H }; }, initTxt: 'L5 · 到期在昨天', exp: '昨日遗留', kind: 'judge' },
    { id: 'J10', label: '1 小时档跨 4 点没做', init: rolloverR1, initTxt: 'L1 · 昨天答过，到期昨天；今天一直没做', exp: '今日新词', kind: 'rollover', check: 'rolled' },
    { id: 'J11', label: '1 小时档还没到点', init: waitingR1, initTxt: 'L1 · 到期还有 2 小时', exp: '未到点', kind: 'judge' },
    { id: 'J12', label: 'L2 跨 4 点没做', init: l2Old, initTxt: 'L2 · 到期昨天（已过 1 小时档）', exp: '昨日遗留', kind: 'rollover', check: 'notRolled' },
    { id: 'J13', label: '检验词跨 4 点', init: inspCross, initTxt: 'L3 检验中 · 第一天 1 小时做过了，5 小时没做跨 4 点', exp: '昨日遗留', kind: 'rollover', check: 'inspReset' },
    { id: 'J14', label: '检验词排到明天', init: inspTomorrow, initTxt: 'L3 检验中 · 第 1 步排在明天 04:00', exp: '未到点', kind: 'judge' }
  ];

  /* ================= 6. 用例：整批卡 ================= */
  function many(n, f) { var out = []; for (var i = 0; i < n; i++) out.push(mk(f())); return out; }
  /* newBatchState 只返回 s1/s2/s3，不返回「过了几个」——这里自己数，判据跟它内部一致 */
  function doneL1Of(st) {
    return (st.batch || []).filter(function (w) { return w.lastResultAt && (w.stage | 0) >= 1; }).length;
  }

  var BATCHES = [
    {
      id: 'A', label: '20 个新词混三种来源，全部答完',
      desc: '8 个归零 + 5 个昨天剩 + 7 个今天新发 → 依次点认识',
      exp: '20 个词的到期时刻完全一致，且 = 最后一张答完 +1 小时',
      run: function () {
        resetEnv();
        var arr = many(8, function () { return { stage: 0, learnedAt: T0, lastResultAt: null, nextReviewAt: null, l1Miss: 1, lapseTotal: 1 }; })
          .concat(many(5, function () { return { stage: 0, learnedAt: T0 - D, lastResultAt: null, nextReviewAt: T0 - D }; }))
          .concat(many(7, function () { return { stage: 0, learnedAt: T0, lastResultAt: null, nextReviewAt: T0 }; }));
        words = arr;
        try { mSessionActive = true; mQueue = arr.slice(); mKeyOf = new Map(); mBatchBase = new Map(); } catch (e) {}
        try { mobileNoRender = true; } catch (e) {}
        arr.forEach(function (w) { knowWord(w.id); });
        try { mobileNoRender = false; } catch (e) {}
        try { mQueue = []; settleBatch(arr[arr.length - 1].id); } catch (e) {}
        var dues = arr.map(function (w) { return w.nextReviewAt; });
        var uniq = {};
        dues.forEach(function (x) { uniq[String(x)] = 1; });
        var keys = Object.keys(uniq);
        var want = BASE + H, okAll = keys.length === 1;
        var first = dues[0];
        var hit = okAll && Math.abs(first - want) < 2000;
        return {
          main: okAll ? ('20 个全部一致：' + dueOf(first)) : ('分成 ' + keys.length + ' 种：' + keys.map(function (k) { return dueOf(Number(k)); }).join(' / ')),
          facts: ['应等于「答完 +1 小时」= ' + dueOf(want), hit ? '✓ 一致' : '≠ 不等于']
        };
      }
    },
    {
      id: 'B', label: '新词没答完 + 段一有词',
      desc: '5 个今天的新词没答 + 10 个段一已到点',
      exp: '段一关门（等待中）；点开始只装这 5 个新词，不装段一',
      run: function () {
        resetEnv();
        var nw = many(5, function () { return { stage: 0, learnedAt: T0, lastResultAt: null, nextReviewAt: T0 }; });
        var sg = many(10, function () { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 3 * D, nextReviewAt: BASE }; });
        words = nw.concat(sg);
        var st = newBatchState(__T, T0, words);
        var sess = buildSession();
        return {
          main: '段一' + (st.s1 ? '开着' : '关着（等待中）') + '；一场装了 ' + sess.length + ' 个',
          facts: ['装的里面段一有 ' + sess.filter(function (w) { return (w.stage | 0) >= 2; }).length + ' 个',
            st.s1 ? '≠ 段一不该在这时开门' : '✓ 符合']
        };
      }
    },
    {
      id: 'C', label: '新词答完 + 段一有词',
      desc: '5 个新词都答过了 + 10 个段一已到点',
      exp: '段一开门；点开始装这 10 个段一',
      run: function () {
        resetEnv();
        var nw = many(5, function () { return { stage: 1, learnedAt: T0, lastResultAt: BASE - 2 * H, nextReviewAt: BASE + 4 * H }; });
        var sg = many(10, function () { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 3 * D, nextReviewAt: BASE }; });
        words = nw.concat(sg);
        var st = newBatchState(__T, T0, words);
        var sess = buildSession();
        var got = sess.filter(function (w) { return (w.stage | 0) >= 2; }).length;
        return {
          main: '段一' + (st.s1 ? '开着' : '关着') + '；一场装了 ' + sess.length + ' 个，其中段一 ' + got + ' 个',
          facts: [(st.s1 && got === 10) ? '✓ 符合' : '≠ 不符（应开门并装 10 个）']
        };
      }
    },
    {
      id: 'D', label: '1 小时档只答了 1 个',
      desc: '20 个新词里只过完 1 个，其余 19 个还在 1 小时档',
      exp: '段二仍然关门（规则 4.2：整轮做完才开）',
      run: function () {
        resetEnv();
        var arr = many(19, function () { return { stage: 0, learnedAt: T0, lastResultAt: BASE - H, nextReviewAt: BASE + 2 * H }; });
        arr.push(mk({ stage: 1, learnedAt: T0, lastResultAt: BASE - 1 * H, nextReviewAt: BASE + 4 * H }));
        words = arr;
        var st = newBatchState(__T, T0, words);
        return {
          main: '段二' + (st.s2 ? '开着' : '关着') + '；已过 1 小时档 ' + doneL1Of(st) + '/20',
          facts: [st.s2 ? '≠ 只过 1 个不该开门' : '✓ 符合（整轮做完才开）']
        };
      }
    },
    {
      id: 'E', label: '1 小时档整轮答完',
      desc: '20 个新词全部过完 1 小时档',
      exp: '段二开门',
      run: function () {
        resetEnv();
        var arr = many(20, function () { return { stage: 1, learnedAt: T0, lastResultAt: BASE - 1 * H, nextReviewAt: BASE + 4 * H }; });
        words = arr;
        var st = newBatchState(__T, T0, words);
        return {
          main: '段二' + (st.s2 ? '开着' : '关着') + '；已过 1 小时档 ' + doneL1Of(st) + '/20',
          facts: [st.s2 ? '✓ 符合' : '≠ 整轮做完却没开门']
        };
      }
    },
    {
      id: 'F', label: '段一没做完 + 1 小时档到点',
      desc: '10 个段一已到点，同时 20 个 1 小时档也到点了',
      exp: '一场只装段一那 10 个，1 小时档这一轮不塞进来',
      run: function () {
        resetEnv();
        var sg = many(10, function () { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 3 * D, nextReviewAt: BASE }; });
        var r1 = many(20, function () { return { stage: 0, learnedAt: T0, lastResultAt: BASE - H, nextReviewAt: BASE }; });
        words = sg.concat(r1);
        var sess = buildSession();
        var nSeg = sess.filter(function (w) { return (w.stage | 0) >= 2; }).length;
        var nR1 = sess.filter(function (w) { return (w.stage | 0) === 0 && w.lastResultAt; }).length;
        return {
          main: '一场装了 ' + sess.length + ' 个：段一 ' + nSeg + ' 个、1 小时档 ' + nR1 + ' 个',
          facts: [(nSeg === 10 && nR1 === 0) ? '✓ 符合（只装当前段）' : '≠ 不符（应只装段一 10 个）']
        };
      }
    },
    {
      id: 'G', label: '1 小时档做完 + 5 小时档到点 + 段二有词',
      desc: '20 个 5 小时档到点，同时 8 个段二到点',
      exp: '一场只装段二那 8 个，5 小时档不塞进来',
      run: function () {
        resetEnv();
        var r5 = many(20, function () { return { stage: 1, learnedAt: T0, lastResultAt: BASE - 5 * H, nextReviewAt: BASE }; });
        var sg2 = many(8, function () { return { stage: 4, learnedAt: BASE - 8 * D, lastResultAt: BASE - 8 * D, nextReviewAt: BASE }; });
        words = r5.concat(sg2);
        var sess = buildSession();
        var n2 = sess.filter(function (w) { return (w.stage | 0) >= 4; }).length;
        var nR5 = sess.filter(function (w) { return (w.stage | 0) === 1; }).length;
        return {
          main: '一场装了 ' + sess.length + ' 个：段二 ' + n2 + ' 个、5 小时档 ' + nR5 + ' 个',
          facts: [(n2 === 8 && nR5 === 0) ? '✓ 符合' : '≠ 不符（应只装段二 8 个）']
        };
      }
    },
    {
      id: 'H', label: '回炉一个 L4 + 1 小时轮还差 20 分钟到点',
      desc: '20 个今日新词已答完（这一轮到点还剩 20 分钟），此时一个 L4 点回炉',
      exp: '回炉进检验第 1 步 → 固定第二天第 1 场（规则 9.2-1），不搭今天这一轮',
      run: function () {
        resetEnv();
        var anchor = BASE + 20 * 60e3;
        var arr = many(20, function () {
          return { stage: 0, learnedAt: T0, lastResultAt: anchor - H, nextReviewAt: anchor };
        });
        var ins = mk({ stage: 3, learnedAt: BASE - 10 * D, lastResultAt: BASE - 10 * D, nextReviewAt: BASE });
        words = arr.concat([ins]);
        forgetWord(ins.id);
        try { syncInspSchedule(); } catch (e) {}
        var gap = Math.round((ins.nextReviewAt - BASE) / 60000);
        var dH = new Date(ins.nextReviewAt);
        var isNext4 = dH.getHours() === 4 && dH.getMinutes() === 0
          && Math.round((dayStartOf(ins.nextReviewAt) - T0) / D) === 1;
        return {
          main: '批到期 ' + dueOf(anchor) + '；检验词到期 ' + dueOf(ins.nextReviewAt) + '（' + gap + ' 分钟后）',
          facts: [isNext4 ? '✓ 明天第 1 场（第 1 步不搭轮）'
            : '≠ 不符合（第 1 步应固定明天 04:00）']
        };
      }
    },
    {
      id: 'M', label: '今天只发了 1 个新词，它回炉了',
      desc: '今天这批新词只有 1 个，它已过完 1 小时档、正在 5 小时档，此时点回炉',
      exp: '它自己就是这一批 → 今天这一轮算过完 → 顺延明天 04:00（不能当成「今天没轮」自己 +1 小时）',
      run: function () {
        resetEnv();
        var one = mk({ stage: 1, learnedAt: T0, lastResultAt: BASE - 2 * H, nextReviewAt: BASE });
        words = [one];
        forgetWord(one.id);
        try { syncInspSchedule(); } catch (e) {}
        var d = new Date(one.nextReviewAt);
        var isNext4 = d.getHours() === 4 && d.getMinutes() === 0 && Math.round((dayStartOf(one.nextReviewAt) - T0) / D) === 1;
        var gap = Math.round((one.nextReviewAt - BASE) / 60000);
        return {
          main: '检验词到期 ' + dueOf(one.nextReviewAt) + '（' + gap + ' 分钟后）',
          facts: [isNext4 ? '✓ 顺延到明天 04:00'
            : (Math.abs(gap - 60) <= 4 ? '≠ 被当成「今天没轮」自己 +1 小时了' : '≠ 不符合（应明天 04:00）')]
        };
      }
    },
    {
      id: 'I', label: '回炉一个 L4 + 今天没新词',
      desc: '今天一个新词都没有，只有一个 L4 点了回炉',
      exp: '没有轮可搭也还是明天第 1 场 —— 第 1 步是固定的（规则 9.2-1）',
      run: function () {
        resetEnv();
        var ins = mk({ stage: 3, learnedAt: BASE - 10 * D, lastResultAt: BASE - 10 * D, nextReviewAt: BASE });
        words = [ins];
        forgetWord(ins.id);
        try { syncInspSchedule(); } catch (e) {}
        var dm = Math.round((ins.nextReviewAt - BASE) / 60000);
        var dI = new Date(ins.nextReviewAt);
        var isNext4 = dI.getHours() === 4 && dI.getMinutes() === 0
          && Math.round((dayStartOf(ins.nextReviewAt) - T0) / D) === 1;
        return {
          main: '检验词到期 ' + dueOf(ins.nextReviewAt) + '（' + dm + ' 分钟）',
          facts: [isNext4 ? '✓ 明天第 1 场' : '≠ 不符（应明天 04:00）']
        };
      }
    },
    {
      id: 'J', label: '回炉一个 L4 + 1 小时轮已经过完',
      desc: '20 个新词都已过完 1 小时档，此时一个 L4 点回炉',
      exp: '今天的轮已经过了 → 顺延到明天 04:00',
      run: function () {
        resetEnv();
        var arr = many(20, function () { return { stage: 1, learnedAt: T0, lastResultAt: BASE - 2 * H, nextReviewAt: BASE + 3 * H }; });
        var ins = mk({ stage: 3, learnedAt: BASE - 10 * D, lastResultAt: BASE - 10 * D, nextReviewAt: BASE });
        words = arr.concat([ins]);
        forgetWord(ins.id);
        try { syncInspSchedule(); } catch (e) {}
        var d = new Date(ins.nextReviewAt);
        var isNext4 = d.getHours() === 4 && d.getMinutes() === 0 && Math.round((dayStartOf(ins.nextReviewAt) - T0) / D) === 1;
        return {
          main: '检验词到期 ' + dueOf(ins.nextReviewAt),
          facts: [isNext4 ? '✓ 顺延到明天 04:00' : '≠ 不符（应顺延明天 04:00）']
        };
      }
    },
    {
      id: 'K', label: '首页到期复习的分数',
      desc: '10 个段一已到点，先看分数，再答掉 1 个',
      exp: '先 10/10，答掉 1 个变 9/10（分母不缩）',
      run: function () {
        resetEnv();
        var sg = many(10, function () { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 3 * D, nextReviewAt: BASE }; });
        words = sg;
        try { settings.segDenom = null; } catch (e) {}
        var a = homeNumbers(sessionGroups(__T, T0).g, T0);
        var first = a.dueCur + '/' + a.dueDenom;
        var w0 = sg[0];
        try { mobileNoRender = true; } catch (e) {}
        knowWord(w0.id);
        try { mobileNoRender = false; } catch (e) {}
        var b2 = homeNumbers(sessionGroups(__T, T0).g, T0);
        var second = b2.dueCur + '/' + b2.dueDenom;
        return {
          main: '答之前 ' + first + ' → 答掉一个后 ' + second + '；大字 ' + a.total + ' → ' + b2.total,
          facts: [(first === '10/10' && second === '9/10') ? '✓ 符合' : '≠ 不符（应 10/10 → 9/10）']
        };
      }
    },
    {
      id: 'L', label: '今天压根没有新词',
      desc: '一个新词都没发；段一 10 个、段二 8 个、段三 6 个，全部到点',
      exp: '规则 4.3：没新词也分三场，第 1 场只装段一 10 个；段二段三等 1 小时后的第 2 场',
      run: function () {
        resetEnv();
        var a = many(10, function () { return { stage: 2, learnedAt: BASE - 3 * D, lastResultAt: BASE - 3 * D, nextReviewAt: BASE }; })
          .concat(many(8, function () { return { stage: 4, learnedAt: BASE - 8 * D, lastResultAt: BASE - 8 * D, nextReviewAt: BASE }; }))
          .concat(many(6, function () { return { stage: 6, learnedAt: BASE - 40 * D, lastResultAt: BASE - 40 * D, nextReviewAt: BASE }; }));
        words = a;
        var st = newBatchState(__T, T0, words);
        var sess = buildSession();
        var n1 = sess.filter(function (w) { return (w.stage | 0) === 2 || (w.stage | 0) === 3; }).length;
        var n2 = sess.filter(function (w) { return (w.stage | 0) === 4 || (w.stage | 0) === 5; }).length;
        var n3 = sess.filter(function (w) { return (w.stage | 0) >= 6; }).length;
        var ok = st.none && sess.length === 10 && n1 === 10 && n2 === 0 && n3 === 0;
        return {
          main: '没有新词：' + (st.none ? '是' : '否') + '；一场装了 ' + sess.length + ' 个（段一 ' + n1 + ' / 段二 ' + n2 + ' / 段三 ' + n3 + '）',
          facts: [ok ? '✓ 符合（第 1 场只装段一 10 个）' : '≠ 不符（第 1 场应只装段一 10 个）']
        };
      }
    }
  ];

  /* ================= 7. 状态与渲染 ================= */
  var ansState = {};      /* id -> {know:{...}, forget:{...}} */
  var judState = {};      /* id -> {s, pass} */
  var batState = {};      /* id -> {main, facts} */
  var mounted = false;

  function eqExp(s, e) {
    return s.lv === e.lv && s.due === e.due && s.insp === e.insp;
  }
  function expTxt(e) {
    return e.lv + ' · ' + e.due + (e.insp !== '—' ? ' · ' + e.insp : '');
  }
  function actTxt(s) {
    /* 「未到点」不算去向（每个刚答完的词都未到点），写上去只是噪音 */
    var w = (s.where && s.where !== '未到点') ? (' · 落' + s.where) : '';
    return s.lv + ' · ' + s.due + (s.insp !== '—' ? ' · ' + s.insp : '') + w;
  }

  function runAnswer(card, kind) {
    var r = runOne(card.init, kind);
    ansState[card.id] = ansState[card.id] || {};
    ansState[card.id][kind] = r.s;
    renderAnswer(card.id);
    bumpSummary();
    refreshGuide(false);
  }
  function renderAnswer(id) {
    var c = CARDS.filter(function (x) { return x.id === id; })[0];
    if (!c) return;
    var box = document.getElementById('dlRes' + id);
    if (!box) return;
    var st = ansState[id] || {};
    var rows = [];
    ['know', 'forget'].forEach(function (k) {
      var s = st[k];
      if (!s) { rows.push('<div class="dl-row dl-wait">' + (k === 'know' ? '认识' : '回炉') + '：还没点</div>'); return; }
      var e = c[k];
      var ok = eqExp(s, e);
      rows.push(
        '<div class="dl-row ' + (ok ? 'dl-ok' : 'dl-bad') + '">' +
        '<span class="dl-act">' + (k === 'know' ? '认识' : '回炉') + '</span>' +
        '<span class="dl-fact">' + actTxt(s) + '</span>' +
        '<span class="dl-tag">' + (ok ? '✓' : '≠ ' + expTxt(e)) + '</span>' +
        '</div>' +
        (s.err ? '<div class="dl-err">报错：' + s.err + '</div>' : '') +
        (s.toast && s.toast.length ? '<div class="dl-toast">程序提示：' + s.toast.join(' ／ ') + '</div>' : '')
      );
    });
    box.innerHTML = rows.join('');
  }

  /* ================= 6.5 引导（顶部那条“现在点哪张”） =================
     不维护指针，每次从状态反推「第一条没点完的」。
     好处：用户乱点、跳着点、点一半退出去再进来，引导都指同一个正确位置。 */
  function nextStep() {
    for (var i = 0; i < CARDS.length; i++) {
      var st = ansState[CARDS[i].id] || {};
      if (!st.know) return { kind: 'answer', ci: i, act: 'know' };
      if (!st.forget) return { kind: 'answer', ci: i, act: 'forget' };
    }
    for (var j = 0; j < BATCHES.length; j++) {
      if (!batState[BATCHES[j].id]) return { kind: 'batch', bi: j };
    }
    return { kind: 'done' };
  }
  function stepDone() {
    var n = 0;
    CARDS.forEach(function (c) {
      var st = ansState[c.id] || {};
      if (st.know) n++;
      if (st.forget) n++;
    });
    BATCHES.forEach(function (b) { if (batState[b.id]) n++; });
    return n;
  }
  function stepTotal() { return CARDS.length * 2 + BATCHES.length; }

  function jumpTo(el) {
    if (!el) return;
    var root = document.getElementById('dlRoot');
    var hd = document.querySelector('#dlRoot .dl-hd');
    if (!root) return;
    var off = hd ? hd.getBoundingClientRect().height : 0;
    var y = el.getBoundingClientRect().top - root.getBoundingClientRect().top + root.scrollTop - off - 6;
    root.scrollTop = Math.max(0, y);
  }

  function refreshGuide(scroll) {
    var box = document.getElementById('dlNext');
    if (!box) return;
    Array.prototype.forEach.call(document.querySelectorAll('#dlRoot .dl-card.dl-cur'),
      function (e) { e.classList.remove('dl-cur'); });
    Array.prototype.forEach.call(document.querySelectorAll('#dlRoot .dl-card.dl-done'),
      function (e) { e.classList.remove('dl-done'); });
    CARDS.forEach(function (c) {
      var st = ansState[c.id] || {}, el = document.getElementById('dlCard' + c.id);
      if (el && st.know && st.forget) el.classList.add('dl-done');
    });
    BATCHES.forEach(function (b) {
      var el = document.getElementById('dlBc' + b.id);
      if (el && batState[b.id]) el.classList.add('dl-done');
    });

    var s = nextStep(), html = '', target = null;

    if (s.kind === 'answer') {
      var c = CARDS[s.ci], isK = (s.act === 'know');
      target = document.getElementById('dlCard' + c.id);
      if (target) target.classList.add('dl-cur');
      html = '<div class="dl-nx1"><span>第 ' + ('0' + c.id).slice(-2) + ' 张 / 共 ' + CARDS.length + ' 张</span>'
        + '<span class="sp"></span><span>' + stepDone() + ' / ' + stepTotal() + ' 步</span></div>'
        + '<div class="dl-nx2">现在点 <span class="' + (isK ? 'k' : 'f') + '">「' + (isK ? '认识' : '回炉') + '」</span></div>'
        + '<div class="dl-nx3">' + c.label + '：' + c.initTxt
        + (isK ? '' : '（这张的「认识」已经点过了，现在补点「回炉」）') + '</div>'
        + '<div class="dl-nxb"><button class="dl-go ' + (isK ? 'k' : 'f') + '" data-dl="go">点「' + (isK ? '认识' : '回炉') + '」</button>'
        + '<button data-dl="look">先看这张</button></div>';
    } else if (s.kind === 'batch') {
      var b = BATCHES[s.bi];
      target = document.getElementById('dlBc' + b.id);
      if (target) target.classList.add('dl-cur');
      html = '<div class="dl-nx1"><span>第二阶段 · 整批卡 ' + b.id + ' / 共 ' + BATCHES.length + ' 张</span>'
        + '<span class="sp"></span><span>' + stepDone() + ' / ' + stepTotal() + ' 步</span></div>'
        + '<div class="dl-nx2">现在点 <span class="k">「跑这一组」</span></div>'
        + '<div class="dl-nx3">' + b.label + '：' + b.desc + '</div>'
        + '<div class="dl-nxb"><button class="dl-go done" data-dl="gorun">跑这一组</button>'
        + '<button data-dl="look">先看这张</button></div>';
    } else {
      var pc = passCount();
      html = '<div class="dl-nx1"><span>全部点完</span><span class="sp"></span><span>' + stepDone() + ' / ' + stepTotal() + ' 步</span></div>'
        + '<div class="dl-nx2">剩下只要一步：<span class="k">复制报告发我</span></div>'
        + '<div class="dl-nx3">现在汇总：单词 ' + pc.a + '/' + pc.aTot + '、判定 ' + pc.j + '/' + pc.jTot
        + '、整批 ' + pc.b + '/' + pc.bTot + '。有红叉就把报告发我。</div>'
        + '<div class="dl-nxb"><button class="dl-go done" data-dl="copy">复制报告</button></div>';
    }
    box.innerHTML = html;
    if (scroll && target) jumpTo(target);
  }

  function runJudge(j) {
    var r = runOne(j.init, j.kind);
    var s = r.s, pass = s.where === j.exp, extra = '';
    if (j.check === 'rolled') {
      var rolled = s.lastNull && s.learnedToday;   /* 归零：上次作答清空 + learnedAt 改成今天 */
      pass = pass && rolled;
      extra = rolled ? '已归零（退回今日新词）' : '没归零';
    } else if (j.check === 'notRolled') {
      var notRolled = s.lastNull === false;
      pass = pass && notRolled;
      extra = notRolled ? '没被归零' : '被归零了';
    } else if (j.check === 'inspReset') {
      var back = s.insp === '检验1步·失败1';
      pass = pass && back;
      extra = back ? '检验回到第 1 步、失败次数没增加' : ('检验状态 ' + s.insp);
    }
    judState[j.id] = { s: s, pass: pass, extra: extra };
  }

  function runBatch(b) {
    var oldW = words;
    try {
      batState[b.id] = b.run();
    } catch (e) {
      batState[b.id] = { main: '跑出错：' + e.message, facts: ['≠ 异常'] };
    } finally {
      words = oldW;
      restoreSettings();
      __T = BASE;
    }
  }

  function passCount() {
    var a = 0, aTot = 0, j = 0, jTot = 0, b = 0, bTot = 0;
    CARDS.forEach(function (c) {
      aTot += 2;
      var st = ansState[c.id] || {};
      ['know', 'forget'].forEach(function (k) { if (st[k] && eqExp(st[k], c[k])) a++; });
    });
    JUDGES.forEach(function (x) { jTot++; if (judState[x.id] && judState[x.id].pass) j++; });
    BATCHES.forEach(function (x) {
      bTot++;
      var r = batState[x.id];
      if (r && r.facts && r.facts.join('').indexOf('✓') >= 0) b++;
    });
    return { a: a, aTot: aTot, j: j, jTot: jTot, b: b, bTot: bTot };
  }
  function bumpSummary() {
    var s = passCount(), el = document.getElementById('dlSum');
    if (el) el.textContent = '单词 ' + s.a + '/' + s.aTot + ' · 判定 ' + s.j + '/' + s.jTot + ' · 整批 ' + s.b + '/' + s.bTot;
  }

  /* ================= 8. 报告 ================= */
  /* 手机上一行大约 20 个汉字，超过就折行、看着乱。
     所以这里刻意写得短：档位/到期/检验 用斜杠连，不带对齐空格。 */
  function hudTxt() {
    try {
      var m = (document.body.innerText || '').match(/BUILD\s*9\.\d+/);
      return m ? m[0] : '';
    } catch (e) { return ''; }
  }
  function cmpTxt(s, e) {
    return s.lv + '/' + s.due + (s.insp !== '—' ? '/' + s.insp : '') + (s.where && s.where !== '未到点' ? '/落' + s.where : '');
  }
  function report() {
    var d = new Date(BASE), L = [], miss = [];
    L.push('=== 词记调试台 v2' + (hudTxt() ? ' · ' + hudTxt() : '') + ' ===');
    L.push('模型时间 ' + (d.getMonth() + 1) + '/' + d.getDate() + ' 15:00（逻辑日 04:00 起算）');
    L.push('格式：编号 场景/动作 → 档位/到期/检验/去向 ；✓=与规则一致');
    L.push('');
    L.push('【一 · 单词卡 ' + CARDS.length + ' 条】');
    CARDS.forEach(function (c) {
      var st = ansState[c.id] || {};
      ['know', 'forget'].forEach(function (k) {
        var s = st[k], nm = ('0' + c.id).slice(-2) + ' ' + c.label + '/' + (k === 'know' ? '认识' : '回炉');
        if (!s) { miss.push(('0' + c.id).slice(-2) + '/' + (k === 'know' ? '认识' : '回炉')); return; }
        var ok = eqExp(s, c[k]);
        L.push(nm + ' → ' + cmpTxt(s, c[k]) + (ok ? ' ✓' : ' ✗期望 ' + c[k].lv + '/' + c[k].due + (c[k].insp !== '—' ? '/' + c[k].insp : '')));
        if (s.err) L.push('   ! ' + s.err);
      });
    });
    L.push('');
    L.push('【二 · 判定卡 ' + JUDGES.length + ' 条】');
    JUDGES.forEach(function (j) {
      var r = judState[j.id];
      if (!r) { L.push(j.id + ' ' + j.label + ' → 没跑'); return; }
      L.push(j.id + ' ' + j.label + ' → ' + r.s.where + (r.pass ? ' ✓' : ' ✗期望 ' + j.exp) + (r.extra ? ' ' + r.extra : ''));
    });
    L.push('');
    L.push('【三 · 整批卡 ' + BATCHES.length + ' 条】');
    BATCHES.forEach(function (b) {
      var r = batState[b.id];
      if (!r) { L.push(b.id + ' ' + b.label + ' → 没跑'); return; }
      L.push(b.id + ' ' + b.label + ' → ' + r.main);
      (r.facts || []).forEach(function (f) { L.push('   ' + f); });
    });
    L.push('');
    var s = passCount();
    L.push('汇总 单词 ' + s.a + '/' + s.aTot + ' · 判定 ' + s.j + '/' + s.jTot + ' · 整批 ' + s.b + '/' + s.bTot);
    if (miss.length) {
      L.push('未点 ' + miss.length + ' 条：' + miss.slice(0, 24).join(' ') + (miss.length > 24 ? ' …' : ''));
    }
    return L.join('\n');
  }

  /* ================= 9. 面板 ================= */
  var CSS = ''
    + '#dlRoot{position:fixed;inset:0;z-index:99999;background:#F7F4EC;color:#2B2B2B;'
    + 'font:13px/1.55 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;overflow-y:auto;-webkit-overflow-scrolling:touch;padding-bottom:70px}'
    + '#dlRoot .dl-hd{position:sticky;top:0;z-index:5;background:#FBF8F0;border-bottom:2px solid #D9CDB2;padding:8px 12px}'
    + '#dlRoot .dl-hd1{display:flex;align-items:center;gap:8px;flex-wrap:wrap}'
    + '#dlRoot .dl-hd b{font-size:14px;color:#5C4A2A}'
    + '#dlRoot .dl-sum{font-size:12px;color:#6B5B3E;margin-top:4px}'
    + '#dlRoot .dl-hd .sp{flex:1}'
    + '#dlRoot .dl-hint{font-size:11.5px;color:#8A8374;margin-top:4px;line-height:1.4}'
    /* 引导条：顶部一直挂着一句“现在点哪张、点哪个” */
    + '#dlRoot .dl-next{margin-top:7px;background:#FFF7E3;border:1px solid #E6D3A3;border-left:4px solid #C9A227;border-radius:8px;padding:7px 9px}'
    + '#dlRoot .dl-nx1{display:flex;align-items:baseline;font-size:11px;color:#8A7A55}'
    + '#dlRoot .dl-nx1 .sp{flex:1}'
    + '#dlRoot .dl-nx2{font-size:14.5px;font-weight:700;color:#3F3527;margin-top:3px}'
    + '#dlRoot .dl-nx2 .k{color:#2E6B24}'
    + '#dlRoot .dl-nx2 .f{color:#A2431F}'
    + '#dlRoot .dl-nx3{font-size:11.5px;color:#7A6E58;margin-top:2px;line-height:1.4}'
    + '#dlRoot .dl-nxb{display:flex;gap:6px;margin-top:7px}'
    + '#dlRoot .dl-nxb button{font-size:13px;padding:8px 0;flex:1}'
    + '#dlRoot .dl-nxb .dl-go{flex:2;font-weight:700}'
    + '#dlRoot .dl-nxb .dl-go.k{border-color:#9CBF8E;background:#E7F3DE;color:#2E6B24}'
    + '#dlRoot .dl-nxb .dl-go.f{border-color:#E0B49F;background:#FBEEE6;color:#A2431F}'
    + '#dlRoot .dl-nxb .dl-go.done{border-color:#B9CE9F;background:#EFF7EA;color:#2E6B24}'
    + '#dlRoot .dl-card.dl-cur{border-color:#C9A227;box-shadow:0 0 0 2px rgba(201,162,39,.20)}'
    + '#dlRoot .dl-card.dl-done{opacity:.66}'
    + '#dlRoot .dl-nxflag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:9px;background:#C9A227;color:#fff;margin-left:6px;vertical-align:1px}'
    + '#dlRoot button{font:inherit;padding:5px 12px;border:1px solid #C9BBA0;background:#fff;border-radius:7px;color:#3F3527}'
    + '#dlRoot button:active{background:#EFE6D2}'
    + '#dlRoot .dl-sec{margin:14px 12px 6px;font-size:13px;font-weight:700;color:#5C4A2A;padding-left:2px}'
    + '#dlRoot .dl-sec i{font-weight:400;color:#8A8374;font-style:normal;font-size:12px}'
    + '#dlRoot .dl-card{background:#FFFDF8;border:1px solid #E4D9C2;border-radius:10px;margin:0 12px 9px;padding:9px 11px}'
    + '#dlRoot .dl-t1{font-size:13px;font-weight:700;color:#3F3527}'
    + '#dlRoot .dl-t1 em{font-style:normal;color:#A98C4E;font-weight:400;font-size:12px;margin-right:5px}'
    + '#dlRoot .dl-t2{font-size:12px;color:#7A6E58;margin-top:2px}'
    + '#dlRoot .dl-note{font-size:12px;color:#8A6A2E;margin-top:4px;line-height:1.45}'
    + '#dlRoot .dl-btns{display:flex;gap:8px;margin-top:7px}'
    + '#dlRoot .dl-btns button{flex:1;padding:8px 0;font-size:13px}'
    + '#dlRoot .dl-b-know{border-color:#9CBF8E;background:#EFF7EA;color:#2E6B24}'
    + '#dlRoot .dl-b-forget{border-color:#E0B49F;background:#FCF0E9;color:#A2431F}'
    + '#dlRoot .dl-b-run{border-color:#C9BBA0;background:#F6EFDD;color:#5C4A2A}'
    + '#dlRoot .dl-res{margin-top:7px}'
    + '#dlRoot .dl-row{display:flex;gap:6px;align-items:baseline;font-size:12px;padding:3px 0;border-top:1px dashed #EDE3CE}'
    + '#dlRoot .dl-row:first-child{border-top:0}'
    + '#dlRoot .dl-act{flex:none;width:26px;color:#8A8374}'
    + '#dlRoot .dl-fact{flex:1;color:#2B2B2B;word-break:break-all}'
    + '#dlRoot .dl-tag{flex:none;font-size:12px}'
    + '#dlRoot .dl-ok .dl-tag{color:#2E7D32}'
    + '#dlRoot .dl-bad .dl-tag{color:#C62828}'
    + '#dlRoot .dl-wait{color:#A9A296}'
    + '#dlRoot .dl-err{font-size:12px;color:#C62828;padding:2px 0 0 26px}'
    + '#dlRoot .dl-toast{font-size:11px;color:#8A8374;padding:1px 0 0 26px}'
    + '#dlRoot .dl-jrow{display:flex;gap:6px;font-size:12px;padding:4px 0;border-top:1px dashed #EDE3CE}'
    + '#dlRoot .dl-jrow:first-child{border-top:0}'
    + '#dlRoot .dl-jid{flex:none;width:26px;color:#A98C4E}'
    + '#dlRoot .dl-jtxt{flex:1;word-break:break-all}'
    + '#dlRoot .dl-jok{color:#2E7D32;flex:none}'
    + '#dlRoot .dl-jbad{color:#C62828;flex:none}'
    + '#dlRoot .dl-bmain{font-size:12px;color:#2B2B2B;margin-top:5px;word-break:break-all}'
    + '#dlRoot .dl-bfact{font-size:12px;color:#6B5B3E;margin-top:3px}'
    + '#dlRoot .dl-foot{position:fixed;left:0;right:0;bottom:0;z-index:6;background:#FBF8F0;border-top:2px solid #D9CDB2;padding:8px 12px;display:flex;gap:8px}'
    + '#dlRoot .dl-foot button{flex:1;padding:10px 0;font-size:14px}'
    + '#dlRoot .dl-out{position:fixed;inset:0;z-index:8;background:#F7F4EC;padding:10px;display:none;flex-direction:column}'
    + '#dlRoot .dl-out textarea{flex:1;width:100%;font:12px/1.5 Consolas,monospace;border:1px solid #C9BBA0;border-radius:8px;padding:8px;background:#fff;color:#2B2B2B}'
    + '#dlRoot .dl-outbar{display:flex;gap:8px;padding-bottom:8px}'
    + '#dlRoot .dl-outbar button{flex:1;padding:9px 0}';

  function buildPanel() {
    if (mounted) return;
    mounted = true;
    var st = document.createElement('style');
    st.textContent = CSS;
    document.head.appendChild(st);

    var root = document.createElement('div');
    root.id = 'dlRoot';

    var h = '';
    h += '<div class="dl-hd"><div class="dl-hd1"><b>调试台 · 规则 v1.6</b><span class="sp"></span>'
      + '<button data-dl="rerun">重跑判定</button></div>'
      + '<div class="dl-sum" id="dlSum">—</div>'
      + '<div class="dl-next" id="dlNext"></div>'
      + '<div class="dl-hint">就照着上面那条点，一次一步。点完这张卡下面立刻出结果：绿勾=和规则一致，红叉=不一致。'
      + '中途想停也行，最下面随时能「复制报告」。</div></div>';

    /* 单词卡 */
    h += '<div class="dl-sec">一 · 单词卡 <i>（' + CARDS.length + ' 条 · 每条点一下）</i></div>';
    CARDS.forEach(function (c) {
      h += '<div class="dl-card" id="dlCard' + c.id + '">'
        + '<div class="dl-t1"><em>' + ('0' + c.id).slice(-2) + '</em>' + c.label + '</div>'
        + '<div class="dl-t2">' + c.initTxt + '</div>'
        + (c.note ? '<div class="dl-note">' + c.note + '</div>' : '')
        + '<div class="dl-btns"><button class="dl-b-know" data-dl="know" data-id="' + c.id + '">认识</button>'
        + '<button class="dl-b-forget" data-dl="forget" data-id="' + c.id + '">回炉</button></div>'
        + '<div class="dl-res" id="dlRes' + c.id + '"></div>'
        + '</div>';
    });

    /* 判定卡 */
    h += '<div class="dl-sec">二 · 判定卡 <i>（' + JUDGES.length + ' 条 · 自动跑，看它落哪个队列）</i></div>';
    h += '<div class="dl-card"><div class="dl-res" id="dlJudge"></div></div>';

    /* 整批卡 */
    h += '<div class="dl-sec">三 · 整批卡 <i>（' + BATCHES.length + ' 条 · 一组词一起跑）</i></div>';
    BATCHES.forEach(function (b) {
      h += '<div class="dl-card" id="dlBc' + b.id + '">'
        + '<div class="dl-t1"><em>' + b.id + '</em>' + b.label + '</div>'
        + '<div class="dl-t2">' + b.desc + '</div>'
        + '<div class="dl-note">应：' + b.exp + '</div>'
        + '<div class="dl-btns"><button class="dl-b-run" data-dl="run" data-id="' + b.id + '">跑这一组</button></div>'
        + '<div class="dl-res" id="dlBat' + b.id + '"></div>'
        + '</div>';
    });

    h += '<div class="dl-foot"><button data-dl="copy">复制报告</button><button data-dl="close">关掉调试台</button></div>';
    h += '<div class="dl-out" id="dlOut"><div class="dl-outbar"><button data-dl="docopy">全选并复制</button>'
      + '<button data-dl="closeout">返回</button></div><textarea id="dlOutTxt" readonly></textarea></div>';

    root.innerHTML = h;
    document.body.appendChild(root);

    root.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      var k = b.getAttribute('data-dl');
      if (k === 'know' || k === 'forget') {
        var id = Number(b.getAttribute('data-id'));
        var card = CARDS.filter(function (x) { return x.id === id; })[0];
        if (card) { try { runAnswer(card, k); } catch (err) { alert('跑出错：' + err.message); } }
      } else if (k === 'run') {
        var bid = b.getAttribute('data-id');
        var bat = BATCHES.filter(function (x) { return x.id === bid; })[0];
        if (bat) { runBatch(bat); renderBatch(bid); bumpSummary(); refreshGuide(false); }
      } else if (k === 'go' || k === 'gorun') {
        /* 引导条上的主按钮：直接执行“下一步”，省得用户去卡片里找 */
        var ns = nextStep();
        if (k === 'go' && ns.kind === 'answer') {
          var cc = CARDS[ns.ci];
          try { runAnswer(cc, ns.act); } catch (err) { alert('跑出错：' + err.message); }
          refreshGuide(true);
        } else if (k === 'gorun' && ns.kind === 'batch') {
          var bb = BATCHES[ns.bi];
          try { runBatch(bb); renderBatch(bb.id); bumpSummary(); } catch (err2) { alert('跑出错：' + err2.message); }
          refreshGuide(true);
        }
      } else if (k === 'look') {
        var ls = nextStep(), le = null;
        if (ls.kind === 'answer') le = document.getElementById('dlCard' + CARDS[ls.ci].id);
        else if (ls.kind === 'batch') le = document.getElementById('dlBc' + BATCHES[ls.bi].id);
        jumpTo(le);
      } else if (k === 'rerun') {
        runAllJudges();
      } else if (k === 'copy') {
        openOut();
      } else if (k === 'docopy') {
        var t = document.getElementById('dlOutTxt');
        if (!t) return;
        /* 真机 WebView 里 execCommand 在用户手势中最稳；clipboard API 常因权限被拒。
           两条都试，都不行就让他长按手动全选。 */
        var done = false;
        try {
          t.focus();
          t.select();
          if (t.setSelectionRange) t.setSelectionRange(0, 999999);
          done = document.execCommand('copy');
        } catch (er) { done = false; }
        if (done) { alert('已复制，直接粘贴发给我'); return; }
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(t.value).then(function () { alert('已复制，直接粘贴发给我'); },
              function () { alert('自动复制被拦了：长按上面输入框 → 全选 → 复制'); });
            return;
          }
        } catch (er2) {}
        alert('自动复制被拦了：长按上面输入框 → 全选 → 复制');
      } else if (k === 'closeout') {
        var o = document.getElementById('dlOut'); if (o) o.style.display = 'none';
      } else if (k === 'close') {
        closeLab();
      }
    });
  }

  function renderJudgeList() {
    var box = document.getElementById('dlJudge');
    if (!box) return;
    box.innerHTML = JUDGES.map(function (j) {
      var r = judState[j.id];
      if (!r) return '<div class="dl-jrow"><span class="dl-jid">' + j.id + '</span><span class="dl-jtxt">' + j.label + '：没跑</span></div>';
      return '<div class="dl-jrow"><span class="dl-jid">' + j.id + '</span>'
        + '<span class="dl-jtxt">' + j.label + ' → 落 <b>' + r.s.where + '</b>'
        + (r.extra ? '（' + r.extra + '）' : '') + '</span>'
        + '<span class="' + (r.pass ? 'dl-jok' : 'dl-jbad') + '">' + (r.pass ? '✓' : '≠ ' + j.exp) + '</span></div>';
    }).join('');
  }
  function renderBatch(id) {
    var r = batState[id];
    var box = document.getElementById('dlBat' + id);
    if (!box) return;
    if (!r) { box.innerHTML = ''; return; }
    box.innerHTML = '<div class="dl-bmain">' + r.main + '</div>'
      + (r.facts || []).map(function (f) { return '<div class="dl-bfact">' + f + '</div>'; }).join('');
  }

  function runAllJudges() {
    JUDGES.forEach(function (j) {
      try { runJudge(j); } catch (e) { judState[j.id] = { s: { where: '报错' + e.message, err: e.message }, pass: false, extra: '' }; }
    });
    renderJudgeList();
    bumpSummary();
  }

  function openOut() {
    var o = document.getElementById('dlOut'), t = document.getElementById('dlOutTxt');
    if (!o || !t) return;
    t.value = report();
    o.style.display = 'flex';
  }

  function closeLab() {
    try { _saveDirty = false; } catch (e) {}      /* 别让 pagehide 顺手写一笔 */
    try { words = REAL_WORDS; } catch (e) {}
    restoreSettings();
    try { saveData = _saveData; } catch (e) {}
    if (_flushSave) { try { flushSave = _flushSave; } catch (e) {} }
    try { ensureDailyNew = _ensureDailyNew; } catch (e) {}
    if (_ensurePhDaily) { try { ensurePhDaily = _ensurePhDaily; } catch (e) {} }
    if (_toast) { try { toast = _toast; } catch (e) {} }
    try { location.reload(); } catch (e) {}
  }

  function boot() {
    try { hideHelpTip(); } catch (e) {}
    try { cancelTipPending(); } catch (e) {}
    try { _tipShownThisSession = true; } catch (e) {}
    buildPanel();
    runAllJudges();
    refreshGuide(false);
  }

  if (document.readyState === 'complete') setTimeout(boot, 600);
  else window.addEventListener('load', function () { setTimeout(boot, 600); });
})();
