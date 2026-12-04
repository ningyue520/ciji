/* 用外部权威清单核对短语库覆盖度（只读，不改数据）
   清单来源：新东方《历年大学英语四六级考试试题高频词汇集锦》「动词词组和固定搭配」全文
              + 新东方《2025 四六级真题高频短语表·50 个常考固定搭配》
   口径：原名精确匹配；再放宽 sb/sth/one's 占位词；组合写法（on/up、round/around）拆条判定
   用法：node 改进/_check_ref.js [--md]
*/
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const SRC = path.join(__dirname, "..", "下方中文释义版", "源码");
function loadJS(file, expr) {
  const code = fs.readFileSync(path.join(SRC, file), "utf8");
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__v=(" + expr + ");", ctx);
  return ctx.__v;
}
const PH = loadJS("wordnote_ph.js", "typeof WN_PH!=='undefined'?WN_PH:window.WN_PH");

const norm = s => String(s || "").replace(/\*\*/g, "").replace(/[’‘]/g, "'")
  .toLowerCase().replace(/\s+/g, " ").trim();
const loose = s => norm(s)
  .replace(/\b(sb|sth|somebody|something|one's|oneself|one|sbs)\b/g, "")
  .replace(/\s+/g, " ").trim();

/* ---------- 建索引 ---------- */
const strictSet = new Set();
const looseMap = new Map();   // 松形式 -> [原短语]
const byHead = new Map();     // 首词 -> [原短语]
const parentOf = new Map();   // 原短语 -> 父词
for (const w of Object.keys(PH)) {
  for (const r of PH[w]) {
    const k = norm(r[0]);
    strictSet.add(k);
    const lk = loose(k);
    if (!looseMap.has(lk)) looseMap.set(lk, []);
    looseMap.get(lk).push(k);
    const h = k.split(" ")[0];
    if (!byHead.has(h)) byHead.set(h, []);
    byHead.get(h).push(k);
    if (!parentOf.has(k)) parentOf.set(k, w);
  }
}

/* ---------- 权威清单 ---------- */
// S 级：新东方《历年四六级真题高频词汇集锦》动词词组和固定搭配（考研/四六级核心）
const REF_VP = `
account for|allow for|appeal to|arrive at|ask after|ask for|attach to|begin with
break down|break in|break into|break off|break out|break through|break up
bring about|bring down|bring forth|bring forward|bring out|bring up|build up|burn out|burn up
call for|call off|call on|call up|care for|carry off|carry on|carry out|catch at|catch on
check in|check out|cheer up|clear away|clear up
come off|come on|come out|come round|come through|come to|come up
count on|count up|cover up|cross off|cross out
cut across|cut back|cut down|cut in|cut off|cut out|cut short
deal with|die down|die out|do without|draw in|draw up|dress up
drop by|drop in|drop off|drop out|dry out|dry up
fall behind|fall through|find out
get across|get around|get at|get away|get by|get down|get in|get into|get off|get over|get through|get together|get up
give away|give back|give in|give off|give out|give up
go after|go ahead|go by|go down|go for|go into|go off|go out|go over|go round|go through|go under|go up|go with|go without
hand down|hand in|hand on|hand out|hand over|hang about|hang on|hang up
hold back|hold on|hold out|hold up|hurry up|improve on
keep back|keep off|keep to|keep up
let down|let off|let out|lie in|line up|live on|live through|live up to
look after|look at|look back|look for|look in|look into|look on|look out|look over|look through|look up
make for|make out|make up|mix up|occur to|pass away|pass out|pay back|pay off|pay up
pick out|pick up|pull down|pull in|pull off|pull out|pull together|pull up
put across|put aside|put away|put in|put on|put out|put up
refer to|ring off|run down|run into|run off|run over
see off|see through|see to|send for|send in
set aside|set back|set down|set forth|set off|set out|set up
show off|show up|shut out|sit up|speed up
stand by|stand for|stand out|stand up|step up|stick out|stick to
take after|take away|take down|take in|take off|take on|take over|take to|take up
think over|throw away|touch on
turn down|turn in|turn off|turn on|turn out|turn over|turn to|turn up
use up|warm up|wear off|wear out|while away|wipe out|work out|work up|write off
`;
// A 级：后接动名词的动词搭配
const REF_VING = `
aim at|accuse of|depend on|devote to|engage in|feel like|go on|insist on|keep from
look forward to|persist in|prevent from|put off|set about|succeed in|thank for|think of
`;
// B 级：新东方《50 个常考固定搭配》去重后的真实条目（in the X of 结构）
const REF_FIXED = `
make a difference|take into account|in terms of|on the contrary|in the long run|as a result
in favor of|at the expense of|in the meantime|on the basis of|in the light of|in the event of
in the face of|in the wake of|in the absence of|in the course of|in the interest of|in the name of
in the form of|in the hope of|in the process of|in the context of|in the pursuit of|in the realm of
in the vicinity of|in the midst of|in the shadow of|in the spirit of
`;

const parse = s => s.split(/[|\n]/).map(x => x.trim()).filter(Boolean);

const groups = [
  { key: "S 动词短语（新东方四六级集锦）", list: parse(REF_VP) },
  { key: "A 后接动名词搭配", list: parse(REF_VING) },
  { key: "B 常考固定搭配（介词块/句型）", list: parse(REF_FIXED) },
];

/* ---------- 比对 ---------- */
let gAll = 0, gHit = 0, gHitLoose = 0;
const result = [];
for (const g of groups) {
  const miss = [], hitLooseOnly = [], hit = [];
  for (const p of g.list) {
    if (strictSet.has(norm(p))) { hit.push(p); continue; }
    const cand = looseMap.get(loose(p));
    if (cand && cand.length) { hitLooseOnly.push(p + " ≈ " + cand[0]); continue; }
    miss.push(p);
  }
  gAll += g.list.length; gHit += hit.length; gHitLoose += hitLooseOnly.length;
  result.push({ ...g, hit, hitLooseOnly, miss });
}

console.log("=== 权威清单核对（当前库真短语 " + strictSet.size + " 条）===");
for (const r of result) {
  console.log("\n【" + r.key + "】 共 " + r.list.length + " 条，命中 " + r.hit.length +
    (r.hitLooseOnly.length ? " ＋ 变体 " + r.hitLooseOnly.length : "") +
    "，缺 " + r.miss.length);
  if (r.miss.length) console.log("  缺：" + r.miss.join(" · "));
  if (r.hitLooseOnly.length) console.log("  变体命中：" + r.hitLooseOnly.join(" · "));
}
console.log("\n合计 " + gAll + " 条：精确命中 " + gHit + "（" + (gHit / gAll * 100).toFixed(1) +
  "%），放宽变体后 " + (gHit + gHitLoose) + "（" + ((gHit + gHitLoose) / gAll * 100).toFixed(1) + "%）");

/* ---------- 词头排序诊断 ---------- */
const ORDER_HINT = {
  look: ["look at", "look for", "look up", "look out", "look after", "look into", "look over", "look through", "look like", "look forward to", "look around", "look back", "look up to", "look down on", "look on"],
  take: ["take off", "take on", "take up", "take over", "take in", "take out", "take after", "take down", "take away", "take apart", "take for granted", "take place"],
  go: ["go on", "go out", "go up", "go down", "go over", "go through", "go back", "go off", "go by", "go for", "go into", "go after"],
  come: ["come from", "come back", "come true", "come up", "come out", "come in", "come on", "come over", "come across", "come up with", "come along"],
  break: ["break down", "break up", "break out", "break off", "break through", "break in", "break into", "break away", "break even", "break the law"],
  turn: ["turn on", "turn off", "turn up", "turn down", "turn out", "turn in", "turn into", "turn over", "turn around", "turn back", "turn to", "turn away"],
  get: ["get up", "get on", "get off", "get to", "get over", "get through", "get along", "get away", "get back", "get in", "get out", "get down"],
  put: ["put on", "put off", "put up", "put up with", "put down", "put away", "put out", "put through", "put aside", "put back", "put in"],
  make: ["make up", "make sure", "make friends", "make money", "make up for", "make out", "make for", "make it", "make into"],
  run: ["run out of", "run into", "run away", "run out", "run over", "run through", "run up", "run down", "run across", "run for"],
  set: ["set up", "set off", "set out", "set about", "set back", "set down", "set in", "set free", "set fire to"],
};
console.log("\n=== 词头排序诊断（实际顺序 vs 建议常用序）===");
const rankProblems = [];
for (const [w, ideal] of Object.entries(ORDER_HINT)) {
  const actual = (PH[w] || []).map(r => norm(r[0]));
  if (!actual.length) continue;
  // 裸词
  const bare = actual.filter(a => a === w);
  // 建议序在库中的实际位置
  const pos = ideal.map(p => actual.indexOf(p)).filter(i => i >= 0);
  let inversions = 0;
  for (let i = 1; i < pos.length; i++) if (pos[i] < pos[i - 1]) inversions++;
  if (bare.length || inversions) {
    rankProblems.push(w);
    console.log("\n[" + w + "] 共 " + actual.length + " 条" + (bare.length ? " · 含裸词 " + bare.length + " 条" : "") +
      " · 建议序逆序 " + inversions + " 处");
    console.log("  实际前 8: " + actual.slice(0, 8).join(" | "));
    console.log("  建议前 8: " + ideal.slice(0, 8).join(" | "));
  }
}
console.log("\n有排序问题的词头：" + rankProblems.join(", "));

/* ---------- 导出 ---------- */
if (process.argv.includes("--json")) {
  console.log("\n---JSON---");
  console.log(JSON.stringify({ result, rankProblems }, null, 1));
}
