/* 把第二组 F–J 与第三组 K–O 合并成"十套并列"一页
   输入：结算页方案_第二组5套.html（取 CSS 段 + 5 个 case + gauge 生成器）
        结算页方案_第三组5套.html（作基底）
   输出：结算页方案_十套并列.html */
const fs = require('fs');
const path = require('path');
const DIR = __dirname;
const A = fs.readFileSync(path.join(DIR, '结算页方案_第二组5套.html'), 'utf8');
const B = fs.readFileSync(path.join(DIR, '结算页方案_第三组5套.html'), 'utf8');

/* ---------- 1. 第二组的方案 CSS 段 ---------- */
const c0 = A.indexOf('/* ================= F 日课帖');
const c1 = A.indexOf('/* ================= 最近记忆弹层');
if (c0 < 0 || c1 < 0) throw new Error('CSS 段标记没找到');
let cssA = A.slice(c0, c1).trim();

/* ---------- 2. 第二组的 5 个 case ---------- */
const g0 = A.indexOf('<div class="grid">') + '<div class="grid">'.length;
const g1 = A.indexOf('<!-- ============ 最近记忆弹层');
if (g0 < 0 || g1 < 0) throw new Error('case 段标记没找到');
let casesA = A.slice(g0, g1).trim();
/* 切片末尾带着 .grid 的闭合 </div>，不去掉会把 grid 提前关掉，
   后面 K–O 就会掉到 grid 外面、每套独占一行（踩过一次：docH 5647） */
casesA = casesA.replace(/<\/div>\s*$/, '').trim();
const nCase = (casesA.match(/class="case"/g) || []).length;
if (nCase !== 5) throw new Error('第二组 case 数量不对：' + nCase);

/* ---------- 3. 从第二组抠出 gauge 生成器 ---------- */
const j0 = A.indexOf('  /* ---- G 的刻度环');
const j1 = A.indexOf('  var body = document.body;');
if (j0 < 0 || j1 < 0) throw new Error('gauge 段标记没找到');
const gaugeJs = A.slice(j0, j1).trimEnd();

/* ---------- 4. 以第三组为基底拼装 ---------- */
let out = B;

/* 4.1 标题与说明 */
out = out.replace('<title>词记 · 结算页第三组 5 套</title>', '<title>词记 · 结算页十套并列（F–J / K–O）</title>');
out = out.replace(
  /<h1>结算页 · 第三组 5 套<span>[^<]*<\/span><\/h1>/,
  '<h1>结算页 · 十套并列<span>第二组 F–J ＋ 第三组 K–O，从这 10 套里挑</span></h1>'
);
const pNew = [
  '<p>',
  '    上半是老的五套 <b>F–J</b>，下半是新五套 <b>K–O</b>，两边都是 324×740 整屏，配色、间距、底栏完全同规格，可以直接横着比。',
  '    十套的共同前提：<b>没有大勾</b>、日期和「第 N 天」必须一眼看到、都要有「下一轮复习」和「最近记忆」入口。',
  '</p>',
  '<p style="margin-top:7px;">',
  '    <em>F 日课帖</em>（纸卡+印章+竖排时间轴）／<em>G 刻度</em>（30 格刻度环+圆心巨数字）／<em>H 奖章</em>（172px 浮雕徽章，无卡片）／',
  '    <em>I 头图</em>（墨蓝渐变头图+内容纸）／<em>J 清单</em>（报表式细线分栏）——这一组骨架还是"上下堆叠"。',
  '</p>',
  '<p style="margin-top:7px;">',
  '    <em>K 票根</em>（虚线+半圆缺口撕成票面/存根）／<em>L 侧栏</em>（92px 深色竖栏写第 N 天）／<em>M 热力矩阵</em>（7×5=35 格月历）／',
  '    <em>N 折线</em>（一条 7 天趋势线）／<em>O 便当格</em>（大小卡拼块）——这一组每套换一种排版骨架。',
  '</p>',
  '<p style="margin-top:7px;color:#6d7481;">',
  '    最早的第一组 A–E（批改单／数据舱／极简／点阵／手账）在 <b>结算页方案_5套.html</b>，没丢，需要一起比可以打开那个。',
  '</p>'
].join('\n  ');
out = out.replace(/<p>[\s\S]*?<\/p>\s*(?=<div class="toolbar">)/, pNew + '\n  ');

/* 4.2 行距放大，给分组的标题留位置 */
out = out.replace('.grid{display:flex;gap:26px;', '.grid{display:flex;gap:54px 26px;');

/* 4.3 分组标题样式 */
out = out.replace(
  '.grid{display:flex;',
  '.rowhd{flex:0 0 100%;display:flex;align-items:baseline;gap:12px;' +
  'padding-top:14px;margin-bottom:-26px;border-top:1px dashed #2b3038;}\n' +
  '.rowhd b{font-size:12.5px;font-weight:800;letter-spacing:1.6px;color:#e9e4d6;}\n' +
  '.rowhd span{font-size:11.5px;color:#7d848f;}\n' +
  '.rowhd i{font-style:normal;font-size:10.5px;color:#5f6672;margin-left:auto;letter-spacing:.4px;}\n' +
  '.grid{display:flex;'
);

/* 4.4 把 F–J 的 CSS 插到弹层之前 */
out = out.replace('/* ================= 最近记忆弹层', cssA + '\n\n/* ================= 最近记忆弹层');

/* 4.5 把 F–J 的 5 个 case 塞到 grid 最前面，并加两个分组标题 */
const ROW1 = '<div class="rowhd"><b>第二组 · F–J</b><span>上下堆叠骨架：纸卡 / 刻度环 / 徽章 / 头图 / 清单</span>' +
  '<i>上一轮的五套</i></div>\n\n  ';
const ROW2 = '<div class="rowhd"><b>第三组 · K–O</b><span>换骨架：票根 / 侧栏 / 月历矩阵 / 折线 / 便当格</span>' +
  '<i>这一轮的五套</i></div>\n\n  ';
out = out.replace('<div class="grid">\n', '<div class="grid">\n\n  ' + ROW1 + casesA + '\n\n  ' + ROW2);

/* 4.6 弹层的 .sheet 后代选择器收窄，避免命中方案 I 的内容纸 */
out = out.replace(/\.sheet (h4|\.shsub|\.sum|ul|li|\.ld|\.lv)/g, '.sheet-mask .sheet $1');

/* 4.7 gauge 生成器插到 JS 里 */
out = out.replace('  var body = document.body;', gaugeJs + '\n\n  var body = document.body;');

fs.writeFileSync(path.join(DIR, '结算页方案_十套并列.html'), out, 'utf8');
console.log('已生成', out.length, 'bytes；第二组 case 数 =', nCase);
