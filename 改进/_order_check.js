/* 排序诊断：检查每个词头内部是否符合"常用→少见"（只读）
   用法：node 改进/_order_check.js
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
const norm = s => String(s || "").replace(/\*\*/g, "").toLowerCase().replace(/\s+/g, " ").trim();

/* 权威清单里的条目（100% 命中那 627 条）作为"高频"参照 */
const refRaw = fs.readFileSync(path.join(ROOT, "短语模式", "10_网络权威清单_原始采集.md"), "utf8");
const REF = new Set();
for (const l0 of refRaw.split("\n")) {
  const l = l0.trim();
  if (!l || /^[#>\-]/.test(l)) continue;
  REF.add(norm(l));
}

/* 小品词 / 介词表 */
const PART = new Set("up down off on in out over away back through along about around round by for with into onto at after before against apart aside under across from to of".split(" "));

let total = 0, bare = 0, bareHeads = 0;
const heads = Object.keys(PH);
const stat = { twoWordFirst: 0, refFirst: 0, longFirst: 0 };
const badCases = [];

for (const w of heads) {
  const arr = (PH[w] || []).map(r => norm(r[0]));
  total += arr.length;
  const bares = arr.filter(a => a === w.toLowerCase());
  if (bares.length) { bare += bares.length; bareHeads++; }
  if (!arr.length) continue;
  const first = arr[0];
  const words = first.split(" ");
  if (words.length === 2) stat.twoWordFirst++;
  if (REF.has(first)) stat.refFirst++;
  if (words.length >= 5) { stat.longFirst++; if (badCases.length < 25) badCases.push(w + " → " + first); }
}

console.log("=== 全库排序体检（" + total + " 条 / " + heads.length + " 个词头）===");
console.log("① 裸词（短语 = 词本身，应被过滤）      : " + bare + " 条，分布在 " + bareHeads + " 个词头");
console.log("② 首条是 2 词短语（短=通常常用）      : " + stat.twoWordFirst + " 个词头");
console.log("③ 首条在权威清单里（确证高频）        : " + stat.refFirst + " 个词头");
console.log("④ 首条 ≥5 词（长=通常少见，可疑）     : " + stat.longFirst + " 个词头");
if (badCases.length) console.log("   例：" + badCases.slice(0, 12).join(" ; "));

/* 20 个高频动词的逐条对比 */
const WANT = {
  look: ["look at", "look for", "look up", "look out", "look after", "look into", "look over", "look through", "look like", "look around", "look back", "look forward to", "look up to", "look down on", "look on"],
  take: ["take off", "take on", "take up", "take over", "take in", "take out", "take after", "take down", "take away", "take for granted", "take part in", "take place"],
  go: ["go on", "go out", "go up", "go down", "go over", "go through", "go back", "go off", "go by", "go for", "go into", "go after", "go ahead", "go with", "go without"],
  come: ["come from", "come back", "come true", "come up", "come out", "come in", "come on", "come over", "come across", "come up with", "come along", "come down"],
  get: ["get up", "get on", "get off", "get to", "get over", "get through", "get along", "get away", "get back", "get in", "get out", "get used to", "get rid of"],
  make: ["make up", "make sure", "make friends", "make money", "make up for", "make out", "make for", "make it", "make a difference", "make sense"],
  put: ["put on", "put off", "put up", "put up with", "put down", "put away", "put out", "put through", "put aside", "put in", "put into practice"],
  turn: ["turn on", "turn off", "turn up", "turn down", "turn out", "turn in", "turn into", "turn over", "turn around", "turn back", "turn to"],
  break: ["break down", "break up", "break out", "break off", "break through", "break in", "break into", "break away", "break the law"],
  set: ["set up", "set off", "set out", "set about", "set back", "set down", "set in", "set free", "set fire to"],
  run: ["run out of", "run into", "run away", "run out", "run over", "run through", "run up", "run down", "run across", "run for"],
  call: ["call on", "call for", "call off", "call up", "call back", "call in", "call out"],
  bring: ["bring up", "bring about", "bring in", "bring out", "bring back", "bring down", "bring forward"],
  give: ["give up", "give in", "give out", "give away", "give back", "give off", "give way"],
  keep: ["keep on", "keep up", "keep off", "keep to", "keep in mind", "keep in touch", "keep away"],
  carry: ["carry on", "carry out", "carry off", "carry away"],
  hold: ["hold on", "hold up", "hold back", "hold out", "hold on to", "hold down"],
  cut: ["cut down", "cut off", "cut out", "cut in", "cut up", "cut back", "cut across"],
  fall: ["fall down", "fall off", "fall behind", "fall into", "fall in love", "fall asleep", "fall apart"],
  work: ["work out", "work on", "work at", "work up", "work for"],
};

console.log("\n=== 高频词头逐条比对（实际顺序 vs 常用序）===");
let sumInv = 0, sumWords = 0;
const worst = [];
for (const [w, ideal] of Object.entries(WANT)) {
  const actual = (PH[w] || []).map(r => norm(r[0]));
  if (!actual.length) continue;
  const pos = ideal.map(p => { const i = actual.indexOf(p); return i < 0 ? null : i; }).filter(i => i !== null);
  let inv = 0;
  for (let i = 1; i < pos.length; i++) if (pos[i] < pos[i - 1]) inv++;
  sumInv += inv; sumWords++;
  const firstPos = ideal.filter(p => actual.includes(p)).map(p => actual.indexOf(p));
  const avgIdeal = firstPos.reduce((a, b) => a + b, 0) / (firstPos.length || 1);
  if (inv >= 3) worst.push({ w, inv, actual: actual.slice(0, 6), ideal: ideal.slice(0, 6) });
}
console.log("检查 " + sumWords + " 个词头，合计逆序 " + sumInv + " 处（数值越小越接近常用序）");
for (const x of worst.sort((a, b) => b.inv - a.inv).slice(0, 8)) {
  console.log("\n[" + x.w + "] 逆序 " + x.inv + " 处");
  console.log("  实际: " + x.actual.join(" | "));
  console.log("  该在: " + x.ideal.join(" | "));
}
