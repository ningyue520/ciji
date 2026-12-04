/* 把 遮盖样式截图/_tmp/*.html 按「内容真实高度」整页截成 PNG。
   一次性起一个 Edge，逐个 navigate + 量 scrollHeight + 精确 clip，避免底部留白或截断。
   跑法：cd 改进 && node _shot_collages.js
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const ROOT = path.join(__dirname, '遮盖样式截图');
const TMP = path.join(ROOT, '_tmp');
const PORT = 9560 + Math.floor(Math.random() * 30);
const sleep = ms => new Promise(r => setTimeout(r, ms));

// body{width:Npx} 里写死的宽度，跟 _make_cover_collages.py 的 page(...,width) 对齐
const WIDTH = {
  '01_五方案对照_浅色': 1120,
  '02_五方案对照_深色': 1120,
  '03_自适应_五档宽度': 1320,
  '04_三态点击': 1120,
  '05_四主题': 1270,
  '06_极窄极宽_BC': 1120,
  '07_B加长_跟展开一样长': 1460,
  '08_B加长_四主题与窄宽屏': 1320,
};

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_collage_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=1500,1000', 'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 90; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(200);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id); pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
    }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');

  for (const name of Object.keys(WIDTH)) {
    const html = path.join(TMP, name + '.html');
    const out = path.join(ROOT, name + '.png');
    if (!fs.existsSync(html)) { console.log('跳过（无 html）', name); continue; }
    const W = WIDTH[name];
    const url = 'file:///' + html.replace(/\\/g, '/');
    // 每次都先回到同一个小视口，避免沿用上一张的高度让 scrollHeight 滚雪球
    await send('Emulation.setDeviceMetricsOverride', {
      width: W, height: 700, deviceScaleFactor: 1, mobile: false
    });
    await send('Page.navigate', { url });
    await sleep(1100); // 内嵌 base64 大图解码需要一点时间
    const expr = 'JSON.stringify({'
      // 用 body 子元素的最大 bottom，不受视口高度撑高影响
      + 'h:Math.ceil(Math.max.apply(null,[].slice.call(document.body.children)'
      +   '.map(function(e){return e.getBoundingClientRect().bottom;})))+6,'
      + 'imgs:[].slice.call(document.images).map(function(i){return i.complete&&i.naturalWidth>0;})})';
    let r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
    let info = JSON.parse(r.result.value);
    if (info.imgs.some(x => !x)) {
      await sleep(900);
      r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
      info = JSON.parse(r.result.value);
    }
    const H = Math.max(120, info.h);
    if (info.imgs.some(x => !x)) console.log('！有图未加载', name);
    await send('Emulation.setDeviceMetricsOverride', {
      width: W, height: H, deviceScaleFactor: 1, mobile: false
    });
    await sleep(250);
    const s = await send('Page.captureScreenshot', {
      format: 'png', captureBeyondViewport: true,
      clip: { x: 0, y: 0, width: W, height: H, scale: 1 }
    });
    fs.writeFileSync(out, Buffer.from(s.data, 'base64'));
    console.log('已存', name + '.png', W + 'x' + H, fs.statSync(out).size, 'bytes');
  }
  ws.close(); proc.kill(); process.exit(0);
})();
