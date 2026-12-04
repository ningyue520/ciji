/* 首页能量条几何探针（2026-10-29）
   量 .sp2-cells 与每个格子 i 的真实尺寸/间距，并把这条区域单独截一张放大图。
   用法：node _probe_cells.js <file> <宽> <高> [theme]  （theme: light|dark|navy|ice）
   环境变量：OUT=输出 png（默认 _cells.png）、MOCK=1 造真实数据 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const W = parseInt(process.argv[3] || '324', 10);
const H = parseInt(process.argv[4] || '692', 10);
const THEME = process.argv[5] || process.env.THEME || 'dark';
const PORT = 9800 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_cell_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list || !list.some(t => t.type === 'page')) { console.error('无法连接 CDP'); try { proc.kill(); } catch (e) {} process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const logs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      logs.push('EXC: ' + ((d.exception && d.exception.description) || d.text));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 3, mobile: true });
  await send('Page.navigate', { url: TARGET });
  await sleep(2600);
  await send('Runtime.evaluate', { expression: "try{var _s=document.getElementById('wnSplash');if(_s){_s.style.display='none';}}catch(e){}" });
  await sleep(200);
  await send('Runtime.evaluate', { expression:
    'try{settings.theme=' + JSON.stringify(THEME) + ';applyTheme();renderStartPanel();}catch(e){}' });
  await sleep(600);
  await send('Runtime.evaluate', { expression: `(()=>{
      var now=Date.now(), t0=todayStart();
      words.forEach((w,i)=>{
        w.archived=false;
        if(i<8){ w.stage=1; w.learnedAt=t0-86400000*2; w.nextReviewAt=now-1000; }
        else if(i<39){ w.stage=0; w.learnedAt=t0+3600000; w.nextReviewAt=now-1000; }
        else { w.archived=true; }
      });
      renderStartPanel();
    })()` });
  await sleep(700);

  const expr = `(()=>{
    var box=document.querySelector('.sp2-cells');
    if(!box) return {err:'no .sp2-cells'};
    var br=box.getBoundingClientRect();
    var cs=getComputedStyle(box);
    var cells=[].slice.call(box.children).map(function(el){
      var r=el.getBoundingClientRect(), c=getComputedStyle(el);
      return {x:+r.x.toFixed(2), w:+r.width.toFixed(2), h:+r.height.toFixed(2),
              bg:c.backgroundColor, sh:c.boxShadow, br:c.borderRadius, tf:c.transform};
    });
    var gaps=[];
    for(var i=1;i<cells.length;i++) gaps.push(+(cells[i].x-(cells[i-1].x+cells[i-1].w)).toFixed(2));
    var rows=[].slice.call(document.querySelectorAll('.sp2-item')).map(function(el){
      var r=el.getBoundingClientRect(); var v=el.querySelector('.sp2-v');
      var k=el.querySelector('.sp2-k'), g=el.querySelector('.sp2-go'), c=el.querySelector('.sp2-cells');
      var rr=function(x){return x?+x.getBoundingClientRect().width.toFixed(2):null;};
      return {h:+r.height.toFixed(2), vText:v?v.textContent:'', vw:v?+v.getBoundingClientRect().width.toFixed(1):0,
              row:rr(el), k:rr(k), v:rr(v), go:rr(g), cells:rr(c)};
    });
    var itemCS = document.querySelector('.sp2-item') ? getComputedStyle(document.querySelector('.sp2-item')) : null;
    return {box:{x:+br.x.toFixed(2),y:+br.y.toFixed(2),w:+br.width.toFixed(2),h:+br.height.toFixed(2),gap:cs.gap,csGap:cs.columnGap},
            itemGap: itemCS ? itemCS.columnGap : '',
            n:cells.length, cw:cells[0].w, ch:cells[0].h, radius:cells[0].br, tf:cells[0].tf,
            gaps:gaps, rows:rows,
            onBg:cells.filter(function(c){return c.bg!=='rgba(0, 0, 0, 0)'})[0]||null,
            offBg:cells.filter(function(c){return c.bg==='rgba(0, 0, 0, 0)'})[0]||null};
  })()`;
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
  const v = r.result.value;
  console.log(JSON.stringify(v, null, 1));
  if (logs.length) console.log('JS异常:\n' + logs.join('\n')); else console.log('无JS异常');

  // 单独截能量条所在的一行（含左侧标签与数字），放大后便于肉眼比对
  const clipExpr = `(()=>{
    var b=document.querySelector('.sp2-cells'); if(!b) return null;
    var r=b.getBoundingClientRect();
    return {x:0, y:Math.max(0,r.y-16), width:innerWidth, height:r.height+32};
  })()`;
  const c = await send('Runtime.evaluate', { expression: clipExpr, returnByValue: true });
  let barClip = null;
  if (v && v.box) {
    barClip = { x: Math.max(0, v.box.x - 5), y: Math.max(0, v.box.y - 5),
                width: v.box.w + 10, height: v.box.h + 10 };
    const bs = await send('Page.captureScreenshot', { format: 'png', clip: { ...barClip, scale: 3 } });
    const bp = path.resolve((process.env.OUT || '_cells.png').replace(/\.png$/, '_bar.png'));
    fs.writeFileSync(bp, Buffer.from(bs.data, 'base64'));
    console.log('条带截图', bp);
  }
  const out = path.resolve(process.env.OUT || '_cells.png');
  if (c.result.value) {
    const shot = await send('Page.captureScreenshot', { format: 'png', clip: { ...c.result.value, scale: 3 } });
    fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
    console.log('截图', out);
  }
  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
