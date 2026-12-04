/* 读 `短语模式/10_网络权威清单_原始采集.md`，与短语库比对（只读）
   用法：node 改进/_check_ref_all.js [--md]
   口径：原名精确 → 去 sb/sth/one's 占位词 → round/around、on/upon 变体 → 动词屈折
*/
const fs = require("fs");
const vm = require("vm");
const path = require("path");
const ROOT = path.join(__dirname, "..");

const code = fs.readFileSync(path.join(ROOT, "下方中文释义版", "源码", "wordnote_ph.js"), "utf8");
const ctx = { window: {} };
vm.createContext(ctx);
vm.runInContext(code + "\n;globalThis.__v=WN_PH;", ctx);
const PH = ctx.__v;

const norm = s => String(s || "").replace(/\*\*/g, "").replace(/[’‘]/g, "'")
  .toLowerCase().replace(/\s+/g, " ").trim();
const loose = s => norm(s)
  .replace(/\b(sb|sth|somebody|something|one's|oneself|one|sbs)\b/g, "")
  .replace(/\s+/g, " ").trim();

const strict = new Set(), lmap = new Map(), parent = new Map(), headIdx = new Map();
for (const w of Object.keys(PH)) for (const r of PH[w]) {
  const k = norm(r[0]);
  strict.add(k);
  if (!lmap.has(loose(k))) lmap.set(loose(k), k);
  if (!parent.has(k)) parent.set(k, w);
  const h = k.split(" ")[0];
  if (!headIdx.has(h)) headIdx.set(h, new Set());
  headIdx.get(h).add(k);
}

/* 屈折容错：take → took/taken/taking */
const infl = w => {
  const s = new Set([w]);
  if (/e$/.test(w)) s.add(w.slice(0, -1) + "ing");
  s.add(w + "s"); s.add(w + "ed"); s.add(w + "ing"); s.add(w + "d");
  if (/[^aeiou]y$/.test(w)) { s.add(w.slice(0, -1) + "ies"); s.add(w.slice(0, -1) + "ied"); }
  if (/^[a-z]*[aeiou][^aeiou]$/.test(w)) { s.add(w + w.slice(-1) + "ing"); s.add(w + w.slice(-1) + "ed"); }
  return s;
};

const variants = p => {
  const b = loose(p), out = new Set([b]);
  if (/round/.test(b)) out.add(b.replace(/round/g, "around"));
  if (/around/.test(b)) out.add(b.replace(/around/g, "round"));
  if (/upon/.test(b)) out.add(b.replace(/upon/g, "on"));
  if (/ on$/.test(b)) out.add(b.replace(/ on$/, " upon"));
  if (/^be /.test(b)) out.add(b.replace(/^be /, ""));
  return [...out];
};

function find(p) {
  if (strict.has(norm(p))) return { kind: "exact", hit: norm(p) };
  for (const v of variants(p)) if (lmap.has(v)) return { kind: "variant", hit: lmap.get(v) };
  // 屈折：把首词换成屈折形再找
  const t = loose(p).split(" ");
  const firsts = infl(t[0]);
  for (const f of firsts) {
    const cand = [f, ...t.slice(1)].join(" ");
    if (lmap.has(cand)) return { kind: "inflect", hit: lmap.get(cand) };
  }
  return null;
}

const raw = fs.readFileSync(path.join(ROOT, "短语模式", "10_网络权威清单_原始采集.md"), "utf8");
const lines = raw.split("\n");
let group = "未分组";
const rows = [];   // {group, phrase, res}
for (const l0 of lines) {
  const l = l0.trim();
  if (!l) continue;
  if (l.startsWith("## ")) continue;
  if (l.startsWith("# ===")) { group = l.replace(/#+|=+/g, "").trim(); continue; }
  if (l.startsWith("#") || l.startsWith(">") || l.startsWith("-")) continue;
  rows.push({ group, phrase: l, res: find(l) });
}

const byGroup = new Map();
for (const r of rows) {
  if (!byGroup.has(r.group)) byGroup.set(r.group, { all: [], miss: [], varHit: [] });
  const g = byGroup.get(r.group);
  g.all.push(r);
  if (!r.res) g.miss.push(r.phrase);
  else if (r.res.kind !== "exact") g.varHit.push(r.phrase + " ≈ " + r.res.hit);
}

let A = 0, H = 0;
const missAll = new Set();
console.log("=== 网络权威清单覆盖核对（库内真短语 " + strict.size + " 条）===");
for (const [gk, g] of byGroup) {
  const uniq = [...new Set(g.all.map(r => r.phrase))];
  const miss = [...new Set(g.miss)];
  miss.forEach(m => missAll.add(m));
  A += uniq.length; H += uniq.length - miss.length;
  console.log("\n【" + gk + "】" + uniq.length + " 条，命中 " + (uniq.length - miss.length) +
    "（" + (((uniq.length - miss.length) / uniq.length) * 100).toFixed(1) + "%），缺 " + miss.length);
  if (g.varHit.length) console.log("  变体/屈折命中 " + g.varHit.length + " 条（不计缺口）");
  if (miss.length) console.log("  缺：" + miss.join(" · "));
}
console.log("\n=== 总账 ===");
console.log("清单 " + A + " 条（去重后），命中 " + H + "（" + (H / A * 100).toFixed(1) + "%），缺 " + missAll.size);

if (process.argv.includes("--md")) {
  const out = [];
  out.push("# 缺口清单（机器生成，勿手改）\n");
  out.push("清单 " + A + " 条，命中 " + H + "（" + (H / A * 100).toFixed(1) + "%），缺 " + missAll.size + " 条。\n");
  for (const [gk, g] of byGroup) {
    const miss = [...new Set(g.miss)];
    if (!miss.length) continue;
    out.push("\n## " + gk + "（" + miss.length + "）\n");
    out.push(miss.join("\n"));
  }
  const p = path.join(ROOT, "短语模式", "11_缺口明细.md");
  fs.writeFileSync(p, out.join("\n"), "utf8");
  console.log("已写出 " + p);
}
