/* 只读诊断：1 小时档那批「记一半退出」，跨天后每个词到底怎么走（2026-11-12）
   不改任何规则，只把现状量出来。

   场景：昨天 9:00 学完 20 个新词（全是第 0 档），到了 1 小时档（10:00）只答了 6 个就退出。
      · 答对的 6 个：升到第 1 档，下次 5 小时后（昨天 15:00）
      · 没答的 14 个：还是第 0 档，下次昨天 10:00，逾期
   今天 9:00 打开，看这两拨分别被判成什么、做完各自去哪。
   跑法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - 改进/_probe_hour1_half.js 4500 */
(async () => {
  const R = {}, ok = [], bad = [];
  const chk = (n, c, e) => { (c ? ok : bad).push(n + (e === undefined ? "" : " → " + e)); };

  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData = function(){};
  const toasts = []; toast = function(t){ toasts.push(String(t)); };

  const D = 86400e3, H = 3600e3;
  const T = dayStartOf(Date.now()) + 9*H;
  const realNow = Date.now; Date.now = function(){ return T; };
  const t0 = todayStart();
  const yest = t0 - D;

  settings.studyMode = 'word'; settings.dailyNew = 20; settings.order = 'freq';
  settings.dailyQuota = {d:"", used:0}; settings.resetDay = "";

  words.forEach(w => {
    w.learnedAt=null; w.lastResultAt=null; w.okAt=null; w.nextReviewAt=null;
    w.stage=0; w.reviewCount=0; w.archived=false; w.l1Miss=0; w.mark=0;
  });

  const batch = words.slice(0, 20);
  batch.forEach((w, i) => {
    w.learnedAt = yest + 9*H;                  /* 昨天 9:00 第一次学完 */
    w.lastResultAt = yest + 9*H;
    w.okAt = yest + 9*H;
    w.nextReviewAt = yest + 10*H;              /* 1 小时档：昨天 10:00 */
    w.stage = 0;
    if(i < 6){                                 /* 答对的 6 个：升到第 1 档，5 小时后 */
      w.stage = 1;
      w.lastResultAt = yest + 10*H + i*60e3;
      w.nextReviewAt = w.lastResultAt + 5*H;
    }
  });

  const six = batch.slice(0, 6), four = batch.slice(6);
  R.答对的6个 = { 档位: six.map(w=>w.stage), 原来下次: six.map(w=>Math.round((w.nextReviewAt-T)/H)+"h后") };
  R.没答的14个 = { 档位: four.map(w=>w.stage) };

  /* 跨天处理 */
  const nReset = rolloverL1Reset(t0);
  R.归零个数 = nReset;
  R.答对的6个_跨天后判成 = six.map(w => dueBucket(w, T, t0));
  R.没答的14个_跨天后判成 = four.map(w => dueBucket(w, T, t0));
  R.答对的6个_跨天后档位 = six.map(w => w.stage);
  R.没答的14个_跨天后档位 = four.map(w => w.stage);

  ensureDailyNew();
  R.今天新词数 = words.filter(w => w.learnedAt === t0).length;
  R.今天名额已用 = settings.dailyQuota && settings.dailyQuota.used;
  const sess = buildSession();
  R.今天队列 = sess.filter(w => batch.indexOf(w) >= 0).length;

  /* 各做一次，看结果 */
  mSessionActive = false;
  const a = six[0], b = four[0];
  const beforeA = { stage: a.stage, next: a.nextReviewAt };
  knowWord(a.id);
  R.答对过的_做一次后 = { 档位: a.stage, 下次: Math.round((a.nextReviewAt - T)/H)+"h后" };
  const beforeB = { stage: b.stage };
  knowWord(b.id);
  R.没答过的_做一次后 = { 档位: b.stage, 下次: Math.round((b.nextReviewAt - T)/H)+"h后" };

  /* 补做之后，今天还会不会再冒出来一次？ */
  R.答对过的_今天还会再出现 = dueBucket(a, T + 60e3, t0);
  R.没答过的_今天还会再出现 = dueBucket(b, T + 60e3, t0);

  Date.now = realNow;
  R.提示 = toasts.slice(0, 3);
  return {通过: ok.length, 失败: bad.length, 数据: R};
})();
