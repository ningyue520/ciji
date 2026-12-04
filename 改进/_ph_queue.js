/* 队列预览 CLI：node 改进/_ph_queue.js [A|B] [天数]
   ------------------------------------------------------------------
   只读。打印模式 A / 模式 B 的取词顺序，按每天 PAGE 条分块。
*/
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "下方中文释义版", "源码");
const PI = require(path.join(__dirname, "_ph_index.js"));

function load(full, expr) {
  const code = fs.readFileSync(full, "utf8");
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__v=(" + expr + ");", ctx);
  return ctx.__v;
}

const PH = load(path.join(SRC, "wordnote_ph.js"), "typeof WN_PH!=='undefined'?WN_PH:window.WN_PH");
const ORDER = load(path.join(ROOT, "短语模式", "_ph_order.js"), "window.PH_ORDER");
const BOOKS = load(path.join(SRC, "wordnote_books.js"), "window.WORD_BOOKS");

/* 首词词频：四册里出现的最小 freq（越小越常用）。T4 兜底排序要用。 */
const FREQ = new Map();
for (const lv of ["gk", "cet4", "cet6", "ky"]) {
  for (const o of BOOKS[lv] || []) {
    const w = String(o.word).toLowerCase();
    const f = typeof o.freq === "number" ? o.freq : 99999;
    if (!FREQ.has(w) || FREQ.get(w) > f) FREQ.set(w, f);
  }
}

const PAGE = 10;
const idx = PI.build(PH, ORDER, { page: PAGE, freqOf: (w) => FREQ.get(w) });
const S = idx.stats();

const mode = (process.argv[2] || "A").toUpperCase();
const nDay = parseInt(process.argv[3] || "12", 10);

console.log("=== 索引 ===");
console.log("条目 " + S.total + " ｜ 全库首词族 " + S.heads + " ｜ T1/T2 族 " + S.groups);
console.log("T1 " + S.t1 + " ｜ T2 " + S.t2 + " ｜ T3 " + S.t3 + " ｜ T4 " + S.t4 + " ｜ 沉底 " + S.bare);
if (S.sinkWhy) {
  const why = Object.keys(S.sinkWhy).map((k) => k + " " + S.sinkWhy[k]).join(" ｜ ");
  console.log("沉底构成：" + why);
}
if (S.biggest) console.log("最大族：" + S.biggest.head + " " + S.biggest.arr.length + " 条");
console.log("");

const q = mode === "B" ? idx.modeB : idx.modeA;
const d = idx.days(q, PAGE);

console.log("=== 模式 " + mode + "（每天 " + PAGE + " 条）前 " + nDay + " 天 ===");
for (let i = 0; i < Math.min(nDay, d.length); i++) {
  const items = d[i].map((r) => r.key);
  console.log("D" + String(i + 1).padStart(2, "0") + "  " + items.join(" · "));
}

console.log("");
console.log("=== 模式 B 前 20 族 ===");
idx.groups.slice(0, 20).forEach((g, i) => {
  console.log(
    "%s %s（%d 条）　%s",
    String(i + 1).padStart(2, " "),
    g.head.padEnd(8),
    g.arr.length,
    g.arr.slice(0, 3).map((r) => r.key).join(" / ")
  );
});

if (process.argv.includes("--check")) {
  console.log("");
  console.log("=== 一致性抽检 ===");
  const bad = [];
  for (const r of idx.rows) {
    if (r.rank < 0) bad.push(r.key);
  }
  console.log("rank 异常：", bad.length);
  const overlap = idx.modeA.length === idx.modeB.length;
  console.log("两种模式条目数一致：", overlap, "(", idx.modeA.length, "/", idx.modeB.length, ")");
  const setA = new Set(idx.modeA.map((r) => r.key));
  let diff = 0;
  for (const r of idx.modeB) if (!setA.has(r.key)) diff++;
  console.log("模式 B 有而 A 没有：", diff);
  const bareTop = idx.modeA.slice(0, 300).filter((r) => r.key === r.head).length;
  console.log("前 300 条里裸词数：", bareTop);
}

/* ---------- 导出 md ---------- */
if (process.argv.includes("--md")) {
  const out = path.join(ROOT, "短语模式", "21_队列预览_P1.md");
  const L = [];
  const push = (s) => L.push(s === undefined ? "" : s);

  push("# P1 队列预览：两种排序模式");
  push("");
  push("> 由 `改进/_ph_queue.js --md` 生成，不要手改。改顺序请改 `短语模式/_ph_order.js` 后重跑。");
  push("");
  push("## 一、索引规模");
  push("");
  push("| 项 | 数 |");
  push("|---|---:|");
  push("| 全库条目（去重后） | " + S.total + " |");
  push("| 短语首词族（全库） | " + S.heads + " |");
  push("| T1 必考 | " + S.t1 + " |");
  push("| T2 常见 | " + S.t2 + " |");
  push("| T3 权威清单兜底 | " + S.t3 + " |");
  push("| T4 自动排序 | " + S.t4 + " |");
  push("| 沉底（不进前半段） | " + S.bare + " |");
  push("");
  if (S.sinkWhy) {
    push("沉底构成：" + Object.keys(S.sinkWhy).map((k) => "**" + k + "** " + S.sinkWhy[k] + " 条").join("　·　") + "。");
    push("");
    push("> 沉底不等于删除。`a shop assistant` 这类在单词详情页里是有用的搭配，只是不该占短语卡片的位置。");
    push("");
  }

  push("## 二、模式 A（常考优先）");
  push("");
  push("全库排成一条长队，相邻两条通常来自不同词头。前 " + nDay + " 天：");
  push("");
  const dA = idx.days(idx.modeA, PAGE);
  for (let i = 0; i < Math.min(nDay, dA.length); i++) {
    push("**D" + String(i + 1).padStart(2, "0") + "**　" + dA[i].map((r) => r.key).join(" · "));
    push("");
  }

  push("## 三、模式 B（同族成组）");
  push("");
  push("T1/T2 按短语首词聚族，族内连续，族间按族内最优排名；T3/T4 长尾直接接在后面。前 " + nDay + " 天：");
  push("");
  const dB = idx.days(idx.modeB, PAGE);
  for (let i = 0; i < Math.min(nDay, dB.length); i++) {
    push("**D" + String(i + 1).padStart(2, "0") + "**　" + dB[i].map((r) => r.key).join(" · "));
    push("");
  }

  push("### 族的顺序（共 " + idx.groups.length + " 族）");
  push("");
  push("| # | 族 | 条数 | 前两条 |");
  push("|---:|---|---:|---|");
  idx.groups.forEach((g, i) => {
    push(
      "| " + (i + 1) + " | " + g.head + " | " + g.arr.length + " | " +
      g.arr.slice(0, 2).map((r) => r.key).join(" / ") + (g.arr.length > 2 ? " …" : "") + " |"
    );
  });
  push("");
  push("> 规模最大的族：" + (S.biggest ? "**" + S.biggest.head + " " + S.biggest.arr.length + " 条**" : "—") +
    "，最多 4 天背完一族。**不需要切片**——之前担心的「take 106 条」是全库总数，T1/T2 里 take 只有 31 条。");
  push("");

  push("## 四、两模式对照（同一批内容，两种顺序）");
  push("");
  push("| 天 | 模式 A 开头 5 条 | 模式 B 开头 5 条 |");
  push("|---|---|---|");
  const k = Math.min(6, dA.length, dB.length);
  for (let i = 0; i < k; i++) {
    push(
      "| D" + String(i + 1).padStart(2, "0") + " | " +
      dA[i].slice(0, 5).map((r) => r.key).join(" · ") + " | " +
      dB[i].slice(0, 5).map((r) => r.key).join(" · ") + " |"
    );
  }
  push("");

  push("## 五、各档位边界");
  push("");
  push("| 位置 | 档 | 条目 |");
  push("|---:|---|---|");
  const marks = [0, S.t1 - 1, S.t1, S.t1 + S.t2 - 1, S.t1 + S.t2, S.t1 + S.t2 + S.t3 - 1,
                 S.t1 + S.t2 + S.t3, S.t1 + S.t2 + S.t3 + 200, S.total - 1];
  for (const m of marks) {
    const r = idx.modeA[m];
    if (r) push("| 第 " + (m + 1) + " 条 | T" + r.tier + (r.sink ? "（" + r.sink + "）" : "") + " | " + r.key + " |");
  }
  push("");

  fs.writeFileSync(out, L.join("\n") + "\n", "utf8");
  console.log("\n已写出 " + out + "（" + L.length + " 行）");
}
