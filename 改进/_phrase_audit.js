/* 短语模块 · 只读审计脚本（不改任何数据）
 *
 * 用法：
 *   node 改进/_phrase_audit.js
 *   node 改进/_phrase_audit.js --list      # 附带待清理清单
 *
 * 关键口径：
 *   raw   = WN_PH 里的全部行
 *   bare  = “短语”其实就是父词本身（如 take 下只有 **take**），不算短语
 *   valid = raw - bare，真正可背的短语
 */
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "下方中文释义版", "源码");
const LEVELS = ["gk", "cet4", "cet6", "ky"];

function loadJS(file, expr) {
  const code = fs.readFileSync(path.join(SRC, file), "utf8");
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__v=(" + expr + ");", ctx, { filename: file });
  return ctx.__v;
}

const PH = loadJS("wordnote_ph.js", "typeof WN_PH!=='undefined'?WN_PH:window.WN_PH");
const EG = loadJS("wordnote_eg.js", "typeof WN_EG!=='undefined'?WN_EG:window.WN_EG");
const BOOKS = loadJS("wordnote_books.js", "window.WORD_BOOKS");

const norm = s => String(s || "").replace(/\*\*/g, "").toLowerCase().replace(/\s+/g, " ").trim();
const tok = s => norm(s).split(" ").filter(Boolean).length;
const isBare = (w, a) => norm(a[0]) === norm(w);

/* ---------- 1. raw / valid / bare ---------- */
const all = [], valid = [], bare = [];
for (const [w, arr] of Object.entries(PH)) {
  for (const a of arr) {
    const rec = { w, key: norm(a[0]), a, bare: isBare(w, a) };
    all.push(rec);
    (rec.bare ? bare : valid).push(rec);
  }
}
const uniqueValid = new Set(valid.map(x => x.key));

/* ---------- 2. 词覆盖 ---------- */
const wordLevel = new Map();
for (const lv of LEVELS) {
  for (const w of BOOKS[lv] || []) {
    const k = String(w.word).toLowerCase();
    if (!wordLevel.has(k)) wordLevel.set(k, new Set());
    wordLevel.get(k).add(lv);
  }
}
const union4 = [...wordLevel.keys()];
const wordsWithAny = union4.filter(w => (PH[w] || []).length);
const wordsWithReal = union4.filter(w => (PH[w] || []).some(a => !isBare(w, a)));

const perBook = {};
for (const lv of LEVELS) {
  let raw = 0, real = 0, anyWords = 0, realWords = 0;
  for (const w of BOOKS[lv] || []) {
    const k = String(w.word).toLowerCase();
    const arr = PH[k] || [];
    if (arr.length) anyWords++;
    if (arr.some(a => !isBare(k, a))) realWords++;
    for (const a of arr) {
      raw++;
      if (!isBare(k, a)) real++;
    }
  }
  perBook[lv] = { words: (BOOKS[lv] || []).length, anyWords, realWords, raw, real };
}

/* ---------- 3. 核心层（只数 valid） ---------- */
const coreSets = {};
for (const lv of LEVELS) {
  const top = (BOOKS[lv] || []).slice()
    .sort((x, y) => (x.freq ?? 1e9) - (y.freq ?? 1e9))
    .slice(0, 1000);
  const set = new Set();
  for (const w of top) {
    const k = String(w.word).toLowerCase();
    for (const a of PH[k] || []) {
      if (isBare(k, a)) continue;
      if (a[5] === "词典" || a[1] === "idiom" || tok(a[0]) <= 3) set.add(norm(a[0]));
    }
  }
  coreSets[lv] = set;
}
const coreUnion = new Set();
Object.values(coreSets).forEach(s => s.forEach(x => coreUnion.add(x)));

/* ---------- 4. 类型 / 来源 / 长度（只数 valid） ---------- */
const typeCanon = { v: 0, n: 0, adj: 0, idiom: 0, other: 0 };
const src = {};
const lens = [];
let withEg = 0, withZh = 0, withCn = 0;
for (const { a } of valid) {
  const t = String(a[1] || "");
  if (t === "idiom") typeCanon.idiom++;
  else {
    const first = t.split("/")[0];
    if (["v.", "vt.", "vi."].includes(first)) typeCanon.v++;
    else if (first === "n.") typeCanon.n++;
    else if (first === "adj." || first === "a.") typeCanon.adj++;
    else typeCanon.other++;
  }
  src[a[5] || "(空)"] = (src[a[5] || "(空)"] || 0) + 1;
  lens.push(tok(a[0]));
  if (a[3]) withEg++;
  if (a[4]) withZh++;
  if (a[2]) withCn++;
}
lens.sort((a, b) => a - b);
const q = p => lens[Math.floor((lens.length - 1) * p)];

/* ---------- 5. 脏数据 ---------- */
const punct = valid.filter(x => /[,.!?;:]/.test(x.key) && x.a[1] !== "idiom");
const longFree = valid.filter(x => tok(x.a[0]) >= 5 && x.a[1] !== "idiom");
const selfEg = valid.filter(x => x.key === norm(x.a[3]));

/* ---------- 6. WN_EG 可补例句（只数 valid） ---------- */
const egSents = {};
for (const [w, arr] of Object.entries(EG)) {
  egSents[w] = [];
  for (const s of arr) for (const e of s[3] || []) egSents[w].push(norm(e[0]));
}
let egHit = 0, egMulti = 0, egSame = 0;
for (const { w, key, a } of valid) {
  const ss = egSents[w] || [];
  const found = ss.filter(s => s.includes(key));
  if (found.length) { egHit++; if (found.length > 1) egMulti++; }
  if (a[3] && ss.includes(norm(a[3]))) egSame++;
}
let egTotal = 0;
for (const v of Object.values(EG)) for (const s of v) egTotal += (s[3] || []).length;

/* ---------- 7. 高频动词抽查 ---------- */
const HOT = ["look", "break", "take", "make", "put", "turn", "get", "give", "go", "come", "set", "bring", "run", "call", "hold", "keep", "cut", "fall", "carry", "pick"];
const hot = HOT.map(w => {
  const arr = PH[w] || [];
  const v = arr.filter(a => !isBare(w, a));
  return { w, raw: arr.length, bare: arr.length - v.length, valid: v.length,
    phrases: v.map(a => norm(a[0])) };
});

/* ---------- 8. 常见动词短语抽查清单 ----------
 * 说明：这不是官方大纲，是人工列的“高频考点”抽查表（246 条），
 * 用来衡量“动词+小品词”这一类到底缺多少，不用于声称覆盖率。 */
const CHECK = {
  look: ["look at","look for","look up","look down","look into","look out","look over","look through","look around","look back","look ahead","look forward to","look up to","look down on","look like","look as if","look after","look in on"],
  break: ["break up","break out","break off","break through","break away","break even","break in","break down","break into","break loose","break the ice","break the law","break a record","break a habit","break the news","break a promise","break one's heart","break a leg"],
  take: ["take off","take on","take up","take over","take in","take out","take after","take back","take down","take apart","take away","take place","take part in","take care of","take advantage of","take into account","take for granted","take it easy","take turns"],
  make: ["make up","make out","make for","make it","make of","make off","make over","make up for","make up one's mind","make sure","make sense","make a difference","make progress","make friends","make money","make a decision","make an effort","make the most of"],
  put: ["put on","put off","put up","put up with","put down","put away","put forward","put out","put through","put aside","put back","put together","put into practice","put an end to"],
  turn: ["turn on","turn off","turn up","turn down","turn out","turn in","turn into","turn over","turn around","turn back","turn to","turn away"],
  get: ["get up","get on","get off","get to","get over","get through","get along","get away","get back","get in","get out","get down to","get rid of","get in touch with","get used to","get ready for"],
  give: ["give up","give in","give out","give away","give back","give off","give over","give way to","give rise to","give birth to","give a hand"],
  go: ["go on","go out","go up","go down","go over","go through","go back","go away","go off","go in for","go without","go through with","go along with"],
  come: ["come from","come back","come true","come up","come out","come in","come on","come over","come across","come down with","come up with","come along","come apart","come into effect"],
  run: ["run out of","run into","run away","run after","run over","run through","run up","run down","run across","run for"],
  set: ["set up","set off","set out","set about","set aside","set back","set down","set in","set on","set to","set free"],
  bring: ["bring up","bring about","bring back","bring down","bring in","bring off","bring out","bring over","bring through","bring forward"],
  call: ["call off","call on","call for","call up","call back","call in","call out","call away","call upon","call it a day"],
  hold: ["hold on","hold up","hold out","hold off","hold back","hold down","hold in","hold to","hold with"],
  keep: ["keep up","keep on","keep off","keep out","keep away","keep back","keep down","keep in touch","keep an eye on","keep a secret","keep doing"],
  cut: ["cut down","cut off","cut up","cut out","cut in","cut across","cut back","cut short"],
  fall: ["fall in love","fall behind","fall down","fall apart","fall back on","fall for","fall into","fall off","fall out","fall through","fall over"],
  carry: ["carry out","carry on","carry away","carry off","carry over","carry through","carry forward"],
  pick: ["pick up","pick out","pick off","pick on","pick over","pick apart"],
};
const present = new Set(valid.map(x => x.key));
let checkTotal = 0, checkHit = 0;
const checkRows = Object.entries(CHECK).map(([v, arr]) => {
  const miss = arr.filter(p => !present.has(norm(p)));
  checkTotal += arr.length;
  checkHit += arr.length - miss.length;
  return { v, total: arr.length, hit: arr.length - miss.length, miss };
});

/* ---------- 输出 ---------- */
const pct = (a, b) => (a / b * 100).toFixed(1) + "%";
console.log("== 短语模块审计（只读）==");
console.log(`原始行: ${all.length} | 真短语(valid): ${valid.length} | 裸词占位(bare): ${bare.length} (${pct(bare.length, all.length)})`);
console.log(`valid 去重: ${uniqueValid.size} | 覆盖词: ${Object.keys(PH).length}`);
console.log(`四册并集: ${union4.length} | 有任意行: ${wordsWithAny.length} (${pct(wordsWithAny.length, union4.length)}) | 有真短语: ${wordsWithReal.length} (${pct(wordsWithReal.length, union4.length)})`);
console.log(`valid 带例句: ${withEg} | 带译文: ${withZh} | 带中文: ${withCn}`);

console.log("\n按册（真短语口径）:");
for (const lv of LEVELS) {
  const b = perBook[lv];
  console.log(`  ${lv}: 词 ${b.words}，有真短语 ${b.realWords} (${pct(b.realWords, b.words)})，valid 行 ${b.real}`);
}

console.log("\n核心层（每册 freq 前 1000 词 + 词典/习语/≤3 词，不含裸词）:");
for (const lv of LEVELS) console.log(`  ${lv}: ${coreSets[lv].size}`);
console.log("  四册并集:", coreUnion.size);

console.log("\n类型(归并):", JSON.stringify(typeCanon));
console.log("来源:", JSON.stringify(src));
console.log(`词数 p50/p90/p95/max: ${q(0.5)}/${q(0.9)}/${q(0.95)}/${lens[lens.length - 1]} | ≥5 词: ${lens.filter(x => x >= 5).length}`);

console.log("\n脏数据（valid 内）:");
console.log("  含标点且非习语:", punct.length);
console.log("  ≥5 词且非习语:", longFree.length);
console.log("  短语==例证整句:", selfEg.length);
console.log("  裸词占位:", bare.length, "| 只有裸词的父词:", Object.keys(PH).filter(w => (PH[w] || []).every(a => isBare(w, a))).length);

console.log(`\nWN_EG: ${egTotal} 句 | valid 可命中同形: ${egHit} (${pct(egHit, valid.length)}) | 不止一句: ${egMulti} | 与自带例证同句: ${egSame}`);

console.log("\n高频动词抽查（raw / bare / valid）:");
for (const h of hot) console.log(`  ${h.w.padEnd(7)} ${String(h.raw).padStart(2)} / ${String(h.bare).padStart(2)} / ${String(h.valid).padStart(2)}  ${h.phrases.join(" · ")}`);

console.log(`\n常见动词短语抽查（人工清单 ${checkTotal} 条，不是官方大纲）:`);
console.log(`  命中 ${checkHit}/${checkTotal} = ${pct(checkHit, checkTotal)}`);
if (process.argv.includes("--coverage")) {
  console.log("\n-- 分动词缺口 --");
  for (const r of checkRows) {
    console.log(`  ${r.v.padEnd(7)} ${r.hit}/${r.total}${r.miss.length ? "  缺: " + r.miss.join(", ") : ""}`);
  }
} else {
  console.log("  " + checkRows.map(r => `${r.v} ${r.hit}/${r.total}`).join(" | "));
  console.log("  （加 --coverage 可看每个动词缺哪些）");
}

if (process.argv.includes("--list")) {
  console.log("\n-- 待清理清单 --");
  console.log("[含标点]"); punct.forEach(x => console.log("  " + x.w + " | " + x.key));
  console.log("[长自由组合]"); longFree.forEach(x => console.log("  " + x.w + " | " + x.key));
  console.log("[裸词占位前 100]"); bare.slice(0, 100).forEach(x => console.log("  " + x.w + " | " + x.key));
}