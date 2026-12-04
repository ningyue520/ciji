/* 校验 短语模式/_ph_order.js 与库的一致性 + 生成排序预览表

   用法：
     node 改进/_ph_order_check.js          只校验
     node 改进/_ph_order_check.js --md     校验并生成 短语模式/19_排序预览_T1T2.md

   两种队列的生成方式（也是运行时要用的同一套逻辑）：
     模式 A = t1.top → 轮转交错(t1.clusters) → 轮转交错(t2.clusters)
     模式 B = 按组名分组（簇名优先，top 里的按首词），组内按排名，组间按组内最优

   三种命中情况：
     精确  —— 库里就有
     前缀  —— 库里是带补语的长写法（call on sb / get in touch with），用长写法那条
     缺失  —— 库里真没有（运行时会跳过，补采后自动生效）
*/
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "下方中文释义版", "源码");
const ORDER_FILE = path.join(ROOT, "短语模式", "_ph_order.js");

function loadJS(file, expr) {
  const code = fs.readFileSync(file, "utf8");
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__v=(" + expr + ");", ctx);
  return ctx.__v;
}

const PH = loadJS(path.join(SRC, "wordnote_ph.js"), "typeof WN_PH!=='undefined'?WN_PH:window.WN_PH");
const ORD = loadJS(ORDER_FILE, "window.PH_ORDER");

const norm = s => String(s || "")
  .replace(/\*\*/g, "")
  .replace(/[\u2018\u2019\u02bc]/g, "'")
  .toLowerCase()
  .replace(/\s+/g, " ")
  .trim();

/* 全库索引 */
const where = new Map(), keysSorted = [];
for (const head of Object.keys(PH)) {
  for (const a of PH[head]) {
    const k = norm(a[0]);
    if (!where.has(k)) { where.set(k, []); keysSorted.push(k); }
    where.get(k).push(head);
  }
}

/* 轮转交错：每个桶各取第 1 条、再各取第 2 条…… */
function roundRobin(clusters) {
  const names = Object.keys(clusters);
  const out = [], group = [];
  let i = 0, alive = true;
  while (alive) {
    alive = false;
    for (const n of names) {
      const arr = clusters[n];
      if (i < arr.length) { out.push(arr[i]); group.push(n); alive = true; }
    }
    i++;
  }
  return { list: out, group };
}

/* 展开成两条队列 */
const t1rr = roundRobin(ORD.t1.clusters);
const t2rr = roundRobin(ORD.t2.clusters);
const t1List = ORD.t1.top.concat(t1rr.list);
const t1Group = ORD.t1.top.map(w => w.split(" ")[0]).concat(t1rr.group);
const t2List = t2rr.list;
const t2Group = t2rr.group;

const A_LIST = t1List.concat(t2List);
const A_GROUP = t1Group.concat(t2Group);

/* 命中分类 */
function classify(raw) {
  const k = norm(raw);
  if (where.has(k)) return { kind: "exact", key: k, heads: where.get(k) };
  const cands = keysSorted.filter(x => x.startsWith(k + " ") && x.length <= k.length + 24);
  if (cands.length) {
    cands.sort((a, b) => a.length - b.length);
    return { kind: "prefix", key: cands[0], raw: k, heads: where.get(cands[0]) };
  }
  return { kind: "miss", key: k };
}

const rows = A_LIST.map((raw, i) => ({
  rank: i + 1, raw: norm(raw), group: A_GROUP[i],
  tier: i < t1List.length ? "T1" : "T2",
  ...classify(raw)
}));

const seen = new Set(), dup = [];
for (const r of rows) { if (seen.has(r.raw)) dup.push(r.raw); seen.add(r.raw); }

const stat = t => {
  const rs = rows.filter(r => r.tier === t);
  return {
    n: rs.length,
    hit: rs.filter(r => r.kind !== "miss").length,
    pre: rs.filter(r => r.kind === "prefix").length,
    miss: rs.filter(r => r.kind === "miss")
  };
};
const s1 = stat("T1"), s2 = stat("T2");
const allMiss = rows.filter(r => r.kind === "miss");

console.log("=== 总览 ===");
console.log("T1 " + s1.n + " 条（命中 " + s1.hit + "，长写法 " + s1.pre + "，缺 " + s1.miss.length + "）");
console.log("T2 " + s2.n + " 条（命中 " + s2.hit + "，长写法 " + s2.pre + "，缺 " + s2.miss.length + "）");
console.log("合计 " + rows.length + " 条，去重后 " + seen.size + (dup.length ? "，重复 " + dup.join(" · ") : ""));
if (allMiss.length) console.log("\n缺失 " + allMiss.length + " 条：" + allMiss.map(r => r.raw).join(" · "));

console.log("\n=== 模式 A 前 20 条（轮转结果）===");
rows.slice(0, 20).forEach(r => console.log(
  "  " + String(r.rank).padStart(3) + ". " + r.raw.padEnd(22) + " [" + r.group + "]" + (r.kind === "miss" ? "  ⚠缺" : "")));

/* ---------- 生成预览表 ---------- */
if (process.argv.includes("--md")) {
  const L = [], push = s => L.push(s);
  const GN = { _prep: "介词短语", _conj: "连词句型", _be: "be 结构", _adv: "短语副词" };
  const gname = g => GN[g] || g;

  push("# 19 · T1/T2 排序预览（草稿，待你抽查）");
  push("");
  push("> 由 `改进/_ph_order_check.js --md` 生成，数据源 `短语模式/_ph_order.js`。");
  push("> **只决定先后，不改任何词条内容。** 你只需要看两件事：顺序对不对、有没有该在里面却漏了的。");
  push("");
  push("## 一、校验结果");
  push("");
  push("| 档 | 条数 | 库内命中 | 其中长写法 | 暂缺 |");
  push("|---|---:|---:|---:|---:|");
  push("| T1 必考 | " + s1.n + " | " + s1.hit + " | " + s1.pre + " | " + s1.miss.length + " |");
  push("| T2 常见 | " + s2.n + " | " + s2.hit + " | " + s2.pre + " | " + s2.miss.length + " |");
  push("| **合计** | **" + rows.length + "** | **" + (s1.hit + s2.hit) + "** | " + (s1.pre + s2.pre) + " | " + allMiss.length + " |");
  push("");
  push("「长写法」= 库里存的是 `call on sb` 这种带补语形式，排序表写裸形式也能对上。");
  push("「暂缺」= 库里真没有，运行时会跳过，补采后自动生效（清单在第五节）。");
  push("");

  push("## 二、模式 A 前 60 条 · 你头 6 天背的就是这些");
  push("");
  push("注意这里已经**轮转交错**过了：T1 前 40 条之后，look / take / get / go / come / make 会交替出现，");
  push("而不是「第 5 天全学 look、第 6 天全学 take」——那正是模式 B 的排法。");
  push("");
  const seq = rows.filter(r => r.kind !== "miss");
  for (let i = 0; i < Math.min(60, seq.length); i += 10) {
    push("**第 " + (i / 10 + 1) + " 天**　" + seq.slice(i, i + 10).map(r => r.raw).join(" · "));
    push("");
  }

  push("## 三、模式 B 的组序 · 先背哪一族");
  push("");
  push("按组名聚块（T1 和 T2 里同名簇自动合并），块间按「块内最好那条的排名」排。");
  push("");
  const gb = new Map();
  seq.forEach(r => {
    if (!gb.has(r.group)) gb.set(r.group, { best: r.rank, first: r.raw, n: 0 });
    gb.get(r.group).n++;
  });
  /* 库内该词头条数：按「短语首词」统计（take care of 也算 take 的，不算 care 的） */
  const headCount = new Map();
  for (const r of seq) {
    const h = r.raw.split(" ")[0];
    headCount.set(h, (headCount.get(h) || 0) + 1);
  }
  const libHeadN = new Map();
  for (const k of keysSorted) {
    const h = k.split(" ")[0];
    libHeadN.set(h, (libHeadN.get(h) || 0) + 1);
  }
  const gs = [...gb.entries()].sort((a, b) => a[1].best - b[1].best);
  push("| 序 | 组 | 表内条数 | 库内该族总数 | 模式 B 会切成几段 | 组内第一条 |");
  push("|---:|---|---:|---:|---|");
  gs.slice(0, 26).forEach(([g, v], i) => {
    const n = libHeadN.get(g) || 0;
    const seg = n > 30 ? Math.ceil(n / 30) : 1;
    push("| " + (i + 1) + " | " + gname(g) + " | " + v.n + " | " + n + " | " + (seg === 1 ? "1 段" : seg + " 段") + " | " + v.first + " |");
  });
  push("");
  push("> 「库内该族总数」按**短语首词**统计，所以 `take care of` 算 take 族、不算 care 族。");
  push("> **这一列暴露了模式 B 最大的问题**：`take` 族 106 条、`make` 108 条、`go` 99 条 —— 不切片的话，");
  push("> 用户会连着十几天都在背 take。所以模式 B 规定：**族内超过 30 条就切片**，切成 `take ①/②/③/④`，");
  push("> 段内仍连续、段与段之间按原顺序衔接，只是把「一段十几天」压到「一段三天」。");
  push("");

  push("## 四、各词头新旧顺序对比");
  push("");
  const idxOf = new Map();
  seq.forEach(r => { if (!idxOf.has(r.raw)) idxOf.set(r.raw, r.rank); });
  push("| 词头 | 现在（乱） | 新顺序（前 8） |");
  push("|---|---|---|");
  const heads = [...new Set(seq.map(r => r.group))].filter(g => PH[g]);
  for (const h of heads) {
    const now = PH[h].map(a => norm(a[0])).filter(x => x !== h).slice(0, 8);
    const neu = PH[h].map(a => norm(a[0]))
      .filter(x => x !== h && idxOf.has(x))
      .sort((a, b) => idxOf.get(a) - idxOf.get(b)).slice(0, 8);
    if (!now.length) continue;
    push("| **" + h + "** | " + now.join(" / ") + " | " + (neu.length ? neu.join(" / ") : "—") + " |");
  }
  push("");

  push("## 五、暂缺条目");
  push("");
  if (allMiss.length === 0) {
    push("**0 条** —— 552 条全部在库里，排序表可以 100% 生效。");
  } else {
    push("下面 " + allMiss.length + " 条库里没有，运行时会跳过（补采后自动生效）：");
    push("");
    push("```");
    const m = allMiss.map(r => r.raw);
    for (let i = 0; i < m.length; i += 6) push(m.slice(i, i + 6).join("  ·  "));
    push("```");
  }
  push("");

  push("## 六、剩下 1.4 万条怎么办");
  push("");
  push("- **T3**：627 条权威清单里、不在 T1/T2 的，按词频排在第 " + (rows.length + 1) + " 名往后。");
  push("- **T4**：其余按「首词常考度 → 词长（2 词优先）→ 裸词沉底」自动排。");
  push("- 这两档不用你一条条过。T1/T2 这 " + rows.length + " 条对了，前面就不会离谱。");
  push("");

  push("## 附录 · 完整 " + seq.length + " 条（模式 A，按天切）");
  push("");
  push("每天 10 条，共 " + Math.ceil(seq.length / 10) + " 天。抽查就翻这里：哪条想往前挪、哪条根本不该在，直接报编号或短语。");
  push("");
  for (let i = 0; i < seq.length; i += 10) {
    const day = Math.floor(i / 10) + 1;
    const chunk = seq.slice(i, i + 10).map(r => r.raw);
    push("**D" + String(day).padStart(2, "0") + "**　" + chunk.join(" · "));
    push("");
  }

  const out = path.join(ROOT, "短语模式", "19_排序预览_T1T2.md");
  fs.writeFileSync(out, L.join("\n") + "\n", "utf8");
  console.log("\n已生成 " + path.relative(ROOT, out));
}
