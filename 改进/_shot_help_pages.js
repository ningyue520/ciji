/* 把「每个有说明的页面长什么样 + 点开 ? 后写了什么」逐页拍成对照图。
   只读源码、只生成截图，不修改主程序。
   跑法：cd 改进 && node _shot_help_pages.js
   产物：改进/使用说明截图/ 下的 NN_页面名.png（左页面 / 右本页说明）、00_总览.png、09_全部说明.png
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const SRC = path.resolve(__dirname, '../下方中文释义版/源码/词记主程序.html');
const OUT = path.join(__dirname, '使用说明截图');
const RAW = path.join(OUT, '原图');
fs.mkdirSync(RAW, { recursive: true });

const PAGES = [
  { k: 'home',     n: '今日学习',   q: '首页不挂 ?（顶栏已满、首页锁死一屏）；这一节在设置页「怎么用 / 帮助」里看' },
  { k: 'all',      n: '全部单词',   q: '右上角有 ?；还有两条首次现场气泡' },
  { k: 'phd',      n: '短语详情',   q: '右上角有 ?；同族短语处有一条首次现场气泡' },
  { k: 'detail',   n: '单词详情',   q: '右上角有 ?' },
  { k: 'wrong',    n: '生词本',     q: '右上角有 ?' },
  { k: 'hwprint',  n: '手抄词打印', q: '右上角有 ?' },
  { k: 'stats',    n: '学习统计',   q: '右上角有 ?' },
  { k: 'settings', n: '设置',       q: '右上角有 ?；页面最底部还有「怎么用 / 帮助」看全量' }
];

const sleep = ms => new Promise(r => setTimeout(r, ms));
const fileUrl = p => 'file:///' + p.replace(/\\/g, '/');

(async () => {
  const udd = path.join(os.tmpdir(), 'wn_help_shot_' + Date.now());
  const PORT = 9600 + Math.floor(Math.random() * 30);
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=800,1000', 'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 90; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json(); if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(200);
  }
  if (!list) { console.error('CDP 连不上'); proc.kill(); process.exit(1); }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) { const { res, rej } = pend.get(d.id); pend.delete(d.id); d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result); }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej }); ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');

  const viewport = (w, h) => send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 2, mobile: false });
  const evalJS = async code => {
    const r = await send('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text);
    return r.result.value;
  };
  const shot = async (file, full) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: !!full });
    fs.writeFileSync(file, Buffer.from(s.data, 'base64'));
  };
  const goto = async (p, wait) => { await send('Page.navigate', { url: fileUrl(p) }); await sleep(wait || 700); };

  /* ---------- 1. 逐页拍「页面原貌」与「本页说明」 ---------- */
  /* WN_PAIRS_ONLY=1 时跳过拍图，复用 原图/ 里已有的 PNG 重新拼版 */
  if (!process.env.WN_PAIRS_ONLY) {
  await viewport(360, 800);
  await goto(SRC, 4200);

  for (const p of PAGES) {
    const go = `(async function(){
      var V=${JSON.stringify(p.k)}, o={v:V};
      var s=function(ms){return new Promise(function(r){setTimeout(r,ms);});};
      try{ settings.theme='light'; applyTheme(); }catch(e){}   /* 跟用户手机截图一致：浅色 */
      try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
      try{ closeModal(); }catch(e){}
      var hash='#/'+V;
      if(V==='detail'){
        var w0=(typeof words!=='undefined'&&words.length)?words[0]:null;
        hash='#/detail?id='+encodeURIComponent(w0?String(w0.id):'government');
      }
      if(V==='phd'){
        try{ ensurePhraseData(function(){}); }catch(e){}
        await s(1500);
        var key='look up';
        try{ var ix=phBuild(); if(ix&&ix.keyOf&&ix.keyOf.size) key=ix.keyOf.keys().next().value; }catch(e){}
        hash='#/phd?p='+encodeURIComponent(key);
      }
      location.hash=hash;
      await s(420);
      try{ renderView(); }catch(e){ o.renderErr=String(e); }
      await s(620);
      if(V==='wrong'){
        try{
          var ws=words.filter(function(w){return w&&w.id!=null&&!w.archived;}).slice(0,3);
          ws.forEach(function(w,i){ w.lapseTotal=[3,2,1][i]; w.markAt=Date.now()-i*3600000; w.mark=0; w.archived=false; });
          wrongMode='rank'; renderWrong();
        }catch(e){ o.wrongErr=String(e); }
      }
      if(V==='settings'){
        try{ var el=document.getElementById('view-settings'); if(el) el.scrollTop=el.scrollHeight; }catch(e){}
      }
      try{ hideHelpTip(); cancelTipPending(); }catch(e){}
      o.title=(document.getElementById('mhTitle')||{}).textContent;
      o.q=(document.getElementById('mhHelp')||{}).style.display;
      o.hasWords=(typeof words!=='undefined')?words.length:-1;
      return o;
    })()`;
    const info = await evalJS(go);
    console.log('页面', p.k, JSON.stringify(info));
    await sleep(250);
    await shot(path.join(RAW, '_p_' + p.k + '.png'), false);

    const open = `(async function(){
      var V=${JSON.stringify(p.k)}, o={v:V};
      try{ hideHelpTip(); cancelTipPending(); }catch(e){}
      var q=document.getElementById('mhHelp');
      if(V==='home'){ openHelp('home'); }        /* 首页不挂 ?：单截这一节看文案 */
      else if(q && q.style.display!=='none'){ q.click(); }
      else { openHelp(V,true); }
      var box=document.getElementById('wnModalBox');
      if(box){ box.style.maxHeight='none'; box.style.top='52px'; }
      var mb=document.getElementById('wnModalBody'); if(mb) mb.style.overflow='visible';
      o.items=document.querySelectorAll('#wnModalBody .help-item').length;
      o.title=(document.getElementById('wnModalTitle')||{}).textContent;
      o.bodyH=mb?mb.scrollHeight:0;
      return o;
    })()`;
    const info2 = await evalJS(open);
    console.log('说明', p.k, JSON.stringify(info2));
    await sleep(250);
    await shot(path.join(RAW, '_h_' + p.k + '.png'), false);
    await evalJS('try{closeModal();}catch(e){}');
  }

  /* ---------- 2. 设置页「看全部说明」长图 ---------- */
  await evalJS(`(function(){
    try{ hideHelpTip(); cancelTipPending(); closeModal(); }catch(e){}
    location.hash='#/settings'; renderView();
    openHelp(null);
    var box=document.getElementById('wnModalBox');
    if(box){ box.style.maxHeight='none'; box.style.top='52px'; }
    var mb=document.getElementById('wnModalBody'); if(mb) mb.style.overflow='visible';
    return mb?mb.scrollHeight:0;
  })()`);
  await sleep(600);
  const need = await evalJS(`(function(){var b=document.getElementById('wnModalBox');return b?Math.ceil(b.getBoundingClientRect().height)+150:2200;})()`);
  await viewport(360, Math.max(900, Math.min(2600, need)));   /* 视口跟着内容走，不留大片空白 */
  await sleep(400);
  await shot(path.join(OUT, '09_全部说明_设置页打开.png'), false);
  await evalJS('try{closeModal();}catch(e){}');
  }

  /* ---------- 3. 每页一张「左页面 / 右说明」拼图 ----------
     截图用 base64 内嵌：file:// 页面引子目录相对路径的图片会被浏览器挡掉。 */
  const dataImg = f => 'data:image/png;base64,' + fs.readFileSync(path.join(RAW, f)).toString('base64');
  const pairHtml = p => `<!doctype html><html><head><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;background:#EFE9DA;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:#3A342B;}
    .hd{padding:14px 18px 10px;background:#3A342B;color:#FFF9EC;}
    .hd b{font-size:19px;}.hd span{display:block;margin-top:4px;font-size:12px;opacity:.82;line-height:1.5;}
    .cols{display:flex;gap:14px;padding:14px 18px 18px;align-items:flex-start;}
    .col{flex:0 0 360px;}
    .cap{font-size:12px;font-weight:700;margin:0 0 7px;color:#6B5B3E;}
    img{display:block;width:360px;border:1px solid #C9BB97;border-radius:8px;background:#fff;}
    .ft{padding:0 18px 16px;font-size:11px;color:#8A8374;line-height:1.6;}
  </style></head><body>
    <div class="hd"><b>${p.n}</b><span>${p.q}</span></div>
    <div class="cols">
      <div class="col"><div class="cap">① 页面原貌（360×800，浅色主题）</div><img src="${dataImg('_p_' + p.k + '.png')}"></div>
      <div class="col"><div class="cap">${p.k === 'home' ? '② 这一节的说明文字（从全量里单独截出）' : '② 点小 ? 后的本页说明'}</div><img src="${dataImg('_h_' + p.k + '.png')}"></div>
    </div>
    <div class="ft">右图为了把文字一次拍全，弹层拉高了；手机上真实使用时内容在弹层里上下滚动。说明文字全部来自同一份 HELP_DATA。</div>
  </body></html>`;
  for (let i = 0; i < PAGES.length; i++) {
    const p = PAGES[i];
    const hp = path.join(RAW, '_pair_' + p.k + '.html');
    fs.writeFileSync(hp, pairHtml(p), 'utf8');
    await viewport(800, 1000);
    await goto(hp, 650);
    const name = String(i + 1).padStart(2, '0') + '_' + p.n + '.png';
    await shot(path.join(OUT, name), true);
    fs.unlinkSync(hp);                 /* 内嵌 base64 的临时页不留 */
    console.log('拼图', name);
  }

  /* ---------- 4. 八个页面原貌总览 ---------- */
  const grid = `<!doctype html><html><head><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;background:#EFE9DA;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:#3A342B;}
    .hd{padding:14px 18px;background:#3A342B;color:#FFF9EC;font-size:19px;font-weight:700;}
    .hd span{display:block;font-size:12px;font-weight:400;opacity:.82;margin-top:4px;}
    .g{display:flex;flex-wrap:wrap;gap:12px;padding:14px 18px 20px;}
    .c{width:230px;background:#FFF9EC;border:1px solid #C9BB97;border-radius:10px;padding:8px;}
    .c b{display:block;font-size:13px;margin-bottom:6px;}
    .c img{display:block;width:212px;border:1px solid #DDD2B8;border-radius:5px;}
    .c small{display:block;font-size:10px;color:#8A8374;margin-top:6px;line-height:1.4;}
  </style></head><body>
    <div class="hd">有说明书的 8 个页面<span>首页不挂小 ?，其余 7 页顶栏右上角都有一个；设置页最底部还有全量入口</span></div>
    <div class="g">${PAGES.map(p => `<div class="c"><b>${p.n}</b><img src="${dataImg('_p_' + p.k + '.png')}"><small>${p.q}</small></div>`).join('')}</div>
  </body></html>`;
  const gp = path.join(RAW, '_grid.html');
  fs.writeFileSync(gp, grid, 'utf8');
  await viewport(800, 1000);
  await goto(gp, 700);
  await shot(path.join(OUT, '00_总览_八个页面.png'), true);
  fs.unlinkSync(gp);
  console.log('总览 00_总览_八个页面.png');

  ws.close(); proc.kill();
  console.log('完成，输出目录', OUT);
  process.exit(0);
})().catch(e => { console.error('失败', e); process.exit(1); });
