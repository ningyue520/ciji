/* 短语索引与队列 · P1
   ------------------------------------------------------------------
   纯逻辑，无 DOM 依赖。Node 里 require 可直接跑，浏览器里 <script> 加载挂到
   window.PhIndex。**不碰任何词条数据**，只读 WN_PH（编译产物）和
   PH_ORDER（`短语模式/_ph_order.js`，人工排序表）。

   产出：
     rows        全库条目（去重后），每条 { key, head, gid, lk, arr, rank, tier }
     byHead[gid] 同族条目（按短语首词，不是库 key）
     byKey       单词详情页要用的：库 key -> 条目（保持原库语义）
     modeA       一条长队（全库按 rank 升序）
     modeB       先族后长尾（T1/T2 按首词聚族，族间按族内最优 rank；T3/T4 直接按 rank）

   两个容易搞错的点：
   1. WN_PH 的 key ≠ 短语首词。库按「被加粗的实词」分组，`take care of` 在 care 下、
      `at least` 在 least 下。所以 head 必须自己按首词算，不能直接拿 lk 当族名。
      详情页的「同族」也用 head —— 用户看 take care of，想看的是 take 族，不是 care 族。
   2. rank 分档是「模式 A 的顺序」，不是「分数」。档位之间留了一万的间隔，
      以后想往 T1 里插新条目，不用重算 T2/T3/T4。
*/
(function (root) {
  "use strict";

  /* 低价值条目沉底：裸词、纯名词词组（a shop assistant）、超长句、模板型（apologize to sb for sth）。
     数据保留 —— 单词详情页里它们是有用的搭配；只是不该出现在卡片流前半段。 */
  const BARE = 90000;
  /* 档位基数 */
  const T1_TOP = 10000;   /* T1 前 40 条跨词头 */
  const T1_ROT = 11000;   /* T1 其余，按首词轮转 */
  const T2_ROT = 20000;   /* T2，按首词轮转 */
  const T3_REF = 30000;   /* 619 条权威清单里剩下的 */
  const T4_AUTO = 40000;  /* 兜底 */

  function norm(s) {
    return String(s == null ? "" : s)
      .replace(/\*\*/g, "")
      .replace(/[\u2018\u2019]/g, "'")
      .replace(/\s+/g, " ")
      .trim()
      .toLowerCase();
  }

  function headOf(key) {
    return norm(key).split(" ")[0];
  }

  /* 按首词分桶后轮转：look[0], take[0], get[0], ... look[1], take[1], ...
     目的：模式 A 不能变成「第 5 天全 look、第 6 天全 take」，
     那跟模式 B 没区别了。 */
  function rotate(clusters) {
    const buckets = new Map();
    for (const k of Object.keys(clusters || {})) {
      const arr = clusters[k];
      if (!Array.isArray(arr)) continue;
      for (const p of arr) {
        const h = headOf(p);
        if (!buckets.has(h)) buckets.set(h, []);
        buckets.get(h).push(p);
      }
    }
    const names = [...buckets.keys()];
    const arrs = names.map((n) => buckets.get(n));
    const out = [];
    let idx = 0;
    let alive = true;
    while (alive) {
      alive = false;
      for (const a of arrs) {
        if (idx < a.length) {
          out.push(a[idx]);
          alive = true;
        }
      }
      idx++;
    }
    return out;
  }

  function build(PH, ORDER, opts) {
    ORDER = ORDER || {};
    opts = opts || {};
    const PAGE = opts.page || 10;   /* 每日条数，只用于分组展示 */

    const rows = [];
    const seen = new Set();
    const gidOfHead = new Map();
    const headOfGid = [];
    const byHead = [];
    const byKey = new Map();
    const keyOf = new Map();
    const headRows = new Map();   /* 首词 -> 条目，前缀匹配只在这个桶里找 */

    /* ---------- 第一遍：建条目表 ---------- */
    const libKeys = Object.keys(PH || {});
    for (const lk of libKeys) {
      const arr = PH[lk] || [];
      for (const a of arr) {
        const key = norm(a[0]);
        if (!key) continue;
        const h = headOf(key);
        let gid = gidOfHead.get(h);
        if (gid === undefined) {
          gid = headOfGid.length;
          gidOfHead.set(h, gid);
          headOfGid.push(h);
          byHead.push([]);
        }
        if (seen.has(key)) continue;   /* 全库去重，保留先出现的 */
        seen.add(key);
        const row = { key: key, head: h, gid: gid, lk: lk, arr: a, rank: BARE, tier: 4 };
        rows.push(row);
        keyOf.set(key, row);
        byHead[gid].push(row);
        if (!headRows.has(h)) headRows.set(h, []);
        headRows.get(h).push(row);
        if (!byKey.has(lk)) byKey.set(lk, []);
        byKey.get(lk).push(row);
      }
    }

    /* ---------- 精确 / 前缀 找行 ---------- */
    function findRow(p) {
      const k = norm(p);
      const r = keyOf.get(k);
      if (r) return r;
      /* 长写法：表里写 call on，库里是 call on sb。只在该首词的桶里找
         （全库扫一遍要 140ms，手机上翻三倍）。取最短候选，避免对上
         `as far as i can foresee` 这种例句型长条。 */
      const bucket = headRows.get(k.split(" ")[0]);
      if (!bucket) return null;
      let best = null;
      let bl = 1e9;
      const cap = k.length + 24;
      for (const r2 of bucket) {
        if (r2.key.length > cap) continue;
        if (r2.key.startsWith(k + " ") && r2.key.length < bl) {
          best = r2;
          bl = r2.key.length;
        }
      }
      return best;
    }

    const rankMap = new Map();
    function assign(p, rank) {
      const r = findRow(p);
      if (r && !rankMap.has(r.key)) rankMap.set(r.key, rank);
    }

    /* ---------- T1 / T2 ---------- */
    let i = 0;
    for (const p of (ORDER.t1 && ORDER.t1.top) || []) assign(p, T1_TOP + i++);
    rotate(ORDER.t1 && ORDER.t1.clusters).forEach((p, j) => assign(p, T1_ROT + j));
    rotate(ORDER.t2 && ORDER.t2.clusters).forEach((p, j) => assign(p, T2_ROT + j));

    /* ---------- 低价值判定 ---------- */
    /* 数据留着（详情页当搭配用得上），只是不进卡片流前半段。 */
    const DET = /^(a|an|the|this|that|these|those|my|your|his|her|its|our|their)$/;
    const PREP = /^(to|for|of|in|on|at|with|from|by|about|into|upon|as|than)$/;
    function lowValue(key) {
      const t = key.split(" ");
      if (t.length >= 6) return "长句";
      if (DET.test(t[0]) && t.length >= 3) {
        for (let i = 1; i < t.length; i++) if (PREP.test(t[i])) return "";
        return "名词词组";
      }
      if (t.length >= 5 && /\b(sb|sth)\b/.test(key)) return "模板";
      return "";
    }

    /* ---------- T3：权威清单里剩下的 ---------- */
    /* ref 是按 A-Z 抄的，本身没有频次含义，所以这里按首词打散。
       为什么按首词、不按末词：清单里 `die out / cut out / dry out / let out / burn out`
       是连着抄的，按末词分会变成「十天全是 X out」；按首词分则同族相邻
       （die out / die off / die down 挨着，正好对比），不同族交替。 */
    const refRows = [];
    for (const p of ORDER.ref || []) {
      const r = findRow(p);
      if (!r || rankMap.has(r.key)) continue;
      if (lowValue(r.key)) continue;
      if (!refRows.some((x) => x.key === r.key)) refRows.push(r);
    }
    (function rotateByHead() {
      const byHead = new Map();
      for (const r of refRows) {
        if (!byHead.has(r.head)) byHead.set(r.head, []);
        byHead.get(r.head).push(r);
      }
      const arrs = [...byHead.values()];
      const out = [];
      let idx = 0;
      let alive = true;
      while (alive) {
        alive = false;
        for (const a of arrs) {
          if (idx < a.length) {
            out.push(a[idx]);
            alive = true;
          }
        }
        idx++;
      }
      refRows.length = 0;
      for (const r of out) refRows.push(r);
    })();
    refRows.forEach((r, j) => rankMap.set(r.key, T3_REF + j));

    /* ---------- T4：兜底 ---------- */
    const pw = ORDER.partW || {};
    function partScore(key) {
      const t = key.split(" ");
      if (t.length < 2) return 0;
      const s = pw[t[1]] || pw[t[t.length - 1]] * 0.5 || 0;
      return s + Math.max(0, 60 - (t.length - 2) * 30);
    }
    const coreHeads = new Set();
    for (const k of rankMap.keys()) coreHeads.add(headOf(k));

    rows.forEach((r) => {
      if (rankMap.has(r.key)) r.rank = rankMap.get(r.key);
    });

    const freqOf = typeof opts.freqOf === "function" ? opts.freqOf : function () { return NaN; };
    function headFreq(h) {
      const f = freqOf(h);
      if (!isFinite(f) || f <= 0) return 0;
      return Math.max(0, 200 - Math.log10(f) * 55);
    }

    const rest = [];
    const sink = [];
    for (const r of rows) {
      if (rankMap.has(r.key)) continue;
      if (r.key === norm(r.lk)) { sink.push(r); r.sink = "裸词"; continue; }
      const why = lowValue(r.key);
      if (why) { sink.push(r); r.sink = why; continue; }
      rest.push(r);
    }
    /* 先算分再排：比较函数里反复 split 会让 1 万条排到 100ms+ */
    const scored = rest.map((r) => ({
      r: r,
      s: partScore(r.key) + headFreq(r.head) + (coreHeads.has(r.head) ? 200 : 0)
    }));
    scored.sort((a, b) => b.s - a.s || a.r.key.length - b.r.key.length);
    scored.forEach((o, j) => (o.r.rank = T4_AUTO + j));
    sink.forEach((r, j) => (r.rank = BARE + j));

    /* 档位标签 */
    rows.forEach((r) => {
      r.tier = r.rank >= BARE ? 9 : r.rank >= T4_AUTO ? 4 : r.rank >= T3_REF ? 3 : r.rank >= T2_ROT ? 2 : 1;
    });

    /* ---------- 模式 A：一条长队 ---------- */
    const modeA = rows.slice().sort((a, b) => a.rank - b.rank || (a.key < b.key ? -1 : 1));

    /* ---------- 模式 B：族内连续 ---------- */
    /* 只对 T1/T2 聚族。实测 T1/T2 里最大的族 35 条（in 35 / make 33 / take 31 / be 31），
       3.5 天一族，不用切片。T3/T4 里 take 族有 100 多条，全聚起来就是连背十天，
       所以长尾**不聚族**，直接按 rank 接在后面。 */
    const coreRows = modeA.filter((r) => r.tier <= 2);
    const tailRows = modeA.filter((r) => r.tier > 2);
    const gmap = new Map();
    for (const r of coreRows) {
      if (!gmap.has(r.head)) gmap.set(r.head, []);
      gmap.get(r.head).push(r);
    }
    const gs = [...gmap.entries()]
      .map(([h, arr]) => ({ head: h, arr: arr, best: arr[0].rank }))
      .sort((a, b) => a.best - b.best);
    const modeB = [];
    for (const g of gs) for (const r of g.arr) modeB.push(r);
    for (const r of tailRows) modeB.push(r);

    /* ---------- 分天 ---------- */
    function days(queue, page) {
      page = page || PAGE;
      const out = [];
      for (let i = 0; i < queue.length; i += page) out.push(queue.slice(i, i + page));
      return out;
    }

    return {
      rows: rows,
      byHead: byHead,
      headOfGid: headOfGid,
      gidOfHead: gidOfHead,
      byKey: byKey,
      keyOf: keyOf,
      coreHeads: coreHeads,
      modeA: modeA,
      modeB: modeB,
      groups: gs,
      days: days,
      stats: function () {
        const t = { 1: 0, 2: 0, 3: 0, 4: 0, 9: 0 };
        const sinkWhy = {};
        for (const r of rows) {
          t[r.tier]++;
          if (r.sink) sinkWhy[r.sink] = (sinkWhy[r.sink] || 0) + 1;
        }
        return {
          total: rows.length,
          heads: headOfGid.length,
          t1: t[1], t2: t[2], t3: t[3], t4: t[4], bare: t[9],
          core: t[1] + t[2],
          groups: gs.length,
          sinkWhy: sinkWhy,
          biggest: gs.length ? gs.slice().sort((a, b) => b.arr.length - a.arr.length)[0] : null
        };
      }
    };
  }

  const api = { build: build, norm: norm, headOf: headOf, rotate: rotate };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.PhIndex = api;
})(typeof window !== "undefined" ? window : globalThis);
