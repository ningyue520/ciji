/* 考研《历年高频词组》401-600 条核对（只读）
   来源：kaoyan.com 考研英语历年高频词组（5）（6）
   口径：原名精确 + 去 sb/sth/one's 占位词；round/around、upon/on 视为变体
*/
const fs = require("fs");
const vm = require("vm");
const path = require("path");
const SRC = path.join(__dirname, "..", "下方中文释义版", "源码");
const code = fs.readFileSync(path.join(SRC, "wordnote_ph.js"), "utf8");
const ctx = { window: {} };
vm.createContext(ctx);
vm.runInContext(code + "\n;globalThis.__v=WN_PH;", ctx);
const PH = ctx.__v;

const norm = s => String(s || "").replace(/\*\*/g, "").replace(/[’‘]/g, "'")
  .toLowerCase().replace(/\s+/g, " ").trim();
const loose = s => norm(s)
  .replace(/\b(sb|sth|somebody|something|one's|oneself|one|sbs)\b/g, "")
  .replace(/\s+/g, " ").trim();
const varForms = s => {
  const b = loose(s);
  const out = new Set([b]);
  if (/round/.test(b)) out.add(b.replace(/round/g, "around"));
  if (/around/.test(b)) out.add(b.replace(/around/g, "round"));
  if (/upon/.test(b)) out.add(b.replace(/upon/g, "on"));
  if (/ on$/.test(b)) out.add(b.replace(/ on$/, " upon"));
  return [...out];
};

const strict = new Set(), lmap = new Map(), parent = new Map();
for (const w of Object.keys(PH)) for (const r of PH[w]) {
  const k = norm(r[0]); strict.add(k);
  const lk = loose(k);
  if (!lmap.has(lk)) lmap.set(lk, k);
  if (!parent.has(k)) parent.set(k, w);
}

/* 401-600 条，组合写法已拆条；明显笔误已按标准写法更正 */
const REF = `instead of|instruct in|insure for|insure against|intend for|be intent on
in the interests of|interfere in|interfere with|at intervals|intervene in|invest in|be involved in
by itself|in itself|of itself|be jealous of|jump at|jump on|junior to|be keen on
keep a close watch on|keep to oneself|to the best of one's knowledge|at large|lean against
in the least|at one's leisure|lend itself to|at length|go to any length|be liable to|be liable for
lie in|for life|in the light of|throw light on|in line with|long for|for long|before long
in the long run|in the short term|be at a loss|major in|as a matter of fact
by all means|by means of|by no means|in memory of|on the mend|at the mercy of
be in a mess|make a mess of|bear in mind|bring to mind|call to mind|by mistake
at the moment|for the moment|at the last moment|in the mood for|no more than
for the most part|make the most of|be something of|name after|native to|by nature|in nature
be in the nature of|none other than|above normal|for nothing|nothing but|to say nothing of
at short notice|until further notice|take notice of|object to|objection to|on occasion
occupy oneself with|occur to|once and for all|all at once|once in a while|for once|by oneself
operate on|be of the opinion|in one's opinion|be opposed to|be opposite to|in order|out of order
made to order|originate in|originate from|on the outskirts of|owe to|on one's own|of one's own
keep pace with|take pains|go to great pains|part with|participate in|be particular about|in particular
passion for|be patient with|pay for|be at peace with|in peace|peculiar to|penalty for
perform on the piano|persist in|in person|in place|in place of|take pleasure in
be on the point of|beside the point|come to the point|to the point|point at|point out
popular with|popular among|in the position of|in practice|be out of practice|put into practice
prefer to|prepare for|in the presence of|for the present|at present|preside over|prevail over
prevent from|previous to|prior to|take pride in|pride oneself on|in principle|in private|in public
proceed from|proceed with|in progress|prohibit from|in proportion to|protect from|be proud of
provide for|on purpose|to the purpose|be qualified in|be qualified for|call in question
beyond question|out of the question|in question|without question|be caught in the rain
at random|range over|range between|at any rate|beyond the reach of|out of reach|within reach
react to|react on|react against|be ready for|in reality|beyond all reason|by reason of
reason with|in the red|refer to as|with reference to|with regard to|regards to
regardless of|in relation to|relevant to|to one's relief|relieve of|rely on|remark on
remedy for|remind sb of|in good repair|under repair|reply to|beyond reproach|beyond belief
beyond hope|resort to|with respect to|respond to|in response to|be responsible for|rest on
rest with|restrain from|restrict to|result in|with the result that|in return for`;
const list = REF.split(/[|\n]/).map(s => s.trim()).filter(Boolean);

const hit = [], hitVar = [], miss = [];
for (const p of list) {
  if (strict.has(norm(p))) { hit.push(p); continue; }
  let found = null;
  for (const v of varForms(p)) if (lmap.has(v)) { found = lmap.get(v); break; }
  if (found) { hitVar.push(p + " ≈ " + found); continue; }
  miss.push(p);
}
const pct = (a, b) => (a / b * 100).toFixed(1) + "%";
console.log("考研《历年高频词组》401-600 节选核对，共 " + list.length + " 条");
console.log("  精确命中 " + hit.length + "（" + pct(hit.length, list.length) + "）");
console.log("  变体命中 " + hitVar.length + "：" + hitVar.join(" · "));
console.log("  缺 " + miss.length + "（" + pct(miss.length, list.length) + "）");
console.log("\n缺失清单：");
console.log(miss.join(" · "));
