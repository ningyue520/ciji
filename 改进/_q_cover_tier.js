// 第二轮：用 top2w 的数组位置当"常用度排名"，把 12437 缺口分层
const fs = require('fs'), vm = require('vm');
const SRC = 'D:/软件实现/单词记忆软件/下方中文释义版/源码/';
function load(file, expr) {
  const code = fs.readFileSync(SRC + file, 'utf8');
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code.replace(/^const\s+/, 'var '), ctx, { timeout: 60000 });
  return vm.runInContext(expr, ctx);
}
const books = load('词库数据.js', 'window.WORD_BOOKS');
const EG = load('wordnote_eg.js', 'WN_EG');
const PH = load('wordnote_ph.js', 'WN_PH');
const SYN = load('wordnote_syn.js', 'WN_SYN');
const FORM = load('wordnote_form.js', 'WN_FORM');
const egK = new Set(Object.keys(EG)), phK = new Set(Object.keys(PH));
const synK = new Set(Object.keys(SYN)), formK = new Set(Object.keys(FORM));

// top2w 位置排名
const rank2w = new Map();
books.top2w.forEach((w, i) => rank2w.set(w.word, i + 1));
console.log('top2w 首尾 freq:', books.top2w[0].freq, books.top2w[1000].freq, books.top2w[19580].freq);

const uni = new Map();
for (const k in books) for (const w of books[k]) {
  const id = w.word;
  const e = uni.get(id) || { word: id, tags: new Set(), pos: new Set(), r2w: Infinity };
  (w.tags || [k]).forEach(t => e.tags.add(t));
  if (rank2w.has(id)) e.r2w = rank2w.get(id);
  for (const m of (w.meanings || [])) { const p = (m.pos || '').trim(); if (p) e.pos.add(p.replace(/\.$/, '')); }
  uni.set(id, e);
}
const covered = w => egK.has(w) || phK.has(w) || synK.has(w) || formK.has(w);
const gap = [...uni.values()].filter(e => !covered(e.word));
console.log('缺口总数:', gap.length);

const funcPos = new Set(['prep', 'conj', 'art', 'pron', 'num', 'int', 'aux', 'abbr', 'modal']);
const isFunc = e => e.pos.size > 0 && [...e.pos].every(p => funcPos.has(p));
const badShape = w => /[^a-zA-Z'\-]/.test(w) || /^[A-Z]/.test(w) || w.length > 13 || w.includes('-');
const hasExam = e => ['gk', 'cet4', 'cet6', 'ky'].some(t => e.tags.has(t));

const T = { t1: [], t2: [], t3: [], t4: [], junk: [] };
for (const e of gap) {
  if (isFunc(e) || badShape(e.word)) { T.junk.push(e); continue; }
  if (hasExam(e)) { T.t1.push(e); continue; }
  if (e.r2w <= 5000) T.t1.push(e);
  else if (e.r2w <= 10000) T.t2.push(e);
  else if (e.r2w <= 15000) T.t3.push(e);
  else T.t4.push(e);
}
const cnt = o => `T1 ${o.t1.length} / T2 ${o.t2.length} / T3 ${o.t3.length} / T4 ${o.t4.length} / 剔除 ${o.junk.length}`;
console.log('方案甲(考试标签+top2w前5000):', cnt(T));
console.log('  累计 A=仅T1:', T.t1.length, ' A+B=', T.t1.length + T.t2.length,
  ' A+B+C=', T.t1.length + T.t2.length + T.t3.length);

// 另一种口径：不剔除形态异常，只看功能词
const T2 = { t1: [], t2: [], t3: [], t4: [], junk: [] };
for (const e of gap) {
  if (isFunc(e)) { T2.junk.push(e); continue; }
  if (hasExam(e) || e.r2w <= 5000) T2.t1.push(e);
  else if (e.r2w <= 10000) T2.t2.push(e);
  else if (e.r2w <= 15000) T2.t3.push(e);
  else T2.t4.push(e);
}
const cnt2 = o => `T1 ${o.t1.length} / T2 ${o.t2.length} / T3 ${o.t3.length} / T4 ${o.t4.length} / 仅功能词 ${o.junk.length}`;
console.log('方案乙(只踢功能词):', cnt2(T2));
console.log('  累计 A=仅T1:', T2.t1.length, ' A+B=', T2.t1.length + T2.t2.length,
  ' A+B+C=', T2.t1.length + T2.t2.length + T2.t3.length);

// 抽样看词
const pick = (arr, n) => arr.slice(0, n).map(e => e.word).join(' ');
console.log('T1 抽样:', pick(T.t1, 40));
console.log('T2 抽样:', pick(T.t2, 30));
console.log('T3 抽样:', pick(T.t3, 25));
console.log('T4 抽样:', pick(T.t4, 20));
console.log('剔除抽样:', pick(T.junk, 30));

// 缺口里"多词性/实词"比例
const realPos = new Set(['n', 'v', 'adj', 'adv']);
const realWord = gap.filter(e => [...e.pos].some(p => realPos.has(p)));
console.log('缺口里含实词词性的:', realWord.length);
