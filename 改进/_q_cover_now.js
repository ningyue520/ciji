// 统计：词库全量 vs 已有详情页数据的覆盖，按「放宽」的不同门槛分层
const fs = require('fs'), vm = require('vm');
const SRC = 'D:/软件实现/单词记忆软件/下方中文释义版/源码/';

function load(file, expr) {
  const code = fs.readFileSync(SRC + file, 'utf8');
  const ctx = { window: {}, console };
  vm.createContext(ctx);
  // 去掉 const 声明前缀，让它挂到 context 上
  vm.runInContext(code.replace(/^const\s+/, 'var '), ctx, { timeout: 60000 });
  return vm.runInContext(expr, ctx);
}

const books = load('词库数据.js', 'window.WORD_BOOKS');
const EG = load('wordnote_eg.js', 'WN_EG');
const PH = load('wordnote_ph.js', 'WN_PH');
const CF = load('wordnote_cf.js', 'WN_CF');
const SYN = load('wordnote_syn.js', 'WN_SYN');
const FORM = load('wordnote_form.js', 'WN_FORM');

console.log('词书 keys:', Object.keys(books).join(','));
const per = {};
for (const k in books) per[k] = books[k].length;
console.log('各书词数:', JSON.stringify(per));

// union
const uni = new Map();
for (const k in books) for (const w of books[k]) {
  const id = w.word || w.id;
  const e = uni.get(id) || { word: id, tags: new Set(), freq: Infinity, pos: new Set(), mean: [] };
  (w.tags || [k]).forEach(t => e.tags.add(t));
  if (w.freq != null && w.freq < e.freq) e.freq = w.freq;
  for (const m of (w.meanings || [])) {
    const p = (m.pos || '').trim();
    if (p) e.pos.add(p.replace(/\.$/, ''));
    e.mean.push(m.text || '');
  }
  if (!e.len) e.len = id.length;
  uni.set(id, e);
}
console.log('词库并集词数:', uni.size);

// 近义词 key 形态未知，先看样例
console.log('WN_SYN 样例 keys:', Object.keys(SYN).slice(0, 3));
console.log('WN_CF 样例 keys:', Object.keys(CF).slice(0, 3));
console.log('WN_FORM 样例 keys:', Object.keys(FORM).slice(0, 5));

const egKeys = new Set(Object.keys(EG));
const phKeys = new Set(Object.keys(PH));
const formKeys = new Set(Object.keys(FORM));
const synKeys = new Set(Object.keys(SYN));

let coveredBy = { eg: 0, ph: 0, form: 0, syn: 0, any: 0 };
const missing = [];
for (const [w, e] of uni) {
  const has = { eg: egKeys.has(w), ph: phKeys.has(w), form: formKeys.has(w), syn: synKeys.has(w) };
  if (has.eg) coveredBy.eg++;
  if (has.ph) coveredBy.ph++;
  if (has.form) coveredBy.form++;
  if (has.syn) coveredBy.syn++;
  if (has.eg || has.ph || has.form || has.syn) coveredBy.any++;
  else missing.push(e);
}
console.log('已有数据覆盖:', JSON.stringify(coveredBy));
console.log('缺口词数（四类全无）:', missing.length);
console.log('WN_FORM 词数:', formKeys.size, ' WN_SYN 词数:', synKeys.size);

// 缺口分层
function posOf(e) { return [...e.pos].join(''); }
const isFunc = e => /^(prep|conj|art|pron|num|int|aux|abbr|modal)$/.test([...e.pos][0] || '') && e.pos.size === 1;
const hasExamTag = e => ['gk', 'cet4', 'cet6', 'ky'].some(t => e.tags.has(t));
const top2w = e => e.tags.has('top2w') || e.tags.has('top2W');

const buckets = {
  '有考试标签(gk/cet4/cet6/ky)': [],
  'top2w 但无考试标签': [],
  '两者都无(其他书/自建)': [],
};
for (const e of missing) {
  if (hasExamTag(e)) buckets['有考试标签(gk/cet4/cet6/ky)'].push(e);
  else if (top2w(e)) buckets['top2w 但无考试标签'].push(e);
  else buckets['两者都无(其他书/自建)'].push(e);
}
for (const k in buckets) console.log(k + ':', buckets[k].length);

// 频率分布（缺口里）
const tagStat = {};
for (const e of missing) {
  const t = [...e.tags].sort().join('+');
  tagStat[t] = (tagStat[t] || 0) + 1;
}
console.log('缺口词 book 组合 Top10:', JSON.stringify(Object.entries(tagStat).sort((a, b) => b[1] - a[1]).slice(0, 10)));

// freq 分布
const freqBands = { '<=5000': 0, '5001-10000': 0, '10001-15000': 0, '15001-20000': 0, '>20000': 0, '无freq': 0 };
for (const e of missing) {
  const f = e.freq;
  if (!isFinite(f)) freqBands['无freq']++;
  else if (f <= 5000) freqBands['<=5000']++;
  else if (f <= 10000) freqBands['5001-10000']++;
  else if (f <= 15000) freqBands['10001-15000']++;
  else if (f <= 20000) freqBands['15001-20000']++;
  else freqBands['>20000']++;
}
console.log('缺口 freq 分布:', JSON.stringify(freqBands));

// 功能词占比 + 形态异常
let funcCnt = 0, oddCnt = 0;
const oddSamples = [];
for (const e of missing) {
  if (isFunc(e)) funcCnt++;
  const bad = /[^a-zA-Z'\- ]/.test(e.word) || e.word.length > 14;
  if (bad) { oddCnt++; if (oddSamples.length < 15) oddSamples.push(e.word); }
}
console.log('缺口里纯功能词:', funcCnt, ' 形态异常(含非字母/超长):', oddCnt, oddSamples.join(','));

// 放宽后的三个方案
const exam = buckets['有考试标签(gk/cet4/cet6/ky)'].length;
const t2w = buckets['top2w 但无考试标签'].length;
const other = buckets['两者都无(其他书/自建)'].length;
console.log('---A 严格(仅考试标签):', exam);
console.log('---B 放宽(考试标签 + 全部 top2w):', exam + t2w);
console.log('---C 全量(所有缺口词):', missing.length);
