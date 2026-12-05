/* 词记 v10.0 · 平板横竖屏全站深度适配验收探针
   用法：node 改进/_probe_tablet.js [htmlPath] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const BROWSER = [
  process.env.WN_BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  process.env.LOCALAPPDATA ? path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe') : '',
].find(p => p && fs.existsSync(p));
if (!BROWSER) { console.error('找不到可用 Chrome/Edge'); process.exit(1); }

const ROOT = path.resolve(__dirname, '..');
const HTML = path.resolve(process.argv[2] || path.join(ROOT, '下方中文释义版/源码/词记主程序.html'));
const URL = 'file:///' + HTML.replace(/\\/g, '/');
const SHOT_DIR = path.join(
  'C:/Users/momo/.gemini/antigravity/brain/ca0c3830-4032-4868-bfc2-417d8cad452c/scratch/tablet_after'
);
fs.mkdirSync(SHOT_DIR, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const results = [];
function record(group, name, pass, detail = '') {
  results.push({ group, name, pass: !!pass, detail: String(detail || '') });
  console.log(`[${pass ? 'PASS' : 'FAIL'}] [${group}] ${name}${detail ? ' -> ' + detail : ''}`);
}

(async () => {
  const port = 9668;
  const udd = path.join(os.tmpdir(), 'wn_tablet_probe_' + Date.now());
  const proc = spawn(BROWSER, [
    '--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
    '--allow-file-access-from-files','--hide-scrollbars',
    '--user-data-dir=' + udd,'--remote-debugging-port=' + port,'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 80; i++) {
    try { list = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json(); if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(120);
  }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  const consoleErrors = [], pageErrors = [];
  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) { const {res,rej}=pend.get(d.id); pend.delete(d.id); d.error?rej(new Error(JSON.stringify(d.error))):res(d.result); return; }
    if (d.method === 'Runtime.consoleAPICalled' && d.params?.type === 'error') consoleErrors.push((d.params.args||[]).map(a=>a.value??a.description).join(' '));
    if (d.method === 'Runtime.exceptionThrown' && d.params?.exceptionDetails) pageErrors.push(d.params.exceptionDetails.text || 'err');
  };
  const send = (m, p={}) => new Promise((res,rej)=>{ const id=++seq; pend.set(id,{res,rej}); ws.send(JSON.stringify({id,method:m,params:p})); });
  await new Promise(r => ws.onopen = r);
  await send('Page.enable'); await send('Runtime.enable');

  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.text || 'EvalErr');
    return r.result ? r.result.value : undefined;
  };
  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(SHOT_DIR, name), Buffer.from(r.data, 'base64'));
  };

  try {
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1.5, mobile: false });
    await send('Page.navigate', { url: URL });
    for (let i=0;i<60;i++){ if (await ev('document.readyState==="complete" && typeof words!=="undefined" && typeof renderStartPanel==="function"')) break; await sleep(100); }
    await sleep(300);

    // 预置丰富测试数据
    await ev(`(() => {
      localStorage.clear(); seedData(); settings.onboarded = true; settings.theme = "paper";
      ensureDailyNew();
      for(let i=0;i<6;i++) knowWord(words[i].id);
      for(let i=6;i<10;i++) forgetWord(words[i].id);
      for(let i=0;i<5;i++) toggleHandwrite(words[i].id);
      for(let i=0;i<4;i++) quickForget[String(words[i].id)] = { n: 4-i, lastAt: Date.now()-i*60000, book: "cet4", word: words[i].word };
      flushSave(); applyTheme(); renderAllViews();
    })()`);
    await sleep(250);

    // ===== 1. 平板横屏 1280x800（纸感 + 全页面截图） =====
    await ev('location.hash="#/home"; mSessionActive=false; renderAllViews();'); await sleep(260);
    const landHome = await ev(`(() => {
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      const sp = document.querySelector("#deckArea.home-flex > .sp2").getBoundingClientRect();
      const ft = document.querySelector("#deckArea.home-flex > .home-foot").getBoundingClientRect();
      const hdr = document.getElementById("mobileHeader").getBoundingClientRect();
      return {
        tbW: Math.round(tb.width), tbH: Math.round(tb.height), tbLeft: Math.round(tb.left),
        hdrLeft: Math.round(hdr.left),
        spLeft: Math.round(sp.left), spRight: Math.round(sp.right),
        ftLeft: Math.round(ft.left), ftRight: Math.round(ft.right),
        sideBySide: ft.left >= sp.right - 2 && Math.abs((sp.top + sp.height/2) - (ft.top + ft.height/2)) < 120,
        ovX: document.documentElement.scrollWidth - window.innerWidth
      };
    })()`);
    await shot('land_1280_01_home.png');
    record('横屏1280x800', '左侧82px导航轨+首页左右双栏并列零溢出',
      landHome.tbW <= 90 && landHome.tbH >= 750 && landHome.hdrLeft >= 78 && landHome.sideBySide && landHome.ovX <= 0,
      JSON.stringify(landHome));

    await ev('startSession();'); await sleep(280);
    const landCard = await ev(`(() => {
      const c = document.querySelector("#deckArea .card").getBoundingClientRect();
      const d = document.getElementById("deckArea").getBoundingClientRect();
      const wFs = parseFloat(getComputedStyle(document.querySelector("#deckArea .card .word")).fontSize);
      return { cardW: Math.round(c.width), cardH: Math.round(c.height), cardTop: Math.round(c.top - d.top), deckH: Math.round(d.height), wFs, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1280_02_card.png');
    record('横屏1280x800', '背词卡片居中宽~660且垂直居中大字号',
      landCard.cardW >= 620 && landCard.cardW <= 680 && landCard.cardTop >= 30 && landCard.wFs >= 40 && landCard.ovX <= 0,
      JSON.stringify(landCard));

    await ev('mhBackAct(); location.hash="#/all";'); await sleep(280);
    const landAll = await ev(`(() => ({
      cols2: !!document.querySelector("#allList .all-vs-row.cols-2"),
      ovX: document.documentElement.scrollWidth - window.innerWidth
    }))()`);
    await shot('land_1280_03_all.png');
    record('横屏1280x800', '全部单词双列且无横向溢出', landAll.cols2 && landAll.ovX <= 0, JSON.stringify(landAll));

    // 打开速记配置弹层核查横向居中是否避开左侧导航轨
    await ev('document.getElementById("qnEntryBtn").click();'); await sleep(260);
    const landQnSheet = await ev(`(() => {
      const s = document.getElementById("qnSheet").getBoundingClientRect();
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      const centerExpected = tb.right + (window.innerWidth - tb.right) / 2;
      const centerActual = s.left + s.width / 2;
      return { sheetLeft: Math.round(s.left), tbRight: Math.round(tb.right), centerDiff: Math.round(Math.abs(centerExpected - centerActual)) };
    })()`);
    await shot('land_1280_09_qn_cfg.png');
    record('横屏1280x800', '速记半屏弹层避开导航轨并在主区严格居中',
      landQnSheet.sheetLeft >= landQnSheet.tbRight && landQnSheet.centerDiff <= 4,
      JSON.stringify(landQnSheet));
    await ev('closeQnConfig();'); await sleep(150);

    await ev('location.hash="#/wrong";'); await sleep(250);
    const landWrong = await ev(`(() => {
      const rows = document.querySelectorAll("#wrongList .word-row.simple");
      const r0 = rows[0].getBoundingClientRect(), r1 = rows[1].getBoundingClientRect();
      return { count: rows.length, twoCols: Math.abs(r0.top - r1.top) < 8 && r1.left > r0.right, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1280_04_wrong.png');
    record('横屏1280x800', '生词本2列对齐零溢出', landWrong.twoCols && landWrong.ovX <= 0, JSON.stringify(landWrong));

    await ev('location.hash="#/stats";'); await sleep(250);
    const landStats = await ev(`(() => {
      const panels = Array.from(document.querySelectorAll("#statsWrap > .st-panel"));
      const chartP = panels[1].getBoundingClientRect(), presP = panels[2].getBoundingClientRect();
      return { panelsLen: panels.length, twoCols: Math.abs(chartP.top - presP.top) < 8 && presP.left > chartP.right, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1280_05_stats.png');
    record('横屏1280x800', '统计页2列仪表盘零溢出', landStats.twoCols && landStats.ovX <= 0, JSON.stringify(landStats));

    await ev('location.hash="#/settings";'); await sleep(250);
    const landSet = await ev(`(() => {
      const ps = Array.from(document.querySelectorAll("#view-settings > .panel"));
      const r0 = ps[0].getBoundingClientRect(), r1 = ps[1].getBoundingClientRect();
      return { twoCols: r1.left > r0.right && Math.abs(r0.top - r1.top) < 8, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1280_06_settings.png');
    record('横屏1280x800', '设置页双列面板零溢出', landSet.twoCols && landSet.ovX <= 0, JSON.stringify(landSet));

    await ev('location.hash="#/hwprint";'); await sleep(280);
    const landHw = await ev(`(() => {
      const tools = document.getElementById("a4Tools").getBoundingClientRect();
      const prev = document.getElementById("a4Preview").getBoundingClientRect();
      const paper = document.querySelector("#a4Preview .a4-paper").getBoundingClientRect();
      return { splitCols: prev.left > tools.right - 2 && prev.top < tools.bottom, paperFits: paper.right <= prev.right + 2, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1280_07_hwprint.png');
    record('横屏1280x800', '手抄词打印页左控右纸双栏且A4纸完全不溢出', landHw.splitCols && landHw.paperFits && landHw.ovX <= 0, JSON.stringify(landHw));

    await ev('location.hash="#/detail?id="+encodeURIComponent(words[0].id);'); await sleep(450);
    await shot('land_1280_08_detail.png');

    // ===== 2. 4:3 平板横屏 1024x768（深色主题验证） =====
    await send('Emulation.setDeviceMetricsOverride', { width: 1024, height: 768, deviceScaleFactor: 1.5, mobile: false });
    await ev('settings.theme="dark"; applyTheme(); location.hash="#/home"; mSessionActive=false; renderAllViews(); window.__onViewportChanged&&window.__onViewportChanged();');
    await sleep(300);
    const land1024 = await ev(`(() => {
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      const sp = document.querySelector("#deckArea.home-flex > .sp2").getBoundingClientRect();
      const ft = document.querySelector("#deckArea.home-flex > .home-foot").getBoundingClientRect();
      return { tbW: Math.round(tb.width), sideBySide: ft.left >= sp.right - 2, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('land_1024_dark_home.png');
    record('横屏1024x768深色', '左侧导航轨与双栏首页零溢出', land1024.tbW <= 90 && land1024.sideBySide && land1024.ovX <= 0, JSON.stringify(land1024));

    // ===== 3. 平板竖屏 800x1280（纸感主题） =====
    await send('Emulation.setDeviceMetricsOverride', { width: 800, height: 1280, deviceScaleFactor: 1.5, mobile: false });
    await ev('settings.theme="paper"; applyTheme(); location.hash="#/home"; mSessionActive=false; renderAllViews(); window.__onViewportChanged&&window.__onViewportChanged();');
    await sleep(300);
    const portHome = await ev(`(() => {
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      const sp = document.querySelector("#deckArea.home-flex > .sp2").getBoundingClientRect();
      const ft = document.querySelector("#deckArea.home-flex > .home-foot").getBoundingClientRect();
      return { isBottomBar: tb.width >= 750 && tb.height <= 70, stacked: ft.top >= sp.bottom, ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('port_800_01_home.png');
    record('竖屏800x1280', '底栏回归+首页上下均衡居中', portHome.isBottomBar && portHome.stacked && portHome.ovX <= 0, JSON.stringify(portHome));

    await ev('startSession();'); await sleep(300);
    const portCard = await ev(`(() => {
      const c = document.querySelector("#deckArea .card").getBoundingClientRect();
      const d = document.getElementById("deckArea").getBoundingClientRect();
      return { cardW: Math.round(c.width), cardTop: Math.round(c.top - d.top), deckH: Math.round(d.height), ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    await shot('port_800_02_card.png');
    record('竖屏800x1280', '背词卡片宽~600且垂直居中', portCard.cardW >= 570 && portCard.cardW <= 630 && portCard.cardTop >= 80 && portCard.ovX <= 0, JSON.stringify(portCard));

    // 动态旋转压力验证：竖屏卡流中直接旋转成横屏 -> 再转回竖屏
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1.5, mobile: false });
    await ev('window.__onViewportChanged&&window.__onViewportChanged();');
    await sleep(320);
    const rotLandCard = await ev(`(() => {
      const c = document.querySelector("#deckArea .card").getBoundingClientRect();
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      return { cardW: Math.round(c.width), cardH: Math.round(c.height), railW: Math.round(tb.width) };
    })()`);
    await send('Emulation.setDeviceMetricsOverride', { width: 800, height: 1280, deviceScaleFactor: 1.5, mobile: false });
    await ev('window.__onViewportChanged&&window.__onViewportChanged();');
    await sleep(320);
    const rotPortCard = await ev(`(() => {
      const c = document.querySelector("#deckArea .card").getBoundingClientRect();
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      return { cardW: Math.round(c.width), cardH: Math.round(c.height), barW: Math.round(tb.width) };
    })()`);
    record('动态旋转', '卡片流中 竖屏→横屏→竖屏 自动切换导航轨与卡片几何尺寸',
      rotLandCard.railW <= 90 && rotLandCard.cardW >= 620 && rotPortCard.barW >= 750 && rotPortCard.cardW <= 630,
      JSON.stringify({ rotLandCard, rotPortCard }));

    await ev('mhBackAct(); location.hash="#/all";'); await sleep(260);
    await shot('port_800_03_all.png');
    await ev('location.hash="#/hwprint";'); await sleep(280);
    await shot('port_800_07_hwprint.png');

    // ===== 4. 手机竖屏对照 400x840（确保手机端零退化） =====
    await send('Emulation.setDeviceMetricsOverride', { width: 400, height: 840, deviceScaleFactor: 2, mobile: true });
    await ev('location.hash="#/home"; mSessionActive=false; renderAllViews(); window.__onViewportChanged&&window.__onViewportChanged();');
    await sleep(280);
    await ev('startSession();'); await sleep(280);
    const mobCheck = await ev(`(() => {
      const tb = document.getElementById("tabbar").getBoundingClientRect();
      const c = document.querySelector("#deckArea .card").getBoundingClientRect();
      const d = document.getElementById("deckArea").getBoundingClientRect();
      return { barH: Math.round(tb.height), barW: Math.round(tb.width), cardTop: Math.round(c.top - d.top), ovX: document.documentElement.scrollWidth - window.innerWidth };
    })()`);
    record('手机400x840对照', '手机端保持底栏与原版 top=15 定位', mobCheck.barW >= 390 && mobCheck.barH <= 60 && mobCheck.cardTop === 15 && mobCheck.ovX <= 0, JSON.stringify(mobCheck));

    record('运行时纯净', '全程 console.error=0 且 pageerror=0',
      consoleErrors.length === 0 && pageErrors.length === 0,
      `console=${consoleErrors.length}, page=${pageErrors.length}`);
  } finally {
    ws.close(); proc.kill();
    try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  }

  const failed = results.filter(r => !r.pass);
  console.log(`\n=== 汇总: ${results.length - failed.length}/${results.length} 通过, ${failed.length} 失败 ===`);
  if (failed.length) {
    failed.forEach(f => console.error(`  FAIL: [${f.group}] ${f.name} -> ${f.detail}`));
    process.exit(1);
  }
})();
