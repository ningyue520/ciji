/* 词记 v10.1 · 开发者调试台 48 场景全走通与存档逐字节隔离验收探针
   用法：node 改进/_probe_dbg_console.js [htmlPath] */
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
const SHOT_DIR = path.join(os.tmpdir(), 'wn_dbg_shots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const results = [];
function record(name, pass, detail = '') {
  results.push({ name, pass: !!pass, detail: String(detail || '') });
  console.log(`[${pass ? 'PASS' : 'FAIL'}] ${name}${detail ? ' -> ' + detail : ''}`);
}

(async () => {
  const port = 9671;
  const udd = path.join(os.tmpdir(), 'wn_dbg_probe_' + Date.now());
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
  const waitReady = async (extraCond = 'true') => {
    for (let i = 0; i < 80; i++) {
      try {
        const ok = await ev(`document.readyState==="complete" && typeof words!=="undefined" && typeof renderStartPanel==="function" && (${extraCond})`);
        if (ok) { await sleep(120); return true; }
      } catch (e) {}
      await sleep(100);
    }
    throw new Error('waitReady timeout: ' + extraCond);
  };
  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(SHOT_DIR, name), Buffer.from(r.data, 'base64'));
  };

  try {
    await send('Emulation.setDeviceMetricsOverride', { width: 400, height: 840, deviceScaleFactor: 2, mobile: true });
    await send('Page.navigate', { url: URL });
    await waitReady('words.length > 1000');

    // 1. 构造真实用户进度，记录逐字节快照
    const preSnap = await ev(`(() => {
      localStorage.clear();
      seedData();
      settings.onboarded = true;
      settings.theme = "paper";
      ensureDailyNew();
      for(let i=0;i<8;i++) knowWord(words[i].id);
      forgetWord(words[8].id);
      cycleMark(words[9].id);
      saveLocalSnapshot("测试快照");
      _saveDirty = true; flushSave();
      return {
        v1: localStorage.getItem("wordnote_state_v1"),
        snaps: localStorage.getItem("wordnote_state_v1_snaps"),
        diag: localStorage.getItem("wordnote_diag_v1")
      };
    })()`);
    record('1. 预置真实用户存档', !!(preSnap.v1 && preSnap.v1.length > 200), `v1Bytes=${preSnap.v1.length}`);

    // 2. 从设置页找到并点击「进入调试台」
    await ev(`location.hash="#/settings";`);
    await sleep(250);
    const hasEntry = await ev(`(() => {
      const btn = document.getElementById("openDbgConsoleBtn");
      const r = btn && btn.getBoundingClientRect();
      return !!(btn && r && r.width > 0 && r.height > 0);
    })()`);
    record('2. 设置页开发者调试台入口可见', hasEntry);

    await ev(`window.__dbgOldPage = 1; document.getElementById("openDbgConsoleBtn").click();`);
    await waitReady('window.__dbgOldPage === undefined && typeof DbgMode!=="undefined" && DbgMode===true && document.body.classList.contains("dbg-mode")');

    const initDbgInfo = await ev(`(() => {
      const card = document.querySelector("#deckArea .card:not(.fly-out)");
      const hud = document.getElementById("dbgHud");
      const bar = document.getElementById("dbgBar");
      const tab = document.getElementById("tabbar");
      const hdr = document.getElementById("mobileHeader");
      const cr = card ? card.getBoundingClientRect() : null;
      const hr = hud ? hud.getBoundingClientRect() : null;
      const br = bar ? bar.getBoundingClientRect() : null;
      return {
        lsState: LS_STATE,
        wordsLen: words.length,
        hasRealCard: !!(card && card.querySelector(".word")),
        hasHdr: !!(hdr && hdr.offsetHeight > 0),
        hasTab: !!(tab && tab.offsetHeight > 0),
        hudPt1: document.getElementById("dbgPt1")?.textContent || "",
        hudPt2: document.getElementById("dbgPt2")?.textContent || "",
        hudNums: document.getElementById("dbgNumsBtn")?.textContent.replace(/\\s+/g," ").trim() || "",
        noOverlap: !!(cr && hr && br && hr.bottom <= cr.top + 1 && cr.bottom <= br.top + 1),
        overflowX: document.documentElement.scrollWidth - window.innerWidth,
        word0: words[0]?.word || "",
        word0HasMean: !!(words[0]?.meanings?.length && words[0]?.phonetic)
      };
    })()`);
    record('3. 进入调试台且界面复用+不遮卡片', initDbgInfo.lsState==='wordnote_state_dbg' && initDbgInfo.wordsLen===90 && initDbgInfo.hasRealCard && initDbgInfo.hasHdr && initDbgInfo.hasTab && initDbgInfo.noOverlap && initDbgInfo.overflowX<=0 && initDbgInfo.word0HasMean, JSON.stringify(initDbgInfo));
    await shot('dbg_mobile_01.png');

    // 3. 逐条跑完 01 ~ 48 真实卡片操作
    let allClickedOk = true;
    for (let n = 1; n <= 48; n++) {
      if (n > 1) {
        await ev(`window.__dbgOldPage = 1; dbgSetupScene(${n}, false)`);
        await waitReady(`window.__dbgOldPage === undefined && typeof DbgMode!=="undefined" && DbgMode===true && dbgReadMeta().scene===${n}`);
      }
      if (n === 47) {
        await ev(`dbgToggleCellsPop()`);
        await sleep(150);
        const popOk = await ev(`(() => {
          const p = document.getElementById("dbgCellsPop");
          const rows = p ? p.querySelectorAll(".dbg-pop-row") : [];
          const onCells = p ? p.querySelectorAll(".sp2-cells i.on") : [];
          return !!(p && p.classList.contains("on") && rows.length === 3 && onCells.length === 60);
        })()`);
        record('4. 场景47点击左上角展开三行20格进度条', popOk);
        await shot('dbg_mobile_47_pop.png');
        await ev(`dbgToggleCellsPop()`);
      }

      const stepActs = await ev(`DBG_SCENES.find(x=>x.n===${n}).steps.map(s=>s.act)`);
      for (let si = 0; si < stepActs.length; si++) {
        const wantAct = stepActs[si];
        const btnAct = wantAct === '回炉' ? 'forget' : 'next';
        // 等待当前最前面的非退场卡片
        let clicked = false;
        for (let t = 0; t < 40; t++) {
          clicked = await ev(`(() => {
            const c = document.querySelector("#deckArea .card:not(.fly-out)");
            if(!c) return false;
            const b = c.querySelector('[data-act="${btnAct}"]');
            if(!b) return false;
            b.click();
            return true;
          })()`);
          if (clicked) break;
          await sleep(100);
        }
        if (!clicked) { allClickedOk = false; break; }
        // 等待退场动画与后处理落盘
        await sleep(wantAct === '回炉' ? 620 : 480);
      }
      const hasRec = await ev(`!!dbgReadMeta().records[String(${n})]`);
      if (!hasRec) {
        allClickedOk = false;
        const dbgSt = await ev(`JSON.stringify({cards:document.querySelectorAll('.card').length, mActive:mSessionActive, pending:!!_dbgRuntime.pendingBefore, steps:_dbgRuntime.stepSnapshots.length, meta:dbgReadMeta()})`);
        console.log(`  ! 场景 ${n} 未生成 record ->`, dbgSt, 'pageErrors:', pageErrors, 'consoleErrors:', consoleErrors);
        break;
      }
    }
    record('5. 全部 48 条场景真实点击并写入记录', allClickedOk);

    // 4. 模拟杀进程重开（清 sessionStorage + reload）
    await ev(`window.__dbgOldPage = 1; sessionStorage.clear(); location.reload();`);
    await waitReady('window.__dbgOldPage === undefined && typeof DbgMode!=="undefined" && DbgMode===true');
    const persistCheck = await ev(`(() => {
      const m = dbgReadMeta();
      return {
        dbg: DbgMode,
        cnt: Object.keys(m.records||{}).length,
        scene: m.scene
      };
    })()`);
    record('6. 模拟杀进程重开仍在调试模式且进度保留', persistCheck.dbg===true && persistCheck.cnt===48, JSON.stringify(persistCheck));

    // 5. 验证纯文本报告格式并打印全文
    const reportText = await ev(`dbgBuildReport()`);
    const repOk = typeof reportText === 'string'
      && reportText.includes('=== 词记调试台 v4 · BUILD 10.1 ===')
      && reportText.includes('【一 · 档位 × 动作 31 条】')
      && reportText.includes('【二 · 检验搭轮 4 条】')
      && reportText.includes('【三 · 跨 4 点 5 条】')
      && reportText.includes('【四 · 场次门控 8 条】')
      && reportText.includes('已点 48 条')
      && reportText.includes('未点 0 条：无');
    record('7. 纯文本验收报告生成完整(含前/后/对错/汇总)', repOk);
    console.log('\n-------------------- 调试台实测报告全文 --------------------\n' + reportText + '\n------------------------------------------------------------\n');

    // 6. 平板横屏 / 竖屏布局检查与截图（选场景 01 验证清晰卡片）
    await ev(`window.__dbgOldPage = 1; dbgSetupScene(1, false)`);
    await waitReady('window.__dbgOldPage === undefined && typeof DbgMode!=="undefined" && DbgMode===true && dbgReadMeta().scene===1');
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1.5, mobile: false });
    await ev(`window.__onViewportChanged && window.__onViewportChanged();`);
    await sleep(300);
    const tabLandInfo = await ev(`(() => {
      const c = document.querySelector("#deckArea .card:not(.fly-out)")?.getBoundingClientRect();
      const h = document.getElementById("dbgHud")?.getBoundingClientRect();
      const b = document.getElementById("dbgBar")?.getBoundingClientRect();
      const t = document.getElementById("tabbar")?.getBoundingClientRect();
      return {
        cls: document.body.classList.contains("tablet-land"),
        overflowX: document.documentElement.scrollWidth - window.innerWidth,
        noOverlap: !!(c && h && b && t && h.bottom <= c.top + 1 && c.bottom <= b.top + 1 && b.left >= t.right - 1)
      };
    })()`);
    record('8. 平板横屏(1280x800)避开左侧轨且无重叠溢出', tabLandInfo.cls && tabLandInfo.overflowX<=0 && tabLandInfo.noOverlap, JSON.stringify(tabLandInfo));
    await shot('dbg_tablet_land.png');

    await send('Emulation.setDeviceMetricsOverride', { width: 800, height: 1280, deviceScaleFactor: 1.5, mobile: false });
    await ev(`window.__onViewportChanged && window.__onViewportChanged();`);
    await sleep(300);
    const tabPortInfo = await ev(`(() => {
      const c = document.querySelector("#deckArea .card:not(.fly-out)")?.getBoundingClientRect();
      const h = document.getElementById("dbgHud")?.getBoundingClientRect();
      const b = document.getElementById("dbgBar")?.getBoundingClientRect();
      return {
        cls: document.body.classList.contains("tablet-port"),
        overflowX: document.documentElement.scrollWidth - window.innerWidth,
        noOverlap: !!(c && h && b && h.bottom <= c.top + 1 && c.bottom <= b.top + 1)
      };
    })()`);
    record('9. 平板竖屏(800x1280)无重叠无横向溢出', tabPortInfo.cls && tabPortInfo.overflowX<=0 && tabPortInfo.noOverlap, JSON.stringify(tabPortInfo));
    await shot('dbg_tablet_port.png');

    // 7. 退出调试并逐字节校验正式存档 wordnote_state_v1
    await ev(`window.__dbgOldPage = 1; document.getElementById("dbgExitBtn").click();`);
    await waitReady('window.__dbgOldPage === undefined && typeof DbgMode!=="undefined" && DbgMode===false');
    const postSnap = await ev(`(() => ({
      v1: localStorage.getItem("wordnote_state_v1"),
      snaps: localStorage.getItem("wordnote_state_v1_snaps"),
      diag: localStorage.getItem("wordnote_diag_v1"),
      dbgFlag: localStorage.getItem("wordnote_dbg_mode"),
      ssFlag: sessionStorage.getItem("dbg_mode"),
      hash: location.hash
    }))()`);
    const v1Exact = postSnap.v1 === preSnap.v1;
    const snapsExact = postSnap.snaps === preSnap.snaps;
    const diagExact = postSnap.diag === preSnap.diag;
    record('10. 退出调试后 wordnote_state_v1 逐字节完全不变', v1Exact && snapsExact && diagExact && postSnap.dbgFlag===null && postSnap.ssFlag===null,
      `v1Exact=${v1Exact}, snapsExact=${snapsExact}, diagExact=${diagExact}, hash=${postSnap.hash}`);

    record('11. 全程零控制台与页面报错', consoleErrors.length === 0 && pageErrors.length === 0,
      `console=${consoleErrors.length}, page=${pageErrors.length}`);
    if (consoleErrors.length || pageErrors.length) {
      console.error('Errors:', consoleErrors, pageErrors);
    }
  } finally {
    try { ws.close(); } catch (e) {}
    try { proc.kill(); } catch (e) {}
    try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  }

  const failed = results.filter(r => !r.pass).length;
  console.log(`\n=== DBG CONSOLE PROBE SUMMARY: ${results.length - failed}/${results.length} passed, ${failed} failed ===`);
  process.exit(failed ? 1 : 0);
})();
