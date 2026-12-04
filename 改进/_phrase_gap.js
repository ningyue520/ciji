/* 热门短语缺口普查（只读，不改任何数据）
 *
 * 用法：
 *   node 改进/_phrase_gap.js              # 汇总 + 缺失清单
 *   node 改进/_phrase_gap.js --json       # 输出 JSON（供生成报告用）
 *
 * 与 _phrase_audit.js 的区别：
 *   audit 用 246 条抽查做“够不够”的抽样体检；
 *   本脚本用 ~560 条高频清单做“热门短语到底有没有”的普查，逐条给出缺/有。
 *
 * 匹配口径（三重）：
 *   strict : 原名精确匹配（去掉 ** 与多余空格）
 *   loose  : 再去掉 sb / sth / one's / somebody / something / oneself 占位词
 *            + 去掉句首 be / to
 *   两者任一命中即算“库里有”。
 */
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "下方中文释义版", "源码");

function loadJS(file, expr) {
  const code = fs.readFileSync(path.join(SRC, file), "utf8");
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__v=(" + expr + ");", ctx, { filename: file });
  return ctx.__v;
}

const PH = loadJS("wordnote_ph.js", "typeof WN_PH!=='undefined'?WN_PH:window.WN_PH");

const norm = s => String(s || "").replace(/\*\*/g, "").toLowerCase().replace(/\s+/g, " ").trim();
const loose = s => norm(s)
  .replace(/\b(sb|sth|somebody|something|one's|oneself|somebody's)\b/g, "")
  .replace(/^(be|to)\s+/, "")
  .replace(/\s+/g, " ")
  .trim();

/* ---------- 库内索引 ---------- */
const strictSet = new Set();
const looseSet = new Set();
const byHead = new Map();      // 首词 -> [短语]
const bareKeys = new Set();    // 裸词（短语==父词）
let rawRows = 0, validRows = 0;

const PARTICLES = new Set("up out off on in over down through away back into for with about around across by to at after against along apart aside forward round upon towards".split(" "));
const pct = (a, b) => (a / b * 100).toFixed(1) + "%";
const VERB_HEADS = new Set();
let vpRows = 0;                // 库内“动词+小品词”形态的条目数

for (const [w, arr] of Object.entries(PH)) {
  for (const a of arr) {
    rawRows++;
    const k = norm(a[0]);
    if (k === norm(w)) { bareKeys.add(k); continue; }
    validRows++;
    strictSet.add(k);
    looseSet.add(loose(k));
    const head = k.split(" ")[0];
    VERB_HEADS.add(head);
    if (!byHead.has(head)) byHead.set(head, []);
    byHead.get(head).push(k);
    const t = k.split(" ");
    if (t.length >= 2 && PARTICLES.has(t[1])) vpRows++;
  }
}

/* ---------- 高频短语清单（人工列，非官方大纲） ---------- */
const HOT = {
  look: ["at", "for", "up", "down", "into", "out", "over", "through", "around", "round", "back", "ahead", "forward to", "up to", "down on", "like", "as if", "after", "in on", "on", "upon", "out for", "back on"],
  break: ["up", "out", "off", "through", "away", "even", "in", "down", "into", "loose", "the ice", "the law", "a record", "a habit", "the news", "a promise", "a leg", "up with", "out of"],
  take: ["off", "on", "up", "over", "in", "out", "after", "back", "down", "apart", "away", "place", "part in", "care of", "advantage of", "into account", "into consideration", "for granted", "it easy", "turns", "up with", "charge of", "the place of", "a break", "a look", "a walk", "notes", "seriously", "time", "risks", "aback"],
  make: ["up", "out", "for", "it", "of", "off", "over", "into", "up for", "up of", "up to", "up with", "up one's mind", "sure", "sense", "a difference", "a decision", "a living", "a mistake", "friends", "money", "progress", "use of", "the most of", "an effort", "a mess", "the best of", "room for"],
  put: ["on", "off", "up", "up with", "down", "away", "forward", "out", "through", "aside", "back", "together", "across", "by", "in", "into practice", "up to", "an end to", "emphasis on", "blame on", "down to", "over on"],
  turn: ["on", "off", "up", "down", "out", "in", "into", "over", "around", "round", "back", "to", "away", "aside", "up at", "a blind eye", "a deaf ear", "the corner", "one's back on", "upside down"],
  get: ["up", "on", "off", "to", "over", "through", "along", "along with", "away", "back", "in", "out", "down", "down to", "out of", "across", "around", "by", "into", "on with", "together", "up to", "rid of", "in touch with", "used to", "ready for", "in the way", "hold of", "the hang of", "away with"],
  give: ["up", "in", "out", "away", "back", "off", "over", "way to", "rise to", "birth to", "a hand", "a call", "up on", "onto"],
  go: ["on", "out", "up", "down", "over", "through", "back", "away", "off", "in for", "without", "through with", "along with", "along", "about", "after", "ahead", "around", "by", "down with", "for", "into", "round", "to", "together", "under", "up to", "wrong", "against"],
  come: ["from", "back", "true", "up", "out", "in", "on", "over", "across", "down with", "up with", "along", "apart", "into effect", "about", "around", "at", "by", "down", "forward", "into", "off", "round", "through", "to", "up against", "up to", "upon"],
  run: ["out of", "into", "away", "after", "over", "through", "up", "down", "across", "for", "against", "away with", "by", "in", "off", "on", "out", "to", "up against"],
  set: ["up", "off", "out", "about", "aside", "back", "down", "in", "on", "to", "free", "forth", "upon", "fire to"],
  bring: ["up", "about", "back", "down", "in", "off", "out", "over", "through", "forward", "along", "around", "on", "round", "up to"],
  call: ["off", "on", "for", "up", "back", "in", "out", "away", "upon", "it a day", "by", "round"],
  hold: ["on", "up", "out", "off", "back", "down", "in", "to", "with", "onto", "over", "together", "out for"],
  keep: ["up", "on", "off", "out", "away", "back", "down", "in", "from", "to", "in touch", "an eye on", "a secret", "doing", "company", "up with", "up to date", "in mind", "out of"],
  cut: ["down", "off", "up", "out", "in", "across", "back", "short", "through"],
  fall: ["in love", "behind", "down", "apart", "back on", "for", "into", "off", "out", "through", "over", "away", "back", "on", "short", "to", "in with"],
  carry: ["out", "on", "away", "off", "over", "through", "forward", "back"],
  pick: ["up", "out", "off", "on", "over", "apart", "at", "up on"],
  work: ["out", "on", "up", "through", "towards", "off", "in"],
  figure: ["out"],
  find: ["out", "out about"],
  point: ["out", "at", "to", "up"],
  check: ["in", "out", "on", "up", "up on", "over", "off"],
  deal: ["with"],
  depend: ["on", "upon"],
  rely: ["on", "upon"],
  count: ["on", "out", "up", "in"],
  focus: ["on"],
  hand: ["in", "out", "over", "down", "back", "around"],
  hang: ["out", "on", "up", "around", "in", "on to"],
  leave: ["behind", "out", "over", "for", "alone"],
  let: ["down", "in", "off", "on", "out", "up", "go of"],
  live: ["on", "through", "up to", "with", "in", "off"],
  move: ["in", "on", "out", "over", "up", "away", "towards", "into"],
  pay: ["back", "for", "off", "out", "up", "in"],
  pull: ["apart", "away", "down", "in", "off", "out", "over", "through", "together", "up", "back", "over on"],
  push: ["ahead", "back", "for", "in", "on", "out", "through", "up", "around"],
  reach: ["out", "for", "out to"],
  send: ["away", "back", "for", "in", "off", "on", "out", "out for", "over", "up", "around"],
  show: ["around", "off", "up", "in", "out", "over"],
  shut: ["down", "off", "out", "up", "in"],
  sit: ["around", "back", "down", "in for", "on", "out", "through", "up", "by"],
  sort: ["out", "through"],
  stand: ["by", "down", "for", "in", "in for", "out", "out from", "up", "up for", "up to", "around", "aside"],
  stay: ["away", "behind", "in", "on", "out", "over", "up", "up late"],
  step: ["aside", "back", "down", "forward", "in", "on", "out", "up", "into"],
  stick: ["around", "at", "by", "out", "to", "together", "up", "up for", "with"],
  switch: ["off", "on", "over", "to", "around"],
  talk: ["about", "back", "down", "into", "out of", "over", "round", "through", "to", "up", "with"],
  tear: ["apart", "away", "down", "off", "out", "up"],
  think: ["about", "ahead", "back", "of", "out", "over", "through", "up", "up of", "twice about"],
  throw: ["away", "back", "in", "off", "out", "over", "together", "up", "away on"],
  try: ["for", "on", "out", "up"],
  wash: ["away", "down", "off", "out", "up"],
  wear: ["away", "down", "off", "out", "in"],
  write: ["down", "in", "off", "out", "up", "back", "to"],
  blow: ["up", "out", "off", "over", "away", "down"],
  burn: ["down", "out", "up", "away"],
  catch: ["up", "up with", "on", "out", "at", "up on"],
  clear: ["up", "out", "off", "away", "through"],
  close: ["down", "in", "off", "up", "out"],
  drop: ["by", "in", "off", "out", "out of", "down", "back", "over"],
  fill: ["in", "out", "up", "in for"],
  grow: ["up", "into", "on", "out of", "apart"],
  knock: ["down", "out", "off", "over", "at", "on", "into", "up"],
  lead: ["to", "up to", "on", "off"],
  lie: ["down", "in", "on", "around", "about"],
  ring: ["back", "off", "up", "in", "out"],
  roll: ["back", "in", "out", "over", "up", "by", "around"],
  save: ["up", "on", "for", "from"],
  sell: ["out", "off", "on", "up"],
  settle: ["down", "in", "into", "on", "up", "for"],
  shake: ["off", "up", "out of", "hands with"],
  shut: ["down", "off", "out", "up"],
  sign: ["in", "up", "out", "off", "for", "on"],
  sleep: ["in", "off", "on", "over", "through", "out"],
  slow: ["down", "up"],
  speak: ["up", "out", "to", "for", "about", "of"],
  split: ["up", "off", "into", "apart"],
  spread: ["out", "over", "across"],
  start: ["off", "out", "on", "up", "over"],
  stop: ["by", "off", "over", "up", "out"],
  tell: ["off", "on", "apart", "from"],
  wipe: ["out", "off", "up", "away", "down"],
  wrap: ["up", "around"],
  back: ["up", "down", "off", "out", "away", "on to"],
  bear: ["out", "with", "up", "on"],
  beat: ["up", "off", "down"],
  blow: ["up", "out", "off", "over"],
  board: ["up"],
  boil: ["down to", "over", "up"],
  book: ["up", "in"],
  brush: ["up", "off", "aside", "away"],
  build: ["up", "in", "on", "into"],
  burst: ["out", "in", "into", "out of"],
  calm: ["down"],
  care: ["about", "for", "of"],
  climb: ["up", "down", "over", "into"],
  cool: ["down", "off"],
  cover: ["up", "for", "in"],
  cross: ["out", "off", "over"],
  die: ["away", "down", "out", "off", "for"],
  dress: ["up", "down"],
  drive: ["away", "back", "off", "out", "up", "into"],
  eat: ["out", "up", "into", "away"],
  end: ["up", "in", "with", "off"],
  feed: ["up", "on", "into", "back"],
  feel: ["like", "up to", "for", "around"],
  fight: ["back", "off", "for", "against", "out"],
  finish: ["off", "up", "with"],
  fit: ["in", "into", "with", "out", "up"],
  fix: ["up", "on", "for"],
  heat: ["up", "through"],
  help: ["out", "with", "yourself to"],
  hook: ["up", "on", "into"],
  hunt: ["for", "down", "out", "around"],
  hurry: ["up", "along", "off", "through"],
  join: ["in", "up", "with"],
  jump: ["in", "on", "at", "out", "up", "off"],
  kick: ["off", "out", "in", "around", "back"],
  lay: ["off", "out", "down", "in", "on", "up"],
  light: ["up", "on"],
  lock: ["up", "in", "out", "down", "into"],
  log: ["in", "on", "out", "off"],
  mark: ["down", "up", "off", "out"],
  meet: ["up", "with"],
  mix: ["up", "in", "with"],
  name: ["after", "as"],
  open: ["up", "out", "into", "onto"],
  pass: ["by", "on", "out", "away", "through", "up", "off", "over", "around"],
  pop: ["in", "up", "out", "over", "into"],
  queue: ["up"],
  read: ["out", "up on", "through", "into", "over"],
  rub: ["out", "off", "in", "along", "up"],
  rule: ["out", "on", "over"],
  rush: ["out", "into", "through", "off"],
  see: ["off", "through", "to", "about", "out", "over", "around"],
  shape: ["up"],
  shoot: ["up", "down", "off", "out", "at"],
  slip: ["up", "away", "out", "into", "on", "off"],
  spell: ["out"],
  spill: ["out", "over", "onto"],
  store: ["up", "away"],
  sum: ["up"],
  tidy: ["up", "away"],
  tip: ["off", "over", "up", "out"],
  top: ["up"],
  touch: ["down", "on", "up"],
  track: ["down"],
  trade: ["in", "on", "for", "with"],
  train: ["up", "for"],
  type: ["in", "out", "up"],
  use: ["up", "out"],
  wait: ["for", "on", "up", "around", "out"],
  wake: ["up", "up to"],
  walk: ["out", "in", "away", "off", "up", "down", "through", "into", "over to"],
  warm: ["up", "to"],
  watch: ["out", "over", "for"],
  weed: ["out"],
  wind: ["up", "down"],
  wish: ["for"],
  wonder: ["about"],
  worry: ["about"],
  zoom: ["in", "out"],
};

/* 固定介词搭配 / 高频短语块（不是「动词+小品词」但也必须热） */
const FIXED = [
  "in charge of", "responsible for", "be responsible for", "consist of", "be made up of", "be composed of",
  "take advantage of", "make use of", "depend on", "rely on", "count on", "be aware of", "be capable of",
  "be fond of", "be keen on", "be good at", "be interested in", "be afraid of", "be proud of", "be similar to",
  "be different from", "be famous for", "be short of", "be used to", "be used for", "be based on", "be related to",
  "be engaged in", "be involved in", "be devoted to", "be addicted to", "be accustomed to", "be compared with",
  "look forward to", "object to", "apologize for", "apply for", "apply to", "belong to", "concentrate on",
  "congratulate on", "insist on", "participate in", "prevent from", "protect from", "refer to", "succeed in",
  "suffer from", "think of", "worry about", "accuse of", "remind of", "spend on", "arrive at", "arrive in",
  "in addition to", "in spite of", "because of", "instead of", "as a result of", "in terms of", "on behalf of",
  "by means of", "in favor of", "in front of", "in case of", "regardless of", "apart from", "due to",
  "thanks to", "according to", "compared with", "together with", "along with", "as well as",
  "in the end", "at least", "at most", "by the way", "on purpose", "in order to", "in order that", "as a result",
  "take place", "take part in", "make sense", "make sure", "make a difference", "keep in touch", "lose touch with",
  "pay attention to", "take care of", "take into account", "get rid of", "get used to", "look up to", "look down on",
  "put up with", "come up with", "run out of", "catch up with", "keep up with", "make up for", "get along with",
  "fall in love with", "be worth doing", "can't help doing", "would rather", "had better", "as long as",
  "as soon as", "no sooner than", "hardly when", "not only but also", "either or", "neither nor",
  "so that", "such that", "in other words", "that is to say", "for example", "for instance", "in fact",
  "in general", "in particular", "at present", "at first", "at last", "at once", "at all", "after all",
  "above all", "first of all", "once in a while", "from time to time", "now and then", "sooner or later",
  "more or less", "on the whole", "in conclusion", "in short", "in brief", "in detail", "by accident",
  "by mistake", "by chance", "on time", "in time", "at times", "all the time", "at the same time",
];

/* ---------- 比对 ---------- */
const items = [];
for (const [v, arr] of Object.entries(HOT)) {
  for (const suf of arr) items.push({ group: v, phrase: (v + " " + suf).replace(/\s+/g, " ").trim() });
}
for (const p of FIXED) items.push({ group: "(固定搭配)", phrase: p });

const seenPhrase = new Set();
const results = [];
for (const it of items) {
  const s = norm(it.phrase), l = loose(it.phrase);
  if (seenPhrase.has(l)) continue;
  seenPhrase.add(l);
  const hitStrict = strictSet.has(s);
  const hitLoose = looseSet.has(l);
  results.push({ ...it, norm: s, ok: hitStrict || hitLoose, how: hitStrict ? "原名" : hitLoose ? "占位词差异" : "" });
}

const total = results.length;
const okAll = results.filter(r => r.ok);
const missAll = results.filter(r => !r.ok);

/* 缺失的兜底：首词在库里有几条（用来判断这个动词是不是整体空心） */
for (const r of missAll) {
  const h = r.phrase.split(" ")[0];
  r.headCount = (byHead.get(h) || []).length;
  r.headHasKey = Object.prototype.hasOwnProperty.call(PH, h);
}

const byGroup = {};
for (const r of results) {
  if (!byGroup[r.group]) byGroup[r.group] = { total: 0, ok: 0, miss: [], headCount: 0 };
  const g = byGroup[r.group];
  g.total++;
  if (r.ok) g.ok++; else g.miss.push(r.phrase);
}
for (const r of missAll) byGroup[r.group].headCount = r.headCount;

/* ---------- --md：生成缺口清单报告 ---------- */
if (process.argv.includes("--md")) {
  const BOOKS = loadJS("wordnote_books.js", "window.WORD_BOOKS");
  const LV = ["gk", "cet4", "cet6", "ky"];
  const freqOf = new Map();
  for (const lv of LV) for (const w of BOOKS[lv] || []) {
    const k = String(w.word).toLowerCase();
    const f = w.freq == null ? 1e9 : w.freq;
    if (!freqOf.has(k) || f < freqOf.get(k)) freqOf.set(k, f);
    if (!freqOf.has(k)) freqOf.set(k, f);
  }
  const band = w => {
    const f = freqOf.get(w);
    if (f == null) return "未收录";
    return f <= 1000 ? "高频" : f <= 3000 ? "中频" : "低频";
  };

  /* 246 条考场清单（与 _phrase_audit.js 同源）——用来划 S 级 */
  const auditSrc = fs.readFileSync(path.join(__dirname, "_phrase_audit.js"), "utf8");
  const CHECK = eval("(" + auditSrc.match(/const CHECK = \{[\s\S]*?\n\};/)[0]
    .replace(/const CHECK = /, "").replace(/;$/, "") + ")");
  const exam = new Set();
  for (const arr of Object.values(CHECK)) for (const p of arr) exam.add(loose(p));

  const S = [], rest = [];
  for (const r of missAll) (exam.has(loose(r.phrase)) ? S : rest).push(r);
  S.sort((a, b) => a.phrase.localeCompare(b.phrase));
  rest.sort((a, b) => a.phrase.localeCompare(b.phrase));

  const lines = [];
  lines.push("# 01 · 热门短语缺口清单", "");
  lines.push("> 2026-10-29 由 `改进/_phrase_gap.js --md` 自动生成（只读脚本，不改任何数据）");
  lines.push("> 数据源：`下方中文释义版/源码/wordnote_ph.js`（= `拓展/01_短语` 142 个 md 编译产物）", "");
  lines.push("## 一、结论", "");
  lines.push("| 项 | 数 |", "|---|---:|");
  lines.push(`| 高频清单总数（人工列，非官方大纲） | **${total}** |`);
  lines.push(`| 库里已有 | ${okAll.length}（${pct(okAll.length, total)}） |`);
  lines.push(`| **库里没有** | **${missAll.length}（${pct(missAll.length, total)}）** |`);
  lines.push(`| 短语库真短语总数 | ${validRows} |`);
  lines.push(`| 其中「动词+小品词」形态 | **${vpRows}（只占 ${pct(vpRows, validRows)}）** |`);
  lines.push("");
  lines.push("**根因**：采集单位是「被高亮的那个实词」，所以收进来的绝大多数是");
  lines.push("`go to bed` / `go blind` / `go bankrupt` 这类名词或形容词搭配，");
  lines.push("而 `go out / go up / go through` 这种真正的动词短语被挤掉了。");
  lines.push("`sit` 全库 3 条、`think` 2 条、`try` 0 条、`start` 0 条，可以印证。");
  lines.push("");
  lines.push("## 二、按首词看缺口", "");
  lines.push("| 首词 | 已有/清单 | 缺口 | 库里该首词总条目 |", "|---|---:|---:|---:|");
  const rows = Object.entries(byGroup).filter(([, g]) => g.total >= 4)
    .sort((a, b) => (b[1].miss.length - a[1].miss.length) || (b[1].total - b[1].ok - (a[1].total - a[1].ok)));
  for (const [g, o] of rows) {
    lines.push(`| ${g} | ${o.ok}/${o.total} | **${o.miss.length}** | ${o.headCount} |`);
  }
  lines.push("");
  lines.push(`## 三、S 级：考场必考（${S.length} 条，直接是 P0 工作单）`, "");
  lines.push("与 `_phrase_audit.js` 的 246 条抽查同源，属于高考/四六级/考研最常考的一批。", "");
  const byG = {};
  for (const r of S) (byG[r.group] = byG[r.group] || []).push(r.phrase);
  for (const [g, arr] of Object.entries(byG)) lines.push(`- **${g}**（${arr.length}）：${arr.join(" · ")}`);
  lines.push("");
  lines.push(`## 四、其余缺失（${rest.length} 条，按字母序，附首词词频档）`, "");
  lines.push("| 短语 | 首词档位 |", "|---|---|");
  for (const r of rest) lines.push(`| ${r.phrase} | ${band(r.phrase.split(" ")[0])} |`);
  lines.push("");
  lines.push("## 五、口径说明", "");
  lines.push("- 命中判定：原名精确匹配，或去掉 `sb/sth/one's/somebody/something` 占位词与句首 `be/to` 后匹配。");
  lines.push("- 清单是人工列的「常见/热门」范围，**不是大纲**；个别条目若你觉得冷门，直接在清单上划掉即可。");
  lines.push("- 反向也有误差：库里可能用近义写法（如 `lend a hand` 之于 `give a hand`），本脚本按字面判缺，需人工复核。");
  lines.push("- 本报告只读生成，未改动任何 md / js / 存档。");

  const out = path.join(ROOT, "短语模式", "01_热门短语缺口清单.md");
  fs.writeFileSync(out, lines.join("\n") + "\n", "utf8");
  console.log(`已生成: ${out}`);
  console.log(`S 级 ${S.length} 条 / 其余 ${rest.length} 条`);
  process.exit(0);
}

if (process.argv.includes("--json")) {
  console.log(JSON.stringify({ total, ok: okAll.length, miss: missAll.length, byGroup, lib: { rawRows, validRows, vpRows, heads: VERB_HEADS.size } }, null, 1));
  process.exit(0);
}

/* ---------- 输出 ---------- */
console.log("== 热门短语缺口普查（只读）==");
console.log(`清单: ${total} 条 | 库里已有: ${okAll.length} (${pct(okAll.length, total)}) | 缺失: ${missAll.length}`);
console.log(`短语库: 原始 ${rawRows} 行 / 真短语 ${validRows} 条 / 库内「动词+小品词」形态 ${vpRows} 条`);

const bad = Object.entries(byGroup).filter(([, g]) => g.miss.length).sort((a, b) => b[1].miss.length - a[1].miss.length);
const good = Object.entries(byGroup).filter(([, g]) => !g.miss.length);

console.log(`\n全中的组（${good.length}）: ${good.map(([k]) => k).join(" ")}`);
console.log(`\n有缺口的组（${bad.length}）:`);
for (const [g, o] of bad) {
  console.log(`  ${g.padEnd(10)} 有 ${String(o.ok).padStart(2)}/${String(o.total).padEnd(2)}  库里该首词条目 ${String(o.headCount).padStart(2)}  | 缺: ${o.miss.join(" / ")}`);
}
