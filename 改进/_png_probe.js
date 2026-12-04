/* 纯 Node 解析 PNG + 行/列剖面测量（2026-10-27）
   本机没有 PIL / ffmpeg，看用户截图只能用 Node 自己解。
   用法：
     node _png_probe.js rows <png> [x0,x1]   → 逐行平均色，列出「相邻行差异 > 阈值」的断点
     node _png_probe.js info <png>           → 尺寸 / 关键色
     node _png_probe.js px <png> x y ...     → 取若干点颜色
   依赖：只用内置 zlib，无第三方包。
*/
const fs = require('fs');
const zlib = require('zlib');

function readPNG(file) {
  const buf = fs.readFileSync(file);
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not png');
  let off = 8, w = 0, h = 0, bitDepth = 8, colorType = 6, idat = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    const data = buf.slice(off + 8, off + 8 + len);
    if (type === 'IHDR') {
      w = data.readUInt32BE(0); h = data.readUInt32BE(4);
      bitDepth = data[8]; colorType = data[9];
    } else if (type === 'IDAT') { idat.push(data); }
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  if (bitDepth !== 8) throw new Error('only 8bit, got ' + bitDepth);
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4 }[colorType];
  if (!ch) throw new Error('colorType ' + colorType);
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = w * ch;
  const out = Buffer.alloc(h * stride);
  let p = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[p++];
    const line = raw.slice(p, p + stride); p += stride;
    const cur = out.slice(y * stride, (y + 1) * stride);
    const prev = y ? out.slice((y - 1) * stride, y * stride) : Buffer.alloc(stride);
    for (let i = 0; i < stride; i++) {
      const a = i >= ch ? cur[i - ch] : 0, b = prev[i], c = i >= ch ? prev[i - ch] : 0;
      let v = line[i];
      if (ft === 1) v += a;
      else if (ft === 2) v += b;
      else if (ft === 3) v += (a + b) >> 1;
      else if (ft === 4) {
        const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c);
        v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? b : c);
      }
      cur[i] = v & 255;
    }
  }
  return { w, h, ch, data: out };
}

function px(img, x, y) {
  const i = (y * img.w + x) * img.ch;
  return [img.data[i], img.data[i + 1], img.data[i + 2]];
}
function rowAvg(img, y, x0, x1) {
  let r = 0, g = 0, b = 0, n = 0;
  for (let x = x0; x < x1; x++) { const c = px(img, x, y); r += c[0]; g += c[1]; b += c[2]; n++; }
  return [Math.round(r / n), Math.round(g / n), Math.round(b / n)];
}
const dist = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);

const mode = process.argv[2];
const file = process.argv[3];
const img = readPNG(file);

if (mode === 'info') {
  console.log('size', img.w + 'x' + img.h, 'ch', img.ch, 'ratio 1:' + (img.h / img.w).toFixed(3));
  const probe = [0, 0.05, 0.1, 0.2, 0.5, 0.8, 0.95].map(f => Math.round(img.h * f));
  probe.forEach(y => console.log('  y=' + y, rowAvg(img, y, 2, img.w - 2).join(',')));
} else if (mode === 'px') {
  const pts = process.argv.slice(4).map(s => s.split(',').map(Number));
  pts.forEach(([x, y]) => console.log('(' + x + ',' + y + ')', px(img, x, y).join(',')));
} else if (mode === 'runs') {
  // runs <png> y0 y1 [axis=x|y] [th]  → 亮块区间（用来找文字/图形块的位置与宽度）
  const y0 = Number(process.argv[4] || 0), y1 = Number(process.argv[5] || img.h);
  const axis = process.argv[6] || 'x';
  const TH = Number(process.argv[7] || 40);
  const vals = [];
  if (axis === 'x') {
    for (let x = 0; x < img.w; x++) {
      let m = 0;
      for (let y = y0; y < y1; y++) { const c = px(img, x, y); m = Math.max(m, (c[0] + c[1] + c[2]) / 3); }
      vals.push(m);
    }
  } else {
    for (let y = y0; y < y1; y++) {
      let m = 0;
      for (let x = 0; x < img.w; x++) { const c = px(img, x, y); m = Math.max(m, (c[0] + c[1] + c[2]) / 3); }
      vals.push(m);
    }
  }
  let inRun = false, start = 0;
  const out = [];
  vals.forEach((v, i) => {
    if (v >= TH && !inRun) { inRun = true; start = i; }
    else if (v < TH && inRun) { inRun = false; if (i - start >= 2) out.push([start, i - 1]); }
  });
  if (inRun) out.push([start, vals.length - 1]);
  out.forEach(([a, b]) => console.log('run ' + a + '..' + b + '  len ' + (b - a + 1) + '  mid ' + ((a + b) / 2).toFixed(0)));
} else if (mode === 'cols') {
  const y0 = Number(process.argv[4] || 0), y1 = Number(process.argv[5] || img.h);
  const TH = Number(process.argv[6] || 6);
  let prev = null;
  const marks = [];
  for (let x = 0; x < img.w; x++) {
    let r = 0, g = 0, b = 0, n = 0;
    for (let y = y0; y < y1; y++) { const c = px(img, x, y); r += c[0]; g += c[1]; b += c[2]; n++; }
    const a = [Math.round(r / n), Math.round(g / n), Math.round(b / n)];
    if (prev) { const d = dist(a, prev); if (d > TH) marks.push([x, d, a.join(',')]); }
    prev = a;
  }
  console.log('cols with jump >' + TH + '  (y ' + y0 + '..' + y1 + ')');
  marks.forEach(([x, d, c]) => console.log(String(x).padStart(5) + '  d=' + String(d).padStart(4) + '  ' + c));
} else if (mode === 'rows') {
  let x0 = 2, x1 = img.w - 2;
  if (process.argv[4]) { [x0, x1] = process.argv[4].split(',').map(Number); }
  const TH = Number(process.argv[5] || 6);
  let prev = null;
  const marks = [];
  for (let y = 0; y < img.h; y++) {
    const a = rowAvg(img, y, x0, x1);
    if (prev) { const d = dist(a, prev); if (d > TH) marks.push([y, d, a.join(',')]); }
    prev = a;
  }
  console.log('rows with jump >' + TH + '  (x ' + x0 + '..' + x1 + ')');
  marks.forEach(([y, d, c]) => console.log(String(y).padStart(5) + '  d=' + String(d).padStart(4) + '  ' + c));
}
