// 为「增加的词」造独立工作区：D:/软件实现/单词记忆软件/增加的/
// 1) 从源码词库算出「四类数据全空」的词，剔除功能词与形态异常词
// 2) 按词频 freq 升序切 3 部分：P1 ≤20000 / P2 20001-25000 / P3 >25000
// 3) 每部分内按首字母分片，60 词一片，输出为「不可变输入」切片（含音标、释义、freq）
// ⚠ 只写 增加的/，不碰 拓展/ 和 源码/
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = 'D:/软件实现/单词记忆软件';
const SRC = path.join(ROOT, '下方中文释义版/源码');
const OUT = path.join(ROOT, '增加的');

function load(file, expr) {
  const code = fs.readFileSync(path.join(SRC, file), 'utf8');
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(code.replace(/^const\s+/, 'var '), ctx, { timeout: 120000 });
  return vm.runInContext(expr, ctx);
}

const books = load('词库数据.js', 'window.WORD_BOOKS');
const EG = load('wordnote_eg.js', 'WN_EG');
const PH = load('wordnote_ph.js', 'WN_PH');
const SYN = load('wordnote_syn.js', 'WN_SYN');
const FORM = load('wordnote_form.js', 'WN_FORM');
const S = [EG, PH, SYN, FORM].map(o => new Set(Object.keys(o)));
const has = w => S.some(s => s.has(w));

const uni = new Map();
for (const k in books) for (const w of books[k]) {
  const e = uni.get(w.word) || { word: w.word, phonetic: '', meanings: [], freq: Infinity, tags: new Set() };
  (w.tags || [k]).forEach(t => e.tags.add(t));
  if (w.freq != null && w.freq < e.freq) e.freq = w.freq;
  if (w.phonetic && !e.phonetic) e.phonetic = w.phonetic;
  for (const m of (w.meanings || [])) {
    const t = (m.text || '').trim();
    if (t && !e.meanings.some(x => x.t === t)) e.meanings.push({ p: (m.pos || '').trim(), t });
  }
  uni.set(w.word, e);
}
console.log('词库并集:', uni.size);

const FUNC = new Set(['prep', 'conj', 'art', 'pron', 'num', 'int', 'aux', 'abbr', 'modal', 'particle']);
const isFunc = e => {
  const p = new Set(e.meanings.map(m => m.p.replace(/\.$/, '')).filter(Boolean));
  return p.size > 0 && [...p].every(x => FUNC.has(x));
};
const bad = w => /[^a-zA-Z'\-]/.test(w) || /^[A-Z]/.test(w) || w.includes('-') || w.length > 13;

const gap = [...uni.values()].filter(e => !has(e.word));
const func = gap.filter(isFunc);
const odd = gap.filter(e => !isFunc(e) && bad(e.word));
const keep = gap.filter(e => !isFunc(e) && !bad(e.word)).sort((a, b) => a.freq - b.freq);
console.log('四类全空:', gap.length, '| 剔除功能词:', func.length, '| 剔除形态异常:', odd.length, '| 保留:', keep.length);

const parts = {
  part1: keep.filter(e => e.freq <= 20000),
  part2: keep.filter(e => e.freq > 20000 && e.freq <= 25000),
  part3: keep.filter(e => e.freq > 25000),
};
for (const k in parts) console.log(k, parts[k].length);

fs.mkdirSync(OUT, { recursive: true });
const w = (p, s) => fs.writeFileSync(p, s, 'utf8');

w(path.join(OUT, '_剔除清单.txt'),
  '# 不做详情页的词（共 ' + (func.length + odd.length) + ' 个）\n\n' +
  '## 一、功能词 / 虚词 ' + func.length + ' 个\n' +
  func.sort((a, b) => a.freq - b.freq).map(e => e.word).join(' ') + '\n\n' +
  '## 二、形态异常（专名·缩写·连字符复合·超长） ' + odd.length + ' 个\n' +
  odd.sort((a, b) => a.freq - b.freq).map(e => e.word).join(' ') + '\n');

for (const [pk, lst] of Object.entries(parts)) {
  const d = path.join(OUT, '00_词表', pk);
  fs.mkdirSync(d, { recursive: true });
  const sorted = lst.slice().sort((a, b) => (a.word < b.word ? -1 : a.word > b.word ? 1 : 0));
  const shards = [];
  for (let i = 0; i < sorted.length; i += 60) shards.push(sorted.slice(i, i + 60));
  if (shards.length > 1 && shards[shards.length - 1].length < 20) {
    shards[shards.length - 2].push(...shards.pop());
  }
  const idx = [];
  shards.forEach((sh, i) => {
    const letter = sh[0].word[0].toUpperCase();
    const name = letter + '_' + (i + 1) + '.md';
    const L = ['# 词表 · ' + pk + ' · ' + letter + '_' + (i + 1), '',
      '> 部分：' + pk + '　词数：' + sh.length + '　来源：源码/词库数据.js（只读，不回写）', '', '---', '',
      '| 词 | 音标 | 释义 | 词频 |', '|---|---|---|---|'];
    for (const e of sh) {
      const mean = e.meanings.map(m => m.t).join('；').replace(/\|/g, '／');
      L.push('| ' + e.word + ' | /' + e.phonetic + '/ | ' + mean + ' | ' + e.freq + ' |');
    }
    w(path.join(d, name), L.join('\n') + '\n');
    idx.push([name, sh.length, sh[0].word, sh[sh.length - 1].word]);
  });
  w(path.join(d, '_索引.md'),
    '# ' + pk + ' 分片索引（共 ' + sorted.length + ' 词 / ' + shards.length + ' 片）\n\n' +
    '| 片 | 词数 | 首词 | 末词 |\n|---|---|---|---|\n' +
    idx.map(r => '| ' + r[0] + ' | ' + r[1] + ' | ' + r[2] + ' | ' + r[3] + ' |').join('\n') + '\n');
  w(path.join(d, '_词表.txt'),
    sorted.map(e => [e.word, '/' + e.phonetic + '/', e.freq, e.meanings.map(m => m.t).join('；')].join('\t')).join('\n') + '\n');
  console.log(pk, '→', sorted.length, '词 /', shards.length, '片');
}
console.log('输出:', OUT);
