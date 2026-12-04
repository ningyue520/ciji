/* 「记到一半退出」与「1 小时档跨 4 点归零」两条规则共存的探针（2026-11-12 重写）
   场景：昨天 9:00 发了 20 个新词，只答了 6 个就退出，第二天早上打开。
   用户 2026-11-12 明确：这是两件不同的事，都要保留 ——
     · 没答完的词 → 第二天当「今日新词」排最前、占今天名额（规则 3.1 A / 2.5）
     · 答过但连 1 小时那一轮都跨了 4 点 → 等于没记住，退回今日新词重学（规则 8.2）

   要验的：
     ① 昨天答过的 6 个：确实归零（learnedAt 改成今天、stage/nextReviewAt/lastResultAt/okAt 清掉）
     ② 归零会提示，而且只说一次（settings.resetDay 打了标记）
     ③ 昨天没答的 14 个：一个字不动，判「今日新词」（2026-11-20 按规则 3.1 A 改）
     ④ 今天总数仍是 20（14 遗留 + 6 重学），没有把两天的量叠成 34
     ⑤ 队列里归零的 6 个排最前（规则 8.2），昨天没答的 14 个在后
     ⑥ 重学的做完一次 → 第 1 档、1 小时后
     ⑦ 遗留的做完一次 → 也是第 1 档、1 小时后（两条路都不分叉）
     ⑧ 高档位（stage>=1）跨天没做的不许被归零，走遗留
   跑法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - 改进/_probe_carry_rule.js 4500 */
(async () => {
  const R = {}, ok = [], bad = [];
  const chk = (n, c, e) => { (c ? ok : bad).push(n + (e === undefined ? "" : " → " + e)); };

  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData = function(){};
  const toasts = []; toast = function(t){ toasts.push(String(t)); };

  const D = 86400e3, H = 3600e3;
  const T = dayStartOf(Date.now()) + 9*H;          /* 今天 09:00 */
  const realNow = Date.now; Date.now = function(){ return T; };
  const t0 = todayStart();

  settings.studyMode = 'word';
  settings.dailyNew = 20;
  settings.order = 'freq';
  settings.dailyQuota = {d:"", used:0};
  settings.resetDay = "";

  words.forEach(w => {
    w.learnedAt=null; w.lastResultAt=null; w.okAt=null; w.nextReviewAt=null;
    w.stage=0; w.reviewCount=0; w.archived=false; w.l1Miss=0; w.mark=0;
  });

  const batch = words.slice(0, 20);      /* 昨天这批 20 个 */
  const extra = words[20];               /* 高档位对照组 */
  const yest = t0 - D;
  batch.forEach((w, i) => {
    w.learnedAt = yest + 9*H;                       /* 昨天 9:00 发放（整批同一个时间戳） */
    if(i < 6){                                      /* 昨天答过的那 6 个：1 小时档当时就到期了 */
      w.lastResultAt = yest + 9*H + i*60e3;
      w.okAt = w.lastResultAt;
      w.nextReviewAt = w.lastResultAt + H;
      w.stage = 0;
    }else{                                          /* 没答：还是发放时刻 */
      w.nextReviewAt = w.learnedAt;
    }
  });
  /* 高档位对照：昨天做过 stage3 的词，跨天没做下一跳 —— 不该归零 */
  extra.learnedAt = yest + 9*H;
  extra.lastResultAt = yest + 10*H;
  extra.okAt = extra.lastResultAt;
  extra.nextReviewAt = dayCutAt(t0) - H;            /* 落在今天 04:00 之前，已逾期 */
  extra.stage = 3;

  /* ===== ① 归零确实生效 ===== */
  const n6 = rolloverL1Reset(t0);
  R.归零个数 = n6;
  const six = batch.slice(0, 6);
  chk("① 归零函数真的抓到了 6 个", n6 === 6, n6);
  chk("① 归零词的 learnedAt 改成今天", six.every(w => w.learnedAt === t0), six.map(w=>w.learnedAt===t0?"t0":"?").join(","));
  chk("① 归零词的答题记录被清掉", six.every(w => !w.lastResultAt && !w.nextReviewAt && !w.okAt),
      six.map(w=>[!!w.lastResultAt,!!w.nextReviewAt,!!w.okAt].join("")).join("|"));
  chk("① 归零词档位回到 0", six.every(w => (w.stage|0) === 0));
  chk("① 归零词打上 l1Miss=1", six.every(w => (w.l1Miss|0) === 1), six.map(w=>w.l1Miss).join(","));
  chk("① ① 高档位（stage3）跨天没做的不被归零", (extra.stage|0) === 3 && (extra.l1Miss|0) === 0,
      "stage=" + extra.stage + " l1Miss=" + extra.l1Miss);

  /* ===== ② 只归零一次、有提示 ===== */
  chk("② 有提示告诉用户退回了几个", toasts.some(t => /退回|1 小时/.test(t)), toasts[0] || "无提示");
  const again = rolloverL1Reset(t0);
  chk("② 同一天再跑一次不重复归零", again === 0, again);

  /* ===== ③ 没答的 14 个不动 ===== */
  const four = batch.slice(6);
  chk("③ 没答的 14 个 learnedAt 一个字没动", four.every(w => w.learnedAt === yest + 9*H));
  chk("③ 没答的 14 个判成「今日新词」", four.every(w => dueBucket(w, T, t0) === "new"),
      four.map(w => dueBucket(w, T, t0)).join(",").slice(0, 40));
  chk("③ 归零后的 6 个判成「今天的新词」", six.every(w => dueBucket(w, T, t0) === "new"),
      six.map(w => dueBucket(w, T, t0)).join(","));

  /* ===== ④ 今天总量仍是 20，不叠成 34 ===== */
  ensureDailyNew();
  const todayNew = words.filter(w => w.learnedAt === t0);
  R.今天新词数 = todayNew.length;
  R.今天配额已用 = settings.dailyQuota && settings.dailyQuota.used;
  chk("④ 今天不再补发新词（名额被 6 归零 + 14 昨天没答的占满）", todayNew.length === 6, todayNew.length);
  chk("④ 今天总量正好 20，没叠成 34", (settings.dailyQuota.used|0) === 20, settings.dailyQuota.used);

  /* ===== ⑤ 队列顺序（extra 是对照词，不在这批里，单独排除） ===== */
  const sess = buildSession();
  const inBatch = sess.filter(w => batch.indexOf(w) >= 0);
  R.队列 = sess.length;
  R.这批在队列 = inBatch.length;
  const idxSix = sess.map((w,i)=>({w,i})).filter(o => six.indexOf(o.w) >= 0).map(o=>o.i);
  const idxFour = sess.map((w,i)=>({w,i})).filter(o => four.indexOf(o.w) >= 0).map(o=>o.i);
  chk("⑤ 这批 20 个一个不少地进了队列", inBatch.length === 20, inBatch.length);
  chk("⑤ 归零的 6 个在最前、昨天没答的 14 个在后", idxFour.length && idxSix.length && Math.max(...idxSix) < Math.min(...idxFour),
      "重学" + idxSix.join(",") + " / 没答" + idxFour.join(","));

  /* ===== ⑥⑦ 两条路做完的结果必须一模一样（用户 2026-11-12：同一批、同样的规则） =====
     新词首轮 = stage 仍 0、1 小时后，所以「重学的」和「没答的」都走同一条路，不分叉。 */
  mSessionActive = false;
  const a = six[0], b = four[0];
  knowWord(a.id);
  chk("⑥ 重学的做完 → 第 0 档（新词首轮，不跳档）", (a.stage|0) === 0, a.stage);
  chk("⑥ 下次是 1 小时后", Math.abs(a.nextReviewAt - (T + H)) < 1500, Math.round((a.nextReviewAt - T)/60000) + " 分钟");
  knowWord(b.id);
  chk("⑦ 没答的做完 → 也是第 0 档", (b.stage|0) === 0, b.stage);
  chk("⑦ 下次也是 1 小时后", Math.abs(b.nextReviewAt - (T + H)) < 1500, Math.round((b.nextReviewAt - T)/60000) + " 分钟");
  chk("⑧ 两条路的下次时刻完全一致（不分叉）", Math.abs(a.nextReviewAt - b.nextReviewAt) < 1000,
      Math.round((a.nextReviewAt - b.nextReviewAt)/1000) + " 秒差");

  Date.now = realNow;
  R.提示 = toasts.slice(0, 3);
  R.结论 = bad.length ? "有失败" : "全绿";
  return {通过: ok.length, 失败: bad.length, 失败明细: bad, 数据: R};
})();
