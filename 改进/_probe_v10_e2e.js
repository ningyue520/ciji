/* 词记 v10.0 端到端自动化验收脚本（独立 Verifier 编写）
   用法：node 改进/_probe_v10_e2e.js [htmlPath]
   覆盖：
   1. 文件体积与冷启动 DOMContentLoaded / wordnote_syn 懒加载验证
   2. 首次引导流程（出现、跳过、走完 3 步、刷新不复现）
   3. 完整学习链路（首页数字与 20 格 → 开始 → 详情翻面懒加载与近义词 → 认识/回炉 → 结算页 → 回首页）
   4. 页面刷新持久化（模拟杀进程重开 100% 保留）
   5. v2 精简备份导出/恢复 + 本地快照回滚（单词/短语/统计/手抄）
   6. 全部单词页真虚拟滚动（19,581 词、DOM 节点数受控、滚动更新、搜索、A-Z 快跳）
   7. 生词本批量管理（批量标熟 / 批量移出）
   8. 统计页新指标（认识率、词书进度、L1~L8 分布、逻辑日 streak）
   9. 4 套主题（auto/dark/light/paper + __onSystemThemeChanged + 旧主题兼容）与 __onAndroidBack()
  10. 全程 console.error === 0 且 pageerror === 0
*/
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

if (!BROWSER) {
  console.error('找不到可用的 Chrome/Edge 浏览器');
  process.exit(1);
}

const ROOT = path.resolve(__dirname, '..');
const SRC_DIR = path.join(ROOT, '下方中文释义版', '源码');
const HTML = path.resolve(process.argv[2] || path.join(SRC_DIR, '词记主程序.html'));
const BOOKS_JS = path.join(path.dirname(HTML), 'wordnote_books.js');
const URL = 'file:///' + HTML.replace(/\\/g, '/');

const sleep = ms => new Promise(r => setTimeout(r, ms));

const results = [];
const metrics = {};

function record(group, name, pass, detail = '') {
  results.push({ group, name, pass: !!pass, detail: String(detail || '') });
  const tag = pass ? 'PASS' : 'FAIL';
  console.log(`[${tag}] [${group}] ${name}${detail ? ' -> ' + detail : ''}`);
}

async function createCdpSession(width = 400, height = 840) {
  const port = 9700 + Math.floor(Math.random() * 150);
  const udd = path.join(os.tmpdir(), 'wn_v10_e2e_' + Date.now() + '_' + Math.floor(Math.random() * 1000));
  const proc = spawn(BROWSER, [
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--no-default-browser-check',
    '--allow-file-access-from-files',
    '--hide-scrollbars',
    '--user-data-dir=' + udd,
    '--remote-debugging-port=' + port,
    `--window-size=${width},${height}`,
    'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 90; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + port + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(150);
  }
  if (!list) {
    proc.kill();
    throw new Error('无法连接到 CDP');
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0;
  const pend = new Map();
  const consoleErrors = [];
  const pageErrors = [];

  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id);
      pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
      return;
    }
    if (d.method === 'Runtime.consoleAPICalled' && d.params && d.params.type === 'error') {
      const txt = (d.params.args || []).map(a => a.value !== undefined ? String(a.value) : (a.description || a.type)).join(' ');
      consoleErrors.push(txt);
    }
    if (d.method === 'Runtime.exceptionThrown' && d.params && d.params.exceptionDetails) {
      const ed = d.params.exceptionDetails;
      const msg = (ed.exception && ed.exception.description) || ed.text || 'unknown exception';
      pageErrors.push(msg);
    }
  };

  const send = (method, params = {}) => new Promise((res, rej) => {
    const id = ++seq;
    pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width, height, deviceScaleFactor: 2, mobile: true
  });

  async function evalVal(expr) {
    const r = await send('Runtime.evaluate', {
      expression: expr,
      returnByValue: true,
      awaitPromise: true
    });
    if (r.exceptionDetails) {
      const msg = (r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text;
      throw new Error('Eval Exception: ' + msg);
    }
    return r.result ? r.result.value : undefined;
  }

  async function navigateAndWait(url = URL) {
    await send('Page.navigate', { url });
    for (let i = 0; i < 80; i++) {
      try {
        const ready = await evalVal('document.readyState === "complete" && typeof words !== "undefined" && typeof renderStartPanel === "function"');
        if (ready === true) break;
      } catch (e) {}
      await sleep(100);
    }
    await sleep(300);
  }

  async function reloadAndWait() {
    await send('Page.reload', { ignoreCache: false });
    await sleep(150);
    for (let i = 0; i < 80; i++) {
      try {
        const ready = await evalVal('document.readyState === "complete" && typeof words !== "undefined" && typeof renderStartPanel === "function"');
        if (ready === true) break;
      } catch (e) {}
      await sleep(100);
    }
    await sleep(350);
  }

  function close() {
    try { ws.close(); } catch (e) {}
    try { proc.kill(); } catch (e) {}
    try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  }

  return { send, evalVal, navigateAndWait, reloadAndWait, consoleErrors, pageErrors, close };
}

(async () => {
  let cdp = null;
  try {
    /* ========== 1. 静态体积与源码合规初检 ========== */
    const htmlStat = fs.statSync(HTML);
    const booksStat = fs.existsSync(BOOKS_JS) ? fs.statSync(BOOKS_JS) : null;
    const htmlSrc = fs.readFileSync(HTML, 'utf8');
    metrics.htmlBytes = htmlStat.size;
    metrics.htmlLines = htmlSrc.split(/\r?\n/).length;
    metrics.booksJsBytes = booksStat ? booksStat.size : 0;

    record('体积与清理', 'HTML 文件存在且显著瘦身 (<1.2MB)', htmlStat.size > 50000 && htmlStat.size < 1200000,
      `${htmlStat.size} bytes (${(htmlStat.size / 1024).toFixed(1)} KB), ${metrics.htmlLines} 行`);
    record('体积与清理', 'wordnote_books.js 已瘦身 (<4.0MB)', !!booksStat && booksStat.size < 4000000,
      booksStat ? `${booksStat.size} bytes (${(booksStat.size / 1048576).toFixed(2)} MB)` : '文件缺失');
    record('体积与清理', '已移除同步 <script src="wordnote_syn.js">', !/<script[^>]+src=["']wordnote_syn\.js["']/i.test(htmlSrc),
      '确认不阻塞首屏');
    record('体积与清理', '已清理废弃 BUILTIN_CET6 与开关门 base64 SFX_DEMO',
      !/(?:const|let|var|window\.)\s*BUILTIN_CET6\s*=/.test(htmlSrc) && !/(?:const|let|var|window\.)\s*SFX_DEMO\s*=/.test(htmlSrc),
      '源码中无 BUILTIN_CET6 / SFX_DEMO 定义');
    record('体积与清理', '版本号已更新为 BUILD 10.x', /BUILD\s*10\.[0-9]+/i.test(htmlSrc),
      '源码中检测到 BUILD 10.x');

    /* ========== 2. 启动浏览器、测量冷启动耗时与首屏状态 ========== */
    cdp = await createCdpSession(400, 840);
    const dclSamples = [];
    for (let i = 0; i < 3; i++) {
      await cdp.send('Page.navigate', { url: 'about:blank' });
      await sleep(80);
      await cdp.navigateAndWait(URL);
      const perf = await cdp.evalVal(`(function(){
        var n = performance.getEntriesByType('navigation')[0];
        return n ? {
          dcl: Math.round(n.domContentLoadedEventEnd),
          load: Math.round(n.loadEventEnd)
        } : null;
      })()`);
      if (perf && perf.dcl >= 0) dclSamples.push(perf.dcl);
    }
    const avgDcl = dclSamples.length ? Math.round(dclSamples.reduce((a, b) => a + b, 0) / dclSamples.length) : -1;
    metrics.coldDclSamples = dclSamples;
    metrics.coldDclAvgMs = avgDcl;
    record('冷启动性能', '冷启动 DOMContentLoaded 耗时记录与阈值 (<1500ms)', avgDcl >= 0 && avgDcl < 1500,
      `avg=${avgDcl}ms, samples=[${dclSamples.join(', ')}]ms`);

    const initCheck = await cdp.evalVal(`(function(){
      return {
        wordsLen: typeof words !== 'undefined' ? words.length : 0,
        synLoadedAtStart: typeof WN_SYN !== 'undefined',
        egLoadedAtStart: typeof WN_EG !== 'undefined',
        hasSplashCompat: typeof window.__wnSplashDone === 'function',
        hasOnAndroidBack: typeof window.__onAndroidBack === 'function',
        hasOnSystemThemeChanged: typeof window.__onSystemThemeChanged === 'function',
        reminderDefaultOff: !(settings && settings.remindOn)
      };
    })()`);
    metrics.wordsLen = initCheck.wordsLen;
    record('冷启动性能', '常驻词库完整加载 (19,581 词)', initCheck.wordsLen >= 19000, `words.length=${initCheck.wordsLen}`);
    record('冷启动性能', '首屏不加载 wordnote_syn.js / wordnote_eg.js',
      !initCheck.synLoadedAtStart && !initCheck.egLoadedAtStart,
      `WN_SYN=${initCheck.synLoadedAtStart}, WN_EG=${initCheck.egLoadedAtStart}`);
    record('冷启动性能', '原生桥钩子就绪 (__onAndroidBack / __onSystemThemeChanged / __wnSplashDone)',
      initCheck.hasOnAndroidBack && initCheck.hasOnSystemThemeChanged && initCheck.hasSplashCompat,
      JSON.stringify(initCheck));

    /* ========== 3. 首次引导流程（测试跳过 + 测试走完 3 步） ========== */
    // 3a: 清空 localStorage 重载，验证首次引导弹出并可一键跳过
    await cdp.evalVal('localStorage.clear();');
    await cdp.reloadAndWait();
    await sleep(300);

    const obDetect1 = await cdp.evalVal(`(function(){
      function isVisBox(el){
        if(!el) return false;
        const cs = getComputedStyle(el);
        if(cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
        const r = el.getBoundingClientRect();
        return r.width > 100 && r.height > 100;
      }
      function isVisBtn(el){
        if(!el) return false;
        const cs = getComputedStyle(el);
        if(cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
      }
      const candidates = [...document.querySelectorAll('#wnOnboardMask, [id*="onboard" i], [class*="onboard" i], [role="dialog"]')]
        .filter(isVisBox);
      const box = candidates[0] || null;
      const btns = box ? [...box.querySelectorAll('button, [role="button"], a')].filter(isVisBtn).map(b => b.textContent.trim()) : [];
      const skipBtn = box ? (box.querySelector('#obSkipBtn') || [...box.querySelectorAll('button, [role="button"], a, span')].find(b => isVisBtn(b) && /跳过/.test(b.textContent))) : null;
      if (skipBtn) skipBtn.click();
      return {
        found: !!box,
        boxId: box ? (box.id || box.className) : '',
        btns,
        clickedSkip: !!skipBtn
      };
    })()`);
    await sleep(300);
    const obAfterSkip = await cdp.evalVal(`(function(){
      const vis = [...document.querySelectorAll('[id*="onboard" i], [class*="onboard" i], [id*="guide" i], [class*="guide" i]')]
        .some(el => {
          const cs = getComputedStyle(el);
          const r = el.getBoundingClientRect();
          return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 40 && r.height > 40;
        });
      return { stillVisible: vis, onboarded: !!(settings && settings.onboarded) };
    })()`);
    record('首次引导', '全新冷启自动弹出引导并可一键跳过',
      obDetect1.found && obDetect1.clickedSkip && !obAfterSkip.stillVisible && obAfterSkip.onboarded,
      `box=${obDetect1.boxId}, btns=${JSON.stringify(obDetect1.btns)}, after=${JSON.stringify(obAfterSkip)}`);

    // 3b: 再次清空重载，测试走完 3 步流程
    await cdp.evalVal('localStorage.clear();');
    await cdp.reloadAndWait();
    await sleep(300);

    const obWalk = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      function isVis(el){
        if(!el) return false;
        const cs = getComputedStyle(el);
        if(cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
        const r = el.getBoundingClientRect();
        return r.width > 10 && r.height > 10;
      }
      function getBox(){
        return [...document.querySelectorAll('[id*="onboard" i], [class*="onboard" i], [id*="guide" i], [class*="guide" i], [role="dialog"]')]
          .find(el => {
            const r = el.getBoundingClientRect();
            return isVis(el) && r.width > 120 && r.height > 120;
          }) || null;
      }
      const stepsLog = [];
      for (let step = 0; step < 5; step++) {
        const box = getBox();
        if (!box) break;
        const text = box.textContent.replace(/\\s+/g, ' ').trim().slice(0, 80);
        // 找到下一步 / 开始 / 完成类主按钮（排除“跳过”和“上一步”）
        const btns = [...box.querySelectorAll('button, [role="button"]')].filter(isVis);
        const primary = btns.find(b => /下一步|继续|开始|完成|进入/.test(b.textContent) && !/跳过|上一/.test(b.textContent));
        stepsLog.push({ step: step + 1, text, clicked: primary ? primary.textContent.trim() : null });
        if (!primary) break;
        primary.click();
        await wait(250);
      }
      const boxAfter = getBox();
      return {
        stepsCount: stepsLog.length,
        stepsLog,
        closed: !boxAfter,
        onboarded: !!(settings && settings.onboarded)
      };
    })()`);
    record('首次引导', '3 步轻引导可完整走完并标记 onboarded',
      obWalk.stepsCount >= 3 && obWalk.closed && obWalk.onboarded,
      `steps=${obWalk.stepsCount}, closed=${obWalk.closed}, onboarded=${obWalk.onboarded}`);

    // 确保保存后刷新不再弹出
    await cdp.evalVal('if(typeof flushSave==="function") flushSave();');
    await cdp.reloadAndWait();
    const obNoRepeat = await cdp.evalVal(`(function(){
      return ![...document.querySelectorAll('[id*="onboard" i], [class*="onboard" i]')]
        .some(el => {
          const cs = getComputedStyle(el);
          const r = el.getBoundingClientRect();
          return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 120 && r.height > 120;
        });
    })()`);
    record('首次引导', '完成引导后刷新页面不再重复弹出', obNoRepeat, `noRepeat=${obNoRepeat}`);

    /* ========== 4. 完整学习链路（首页 → 开始 → 详情懒加载/近义词 → 认识/回炉 → 结算页 → 回首页） ========== */
    // 若测试恰好在凌晨 0~4 点运行，固定逻辑时钟到当天 09:00（遵守规则 2.3：凌晨 0~4 点不发新词）
    // 使用 addScriptToEvaluateOnNewDocument 让 reload 后时钟也保持一致
    const fixedNowMs = (() => {
      const d = new Date();
      d.setHours(9, 0, 0, 0);
      return d.getTime();
    })();
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', {
      source: `(function(){
        const _base = ${fixedNowMs};
        const _start = performance.now();
        const _OrigDate = Date;
        Date.now = function(){ return _base + Math.floor(performance.now() - _start); };
      })();`
    });
    await cdp.evalVal(`(function(){
      const _base = ${fixedNowMs};
      const _start = performance.now();
      Date.now = function(){ return _base + Math.floor(performance.now() - _start); };
    })()`);

    // 把每日新词设为 6 以完整走通整场节奏（且仍使用真实调度逻辑）
    const homeCheck = await cdp.evalVal(`(function(){
      settings.dailyNew = 6;
      words.forEach(w => {
        w.learnedAt = null; w.lastResultAt = null; w.okAt = null;
        w.nextReviewAt = null; w.stage = 0; w.reviewCount = 0;
        w.lapseTotal = 0; w.archived = false; w.markAt = null;
      });
      settings.dailyQuota = { d: '', used: 0 };
      settings.segDenom = {};
      if (typeof ensureDailyNew === 'function') ensureDailyNew();
      if (typeof renderStartPanel === 'function') renderStartPanel();
      const t0 = todayStart();
      const nums = homeNumbers(sessionGroups(Date.now(), t0).g, t0);
      const heroNum = parseInt((document.querySelector('.sp2-num') || {}).textContent || '-1', 10);
      const cellItems = [...document.querySelectorAll('.sp2-item[data-tk]')];
      const cellCounts = cellItems.map(it => {
        const is = [...it.querySelectorAll('.sp2-cells i')];
        const visibleW = is.filter(i => i.getBoundingClientRect().width > 0.5).length;
        return { tk: it.dataset.tk, total: is.length, visibleW };
      });
      return { heroNum, expectedTotal: nums.total, fresh: nums.fresh, cellCounts };
    })()`);
    const cellsOk = homeCheck.cellCounts.length > 0 && homeCheck.cellCounts.every(c => c.total === 20 && c.visibleW === 20);
    record('学习链路', '首页待办数字准确且 20 格渲染完整无塌陷',
      homeCheck.heroNum === homeCheck.expectedTotal && homeCheck.heroNum === 6 && cellsOk,
      JSON.stringify(homeCheck));

    // 点击开始按钮进入卡片流
    const startRes = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const btn = document.getElementById('spStart');
      if (!btn) return { ok: false, reason: 'no #spStart' };
      btn.click();
      await wait(300);
      const card = document.querySelector('#deckArea .card');
      return { ok: !!card, queueLen: mQueue.length, firstWord: card ? (card.querySelector('.word')||{}).textContent : '' };
    })()`);
    record('学习链路', '点击开始按钮进入学习卡片流', startRes.ok && startRes.queueLen === 6, JSON.stringify(startRes));

    // 打开卡片详情验证懒加载 wordnote_syn/eg/ph/cf/form 与近义词渲染
    const detailCheck = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const card = document.querySelector('#deckArea .card');
      if (!card) return { ok: false, reason: 'no card' };
      const detailBtn = card.querySelector('[data-act="detail"]');
      if (!detailBtn) return { ok: false, reason: 'no detail btn' };
      detailBtn.click();
      // 等待翻面与扩展数据懒加载完成
      let loaded = false;
      for (let i = 0; i < 60; i++) {
        if (typeof _extLoaded !== 'undefined' && _extLoaded === 2) { loaded = true; break; }
        await wait(100);
      }
      await wait(450);
      const isDetail = card.classList.contains('is-detail') || location.hash.startsWith('#/detail');
      const extStatus = {
        extLoaded: typeof _extLoaded !== 'undefined' ? _extLoaded : -1,
        syn: typeof WN_SYN !== 'undefined',
        eg: typeof WN_EG !== 'undefined',
        ph: typeof WN_PH !== 'undefined',
        cf: typeof WN_CF !== 'undefined',
        form: typeof WN_FORM !== 'undefined',
        synKeys: typeof WN_SYN !== 'undefined' ? Object.keys(WN_SYN).length : 0
      };
      // 用一个确定含 WN_SYN 的词验证近义词 HTML 正常渲染
      let synRendered = false;
      let sampleWord = '';
      if (typeof WN_SYN !== 'undefined' && typeof dtBodyHtml === 'function') {
        const synWord = words.find(w => WN_SYN[w.word.toLowerCase()] && WN_SYN[w.word.toLowerCase()].length > 0);
        if (synWord) {
          sampleWord = synWord.word;
          const html = dtBodyHtml(synWord);
          synRendered = /近义|同义|syn/i.test(html) || html.includes(String(WN_SYN[synWord.word.toLowerCase()][0].w || WN_SYN[synWord.word.toLowerCase()][0]));
        }
      }
      // 收起详情回卡片正面
      const closeBtn = card.querySelector('[data-act="close"], .dtc-close, button[title*="收起"], button[aria-label*="收起"]')
        || [...card.querySelectorAll('button, [role="button"], .dtc-bar *')].find(el => /收起|返回|关闭/.test(el.textContent));
      if (closeBtn) closeBtn.click();
      else if (typeof closeCardDetail === 'function' && mQueue[0]) closeCardDetail(card, mQueue[0]);
      await wait(450);
      return {
        ok: loaded && isDetail,
        isDetail,
        extStatus,
        synRendered,
        sampleWord,
        closedBack: !card.classList.contains('is-detail')
      };
    })()`);
    record('学习链路', '卡片翻面详情成功触发 5 个扩展包懒加载（含 wordnote_syn.js）',
      detailCheck.ok && detailCheck.extStatus.syn && detailCheck.extStatus.eg && detailCheck.extStatus.ph && detailCheck.extStatus.cf && detailCheck.extStatus.form,
      JSON.stringify(detailCheck.extStatus));
    record('学习链路', '懒加载后近义词正常渲染且可收起返回正面',
      detailCheck.synRendered && detailCheck.closedBack,
      `sampleWord=${detailCheck.sampleWord}, synRendered=${detailCheck.synRendered}, closedBack=${detailCheck.closedBack}`);

    // 真实点击完成整场 6 个词：前 2 个点回炉（用于生词本验收），其余点认识，直到结算页出现
    const sessionRun = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      let clicks = 0, forgets = 0, knows = 0, guard = 0;
      while (guard++ < 40 && !document.getElementById('rswRoot')) {
        const w = mQueue[0];
        if (!w) break;
        const card = [...document.querySelectorAll('#deckArea .card')].find(c => c.dataset.id === String(w.id))
          || document.querySelector('#deckArea .card');
        if (!card) break;
        const act = (clicks < 2) ? 'forget' : 'next';
        const btn = card.querySelector('[data-act="' + act + '"]');
        if (!btn) break;
        btn.click();
        if (act === 'forget') forgets++; else knows++;
        clicks++;
        await wait(300);
      }
      await wait(1400);
      const rsw = document.getElementById('rswRoot');
      const hasRswK = !!(rsw && rsw.classList.contains('rsw-k'));
      const hasStamp = !!(rsw && rsw.classList.contains('is-stamping'));
      // 点击结算页回首页按钮
      let backHome = false;
      if (rsw) {
        const homeBtn = [...rsw.querySelectorAll('button, [role="button"], a')]
          .find(b => /首页|回到今日|返回|完成/.test(b.textContent));
        if (homeBtn) { homeBtn.click(); await wait(300); backHome = !!document.getElementById('spStart'); }
        else { renderStartPanel(); await wait(200); backHome = !!document.getElementById('spStart'); }
      }
      const afterHero = parseInt((document.querySelector('.sp2-num') || {}).textContent || '-1', 10);
      return { clicks, forgets, knows, rswFound: !!rsw, hasRswK, hasStamp, backHome, afterHero };
    })()`);
    record('学习链路', '完成整场认识/回炉 → 统一票根结算页出现 → 回到首页',
      sessionRun.rswFound && sessionRun.hasRswK && sessionRun.backHome && sessionRun.afterHero === 0,
      JSON.stringify(sessionRun));

    /* ========== 5. 刷新页面持久化验证 ========== */
    // 等 900ms 让防抖 saveData 自然落盘
    await sleep(900);
    const snapBeforeReload = await cdp.evalVal(`(function(){
      const learned = words.filter(w => !!w.lastResultAt).map(w => ({
        id: w.id, word: w.word, stage: w.stage, okAt: w.okAt,
        lastResultAt: w.lastResultAt, nextReviewAt: w.nextReviewAt, lapseTotal: w.lapseTotal || 0
      })).sort((a, b) => String(a.id).localeCompare(String(b.id)));
      return {
        learnedCount: learned.length,
        lapsedCount: learned.filter(x => x.lapseTotal > 0).length,
        learned,
        stats: JSON.parse(JSON.stringify(studyStats || {}))
      };
    })()`);

    await cdp.reloadAndWait();

    const snapAfterReload = await cdp.evalVal(`(function(){
      const learned = words.filter(w => !!w.lastResultAt).map(w => ({
        id: w.id, word: w.word, stage: w.stage, okAt: w.okAt,
        lastResultAt: w.lastResultAt, nextReviewAt: w.nextReviewAt, lapseTotal: w.lapseTotal || 0
      })).sort((a, b) => String(a.id).localeCompare(String(b.id)));
      return {
        learnedCount: learned.length,
        lapsedCount: learned.filter(x => x.lapseTotal > 0).length,
        learned,
        stats: JSON.parse(JSON.stringify(studyStats || {}))
      };
    })()`);
    const persistExact = JSON.stringify(snapBeforeReload.learned) === JSON.stringify(snapAfterReload.learned)
      && JSON.stringify(snapBeforeReload.stats) === JSON.stringify(snapAfterReload.stats)
      && snapAfterReload.learnedCount === 6;
    record('持久化', '刷新页面（模拟杀进程重开）学习进度与统计 100% 保留',
      persistExact,
      `before=${snapBeforeReload.learnedCount}词/${snapBeforeReload.lapsedCount}回炉, after=${snapAfterReload.learnedCount}词/${snapAfterReload.lapsedCount}回炉`);

    /* ========== 6. v2 备份导出、恢复与本地快照回滚 ========== */
    const backupTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      // 准备完整测试状态：已有 6 个已学词（含 2 回炉）+ 短语进度 + 手抄词 + 多天统计
      phraseProgress = {
        'look up': { stage: 2, okAt: Date.now() - 3600e3, lastResultAt: Date.now() - 3600e3, nextReviewAt: Date.now() + 86400e3, reviewCount: 2 },
        'give in': { stage: 1, okAt: Date.now() - 1800e3, lastResultAt: Date.now() - 1800e3, nextReviewAt: Date.now() + 3600e3, reviewCount: 1 }
      };
      const yKey = dayKey(Date.now() - 86400e3);
      if (!studyStats.days) studyStats.days = {};
      studyStats.days[yKey] = { ok: 15, ng: 3, nw: 10 };
      const sampleWord = words[0];
      if (!handwrite.some(h => h.word === sampleWord.word)) {
        handwrite.push({ id: sampleWord.id, word: sampleWord.word, phonetic: sampleWord.phonetic || '', meaning: '测试手抄', lines: 3, addedAt: Date.now() });
      }
      if (typeof flushSave === 'function') flushSave();

      // 拦截导出拿到 JSON 原文
      let capturedJson = '';
      const origBridge = window.AndroidBridge;
      window.AndroidBridge = Object.assign({}, origBridge || {}, {
        saveFileAs: (json, fname) => { capturedJson = String(json); },
        saveText: (json, fname) => { capturedJson = String(json); }
      });
      exportData();
      window.AndroidBridge = origBridge;

      let parsed = null;
      try { parsed = JSON.parse(capturedJson); } catch (e) {}

      const fieldsOk = !!(parsed
        && parsed.format === 'wordnote_backup_v2'
        && parsed.version === 2
        && Array.isArray(parsed.books)
        && parsed.settings && typeof parsed.settings === 'object'
        && parsed.stats && typeof parsed.stats === 'object'
        && Array.isArray(parsed.handwrite)
        && Array.isArray(parsed.imported)
        && Array.isArray(parsed.progress)
        && parsed.phraseProgress && typeof parsed.phraseProgress === 'object');

      const byteLen = new Blob([capturedJson]).size;
      const beforeWordCount = words.filter(w => !!w.lastResultAt).length;
      const beforeStatDays = Object.keys(studyStats.days || {}).length;
      const beforePhCount = Object.keys(phraseProgress || {}).length;
      const beforeHwCount = handwrite.length;

      // 模拟清空学习进度与短语进度
      if (typeof resetLearningProgress === 'function') resetLearningProgress();
      handwrite = [];
      if (typeof flushSave === 'function') flushSave();
      await wait(150);

      const clearedState = {
        wordCount: words.filter(w => !!w.lastResultAt).length,
        statDays: Object.keys(studyStats.days || {}).length,
        phCount: Object.keys(phraseProgress || {}).length
      };

      // 通过 #restoreInput 真实触发文件恢复
      const inp = document.getElementById('restoreInput');
      const dt = new DataTransfer();
      dt.items.add(new File([capturedJson], 'v10_backup.json', { type: 'application/json' }));
      inp.files = dt.files;
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      await wait(600);

      const afterRestore = {
        wordCount: words.filter(w => !!w.lastResultAt).length,
        lapsedCount: words.filter(w => (w.lapseTotal || 0) > 0).length,
        statDays: Object.keys(studyStats.days || {}).length,
        hasYesterdayStat: !!(studyStats.days && studyStats.days[yKey] && studyStats.days[yKey].ok === 15),
        phCount: Object.keys(phraseProgress || {}).length,
        hasLookUp: !!(phraseProgress && phraseProgress['look up'] && phraseProgress['look up'].stage === 2),
        hwCount: handwrite.length
      };

      // 检查本地快照存储
      const snapsRaw = localStorage.getItem((typeof LS_STATE !== 'undefined' ? LS_STATE : 'wordnote_state_v1') + '_snaps');
      let snaps = [];
      try { snaps = JSON.parse(snapsRaw || '[]'); } catch (e) {}

      return {
        fieldsOk,
        format: parsed && parsed.format,
        version: parsed && parsed.version,
        byteLen,
        before: { beforeWordCount, beforeStatDays, beforePhCount, beforeHwCount },
        clearedState,
        afterRestore,
        snapsCount: Array.isArray(snaps) ? snaps.length : 0
      };
    })()`);
    metrics.backupV2Bytes = backupTest.byteLen;
    record('备份与快照', 'v2 备份格式完整且体积远小于 1MB',
      backupTest.fieldsOk && backupTest.byteLen > 100 && backupTest.byteLen < 200000,
      `format=${backupTest.format}, bytes=${backupTest.byteLen} (${(backupTest.byteLen / 1024).toFixed(2)} KB)`);
    record('备份与快照', '清空后通过 #restoreInput 完整恢复单词/短语/统计/手抄',
      backupTest.clearedState.wordCount === 0
        && backupTest.afterRestore.wordCount === backupTest.before.beforeWordCount
        && backupTest.afterRestore.hasYesterdayStat
        && backupTest.afterRestore.hasLookUp
        && backupTest.afterRestore.hwCount === backupTest.before.beforeHwCount,
      JSON.stringify({ cleared: backupTest.clearedState, after: backupTest.afterRestore }));

    // 测试本地快照 UI 入口与回滚功能
    const snapRollbackTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const snapKey = (typeof LS_STATE !== 'undefined' ? LS_STATE : 'wordnote_state_v1') + '_snaps';
      const snapsBefore = JSON.parse(localStorage.getItem(snapKey) || '[]');
      // 切到设置页寻找本地快照恢复入口（展开折叠项后真实点击 #openSnapsBtn）
      location.hash = '#/settings';
      await wait(350);
      const settingsView = document.getElementById('view-settings');
      if (settingsView) {
        settingsView.querySelectorAll('details').forEach(d => { d.open = true; });
      }
      await wait(100);
      const snapBtn = document.getElementById('openSnapsBtn')
        || (settingsView ? [...settingsView.querySelectorAll('button, [role="button"]')].find(el => /快照/.test(el.textContent)) : null);
      const diagEntry = settingsView ? [...settingsView.querySelectorAll('button, [role="button"], .row, .set-row, h3, h4, div')]
        .find(el => /本地诊断|诊断日志/.test(el.textContent)) : null;

      // 故意篡改内存进度，验证通过快照弹窗真实恢复到有效进度
      let rollbackOk = false;
      let rollbackDetail = '';
      if (snapBtn) {
        const realConfirm = window.confirm;
        window.confirm = () => true;
        try {
          snapBtn.click();
          await wait(350);
          const modal = document.getElementById('wnModal');
          const modalVis = modal && getComputedStyle(modal).display !== 'none';
          if (modalVis && /快照/.test(modal.textContent)) {
            const restoreBtns = [...modal.querySelectorAll('button[data-snap-idx], button')].filter(b => /恢复/.test(b.textContent) && b.id !== 'wnModalClose');
            // 挑选一份带有真实已答进度(lastResultAt)的快照来恢复（跳过重置后仅含未答新词的“恢复备份前”快照）
            const snapWithData = snapsBefore.findIndex(s => s && s.data && Array.isArray(s.data.progress) && s.data.progress.some(p => !!p.lastResultAt));
            const targetBtn = (snapWithData >= 0 && modal.querySelector('button[data-snap-idx="' + snapWithData + '"]')) || restoreBtns[0];
            rollbackDetail = 'modal opened, restoreBtns=' + restoreBtns.length + ', pickIdx=' + snapWithData + ', reasons=' + JSON.stringify(snapsBefore.map(s => s.reason));
            if (targetBtn) {
              // 先清空当前内存中的所有答题记录，证明快照回滚确实把数据真实还原回来
              words.forEach(w => { w.lastResultAt = null; w.okAt = null; w.lapseTotal = 0; });
              targetBtn.click();
              await wait(450);
              const restoredN = words.filter(w => !!w.lastResultAt).length;
              rollbackDetail += ', restoredWords=' + restoredN;
              rollbackOk = snapWithData >= 0 ? (restoredN === 6) : false;
            }
          } else {
            rollbackDetail = 'no #wnModal visible after click';
          }
        } finally {
          window.confirm = realConfirm;
        }
      }
      // 为了后续生词本/统计页验收，重新恢复一次刚才完整的 6 词状态（或检查快照是否还原了重置前状态）
      const learnedNow = words.filter(w => !!w.lastResultAt).length;
      const lapsedNow = words.filter(w => (w.lapseTotal || 0) > 0).length;
      return {
        snapsCount: snapsBefore.length,
        hasSnapUi: !!snapBtn,
        hasDiagUi: !!diagEntry,
        rollbackOk,
        rollbackDetail,
        learnedNow,
        lapsedNow
      };
    })()`);
    record('备份与快照', '自动写入本地滚动快照且设置页提供快照恢复与本地诊断入口',
      snapRollbackTest.snapsCount >= 1 && snapRollbackTest.snapsCount <= 3 && snapRollbackTest.hasSnapUi && snapRollbackTest.rollbackOk,
      JSON.stringify(snapRollbackTest));
    record('诊断与隐私', '设置页存在「关于与本地诊断」入口且默认关闭提醒',
      snapRollbackTest.hasDiagUi && initCheck.reminderDefaultOff,
      `hasDiagUi=${snapRollbackTest.hasDiagUi}, reminderDefaultOff=${initCheck.reminderDefaultOff}`);

    // 若快照回滚到重置时的空状态，补确保当前有 6 词进度和 3 个回炉词用于生词本与统计页测试
    await cdp.evalVal(`(function(){
      const lapsed = words.filter(w => !w.archived && (w.lapseTotal || 0) > 0);
      if (lapsed.length < 3) {
        const now = Date.now();
        for (let i = 0; i < 6; i++) {
          const w = words[i];
          w.archived = false;
          w.learnedAt = now - 3600e3;
          w.lastResultAt = now - 1800e3;
          w.reviewCount = Math.max(1, w.reviewCount || 0);
          if (i < 3) {
            w.lapseTotal = Math.max(1, (w.lapseTotal || 0) + 1);
            w.markAt = now - i * 1000;
            w.stage = 0;
          } else {
            w.stage = (i % 5) + 1;
            w.okAt = now - 1800e3;
            w.nextReviewAt = now + 86400e3;
          }
        }
        const k = dayKey(now);
        if (!studyStats.days) studyStats.days = {};
        studyStats.days[k] = { ok: 12, ng: 3, nw: 6 };
        if (typeof flushSave === 'function') flushSave();
      }
    })()`);

    /* ========== 7. 全部单词页虚拟滚动、搜索与 A-Z 快跳 ========== */
    const allWordsTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const t0 = performance.now();
      const tab = document.querySelector('#tabbar .tab2[data-v="all"]');
      if (tab) tab.click(); else location.hash = '#/all';
      await wait(400);
      const renderMs = Math.round(performance.now() - t0);

      const listEl = document.getElementById('allList');
      const rowsInit = listEl ? listEl.querySelectorAll('.word-row, .wrow, [data-wid], [data-id]').length : 0;
      const firstWordBefore = listEl ? ((listEl.querySelector('.word-cell, .w-word, .word') || {}).textContent || '').trim() : '';

      // 寻找真实滚动容器（window / #view-all / #allList 或其父级）
      function findScrollContainer(){
        const cands = [listEl, listEl && listEl.parentElement, document.getElementById('view-all'), document.scrollingElement];
        for (const el of cands) {
          if (el && el.scrollHeight > el.clientHeight + 200) return el;
        }
        return document.scrollingElement;
      }
      const sc = findScrollContainer();
      const scrollHeight = sc ? sc.scrollHeight : 0;
      if (sc && scrollHeight > 2000) {
        sc.scrollTop = Math.min(Math.floor(scrollHeight * 0.35), 40000);
        sc.dispatchEvent(new Event('scroll', { bubbles: true }));
        window.dispatchEvent(new Event('scroll'));
        await wait(350);
      }
      const rowsAfterScroll = listEl ? listEl.querySelectorAll('.word-row, .wrow, [data-wid], [data-id]').length : 0;
      const firstWordAfterScroll = listEl ? ((listEl.querySelector('.word-cell, .w-word, .word') || {}).textContent || '').trim() : '';

      // 滚回顶部并测试搜索
      if (sc) { sc.scrollTop = 0; sc.dispatchEvent(new Event('scroll', { bubbles: true })); }
      await wait(200);
      const inp = document.getElementById('allSearchInput');
      let searchEnOk = false, searchZhOk = false;
      if (inp) {
        inp.value = 'abandon';
        inp.dispatchEvent(new Event('input', { bubbles: true }));
        await wait(300);
        searchEnOk = /abandon/i.test(listEl.textContent);

        inp.value = '放弃';
        inp.dispatchEvent(new Event('input', { bubbles: true }));
        await wait(300);
        searchZhOk = listEl.querySelectorAll('.word-row, .wrow, [data-wid], [data-id]').length > 0;

        inp.value = '';
        inp.dispatchEvent(new Event('input', { bubbles: true }));
        await wait(300);
      }

      // 切字母排序并测试 A-Z 快跳
      const abcChip = document.querySelector('#view-all [data-s="abc"]');
      if (abcChip) { abcChip.click(); await wait(300); }
      const azBtns = [...document.querySelectorAll('#view-all button, #view-all span, #view-all div, #view-all a')]
        .filter(el => el.children.length === 0 && /^[A-Z]$/.test(el.textContent.trim()) && el.getBoundingClientRect().width > 0);
      let azJumpOk = false;
      let azAfterWord = '';
      const mBtn = azBtns.find(el => el.textContent.trim() === 'M');
      if (mBtn) {
        mBtn.click();
        await wait(350);
        // 取视口内可见的第一个词条
        const visRow = [...listEl.querySelectorAll('.word-row, .wrow, [data-wid], [data-id]')].find(el => {
          const r = el.getBoundingClientRect();
          return r.bottom > 80 && r.top < window.innerHeight;
        });
        azAfterWord = visRow ? ((visRow.querySelector('.word-cell, .w-word, .word') || visRow).textContent || '').trim() : '';
        azJumpOk = /^m/i.test(azAfterWord);
      }

      return {
        renderMs,
        totalWords: words.length,
        rowsInit,
        rowsAfterScroll,
        scrollHeight,
        firstWordBefore,
        firstWordAfterScroll,
        scrolledChanged: firstWordBefore !== firstWordAfterScroll && firstWordAfterScroll.length > 0,
        searchEnOk,
        searchZhOk,
        azCount: azBtns.length,
        azJumpOk,
        azAfterWord
      };
    })()`);
    metrics.allWordsRenderMs = allWordsTest.renderMs;
    record('全部单词虚拟滚动', '19,581 词快速加载且 DOM 节点数受控 (<300)',
      allWordsTest.totalWords >= 19000 && allWordsTest.rowsInit > 0 && allWordsTest.rowsInit < 300 && allWordsTest.rowsAfterScroll > 0 && allWordsTest.rowsAfterScroll < 300,
      `renderMs=${allWordsTest.renderMs}ms, rowsInit=${allWordsTest.rowsInit}, rowsAfterScroll=${allWordsTest.rowsAfterScroll}, scrollHeight=${allWordsTest.scrollHeight}`);
    record('全部单词虚拟滚动', '滚动后窗口动态切换渲染内容',
      allWordsTest.scrolledChanged,
      `before="${allWordsTest.firstWordBefore}" -> after="${allWordsTest.firstWordAfterScroll}"`);
    record('全部单词虚拟滚动', '中英文全库搜索正常',
      allWordsTest.searchEnOk && allWordsTest.searchZhOk,
      `en=${allWordsTest.searchEnOk}, zh=${allWordsTest.searchZhOk}`);
    record('全部单词虚拟滚动', 'A-Z 快跳条存在且点击 M 跳转准确',
      allWordsTest.azCount >= 20 && allWordsTest.azJumpOk,
      `azBtns=${allWordsTest.azCount}, landed="${allWordsTest.azAfterWord}"`);

    /* ========== 8. 生词本批量管理（批量标熟 / 批量移出） ========== */
    const wrongBatchTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const tab = document.querySelector('#tabbar .tab2[data-v="wrong"]');
      if (tab) tab.click(); else location.hash = '#/wrong';
      await wait(350);

      const view = document.getElementById('view-wrong');
      const initIds = words.filter(w => !w.archived && (w.lapseTotal || 0) > 0).map(w => w.id);
      const batchBtn = view ? [...view.querySelectorAll('button, [role="button"]')]
        .find(b => /批量|管理|多选/.test(b.textContent) && b.getBoundingClientRect().width > 0) : null;
      if (!batchBtn) return { ok: false, reason: 'no batch manage btn', initCount: initIds.length };

      batchBtn.click();
      await wait(300);

      const realConfirm = window.confirm;
      window.confirm = () => true;
      let archiveOk = false, removeOk = false;
      let archTargetId = '', remTargetId = '';
      try {
        // 选中第 1 个生词（点击 .wb-chk）并点「批量标熟」#wbMaster
        const firstChk = document.querySelector('#wrongList .wb-chk[data-act="batch-toggle"], #wrongList input[type="checkbox"]');
        if (firstChk) {
          archTargetId = String(firstChk.dataset.id || (firstChk.closest('.word-row') || {}).dataset.id || '');
          firstChk.click();
          await wait(200);
        }
        const archBtn = document.getElementById('wbMaster')
          || [...view.querySelectorAll('button, [role="button"]')].find(b => /标熟|归档|已熟/.test(b.textContent) && b.getBoundingClientRect().width > 0);
        if (archBtn && !archBtn.disabled) {
          archBtn.click();
          await wait(350);
          const wObj = words.find(w => String(w.id) === archTargetId);
          archiveOk = !!(wObj && wObj.archived === true);
        }

        // 批量操作后自动退出了批量模式，重新点击 #wrongBatchBtn 进入批量管理
        const b2 = document.getElementById('wrongBatchBtn')
          || [...view.querySelectorAll('button, [role="button"]')].find(b => /批量管理/.test(b.textContent) && b.getBoundingClientRect().width > 0);
        if (b2 && /批量管理/.test(b2.textContent)) { b2.click(); await wait(250); }

        // 选中当前第 1 个生词并点「批量移出」#wbRemove
        const secondChk = document.querySelector('#wrongList .wb-chk[data-act="batch-toggle"], #wrongList input[type="checkbox"]');
        if (secondChk) {
          remTargetId = String(secondChk.dataset.id || (secondChk.closest('.word-row') || {}).dataset.id || '');
          secondChk.click();
          await wait(200);
        }
        const remBtn = document.getElementById('wbRemove')
          || [...view.querySelectorAll('button, [role="button"]')].find(b => /移出/.test(b.textContent) && b.getBoundingClientRect().width > 0);
        if (remBtn && !remBtn.disabled) {
          remBtn.click();
          await wait(350);
          const wObj2 = words.find(w => String(w.id) === remTargetId);
          removeOk = !!(wObj2 && (wObj2.lapseTotal || 0) === 0);
        }
      } finally {
        window.confirm = realConfirm;
      }

      const endCount = words.filter(w => !w.archived && (w.lapseTotal || 0) > 0).length;
      return {
        ok: archiveOk && removeOk,
        initCount: initIds.length,
        endCount,
        archTargetId,
        archiveOk,
        remTargetId,
        removeOk
      };
    })()`);
    record('生词本批量管理', '进入批量管理并成功执行批量标熟与批量移出',
      wrongBatchTest.ok && wrongBatchTest.endCount <= wrongBatchTest.initCount - 2,
      JSON.stringify(wrongBatchTest));

    /* ========== 9. 统计页新指标与逻辑日修复校验 ========== */
    const statsTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const tab = document.querySelector('#tabbar .tab2[data-v="stats"]');
      if (tab) tab.click(); else location.hash = '#/stats';
      await wait(350);
      const wrap = document.getElementById('statsWrap');
      const txt = wrap ? wrap.textContent : '';
      const hasAccRate = /认识率|正确率/.test(txt) && /%/.test(txt);
      const hasBookProg = /词书|词库|掌握进度|当前/.test(txt) && (/%/.test(txt) || /\\/\\s*\\d/.test(txt));
      const hasL1ToL8 = ['L1','L2','L3','L4','L5','L6','L7','L8'].every(l => txt.includes(l));
      // 检查 weekStat 源码是否使用 todayStart/逻辑日（而非凌晨0点直接 new Date().setHours(0,0,0,0)）
      const weekFnStr = typeof weekStat === 'function' ? weekStat.toString() : '';
      const usesLogicDay = /todayStart|dayStartOf|LOGIC|4\\s*\\*/i.test(weekFnStr);
      return {
        hasAccRate,
        hasBookProg,
        hasL1ToL8,
        usesLogicDay,
        textPreview: txt.replace(/\\s+/g, ' ').slice(0, 200)
      };
    })()`);
    record('统计页新指标', '展示累计认识率、词书掌握进度与 L1~L8 档位分布',
      statsTest.hasAccRate && statsTest.hasBookProg && statsTest.hasL1ToL8,
      `acc=${statsTest.hasAccRate}, book=${statsTest.hasBookProg}, L1-L8=${statsTest.hasL1ToL8}`);
    record('统计页新指标', 'weekStat() 使用 04:00 逻辑日防凌晨断签',
      statsTest.usesLogicDay,
      `usesLogicDay=${statsTest.usesLogicDay}`);

    /* ========== 10. 4 套主题切换 + 系统主题跟随 + 返回键拦截 ========== */
    const themeAndBackTest = await cdp.evalVal(`(async function(){
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const modes = ['auto', 'dark', 'light', 'paper'];
      const themeSnapshots = {};
      for (const m of modes) {
        settings.theme = m;
        applyTheme();
        await wait(80);
        themeSnapshots[m] = {
          setting: settings.theme,
          bodyClass: document.body.className,
          dataTheme: document.body.dataset.theme || document.documentElement.dataset.theme || '',
          bg: getComputedStyle(document.body).backgroundColor
        };
      }
      // 测试 auto 模式下响应 __onSystemThemeChanged(true/false)
      settings.theme = 'auto';
      applyTheme();
      window.__onSystemThemeChanged(true);
      await wait(60);
      const autoDark = document.body.classList.contains('theme-dark');
      window.__onSystemThemeChanged(false);
      await wait(60);
      const autoLight = document.body.classList.contains('theme-light') || !document.body.classList.contains('theme-dark');

      // 测试老存档 ice / navy 兼容映射
      settings.theme = 'ice'; applyTheme();
      const iceMapped = !document.body.classList.contains('theme-dark');
      settings.theme = 'navy'; applyTheme();
      const navyMapped = document.body.classList.contains('theme-dark');

      // 测顶栏 #mhTheme 点击循环
      settings.theme = 'dark'; applyTheme();
      const mhBtn = document.getElementById('mhTheme');
      const beforeClick = settings.theme;
      if (mhBtn) mhBtn.click();
      await wait(80);
      const afterClick = settings.theme;

      // 测 __onAndroidBack()
      // 1) 非首页（设置页）调用返回 -> handled 且回到首页
      location.hash = '#/settings';
      await wait(250);
      const backFromSettings = window.__onAndroidBack();
      await wait(250);
      const atHomeAfterSettings = location.hash === '#/home' || location.hash === '';

      // 2) 学习卡片中调用返回 -> handled 且安全退回首页
      settings.dailyNew = 5;
      words.forEach(w => { w.learnedAt = null; w.lastResultAt = null; w.okAt = null; w.nextReviewAt = null; w.stage = 0; w.archived = false; });
      settings.dailyQuota = { d: '', used: 0 };
      ensureDailyNew();
      renderStartPanel();
      startSession();
      await wait(250);
      const inSessionBefore = !!mSessionActive;
      const backFromCard = window.__onAndroidBack();
      await wait(250);
      const inSessionAfter = !!mSessionActive;

      // 3) 首页无弹层时调用返回 -> exit
      const backFromHome = window.__onAndroidBack();

      return {
        themeSnapshots,
        distinctThemes: themeSnapshots.dark.bodyClass !== themeSnapshots.light.bodyClass
          && (themeSnapshots.paper.bodyClass !== themeSnapshots.dark.bodyClass || themeSnapshots.paper.dataTheme === 'paper' || themeSnapshots.paper.bg !== themeSnapshots.dark.bg),
        autoFollowOk: autoDark && autoLight,
        legacyMapOk: iceMapped && navyMapped,
        mhThemeClicked: beforeClick !== afterClick,
        backFromSettings,
        atHomeAfterSettings,
        inSessionBefore,
        backFromCard,
        inSessionAfter,
        backFromHome
      };
    })()`);
    record('主题与返回键', '4 套主题（auto/dark/light/paper）切换、系统跟随与旧档兼容',
      themeAndBackTest.distinctThemes && themeAndBackTest.autoFollowOk && themeAndBackTest.legacyMapOk && themeAndBackTest.mhThemeClicked,
      JSON.stringify({
        distinct: themeAndBackTest.distinctThemes,
        autoFollow: themeAndBackTest.autoFollowOk,
        legacyMap: themeAndBackTest.legacyMapOk,
        mhClick: themeAndBackTest.mhThemeClicked,
        paper: themeAndBackTest.themeSnapshots.paper
      }));
    record('主题与返回键', '__onAndroidBack() 完整拦截二级页 / 学习中卡片 / 首页 exit',
      themeAndBackTest.backFromSettings === 'handled'
        && themeAndBackTest.atHomeAfterSettings
        && themeAndBackTest.inSessionBefore
        && themeAndBackTest.backFromCard === 'handled'
        && !themeAndBackTest.inSessionAfter
        && themeAndBackTest.backFromHome === 'exit',
      JSON.stringify({
        fromSettings: themeAndBackTest.backFromSettings,
        atHome: themeAndBackTest.atHomeAfterSettings,
        fromCard: themeAndBackTest.backFromCard,
        inSessionAfter: themeAndBackTest.inSessionAfter,
        fromHome: themeAndBackTest.backFromHome
      }));

    /* ========== 11. 全程零错误核验 ========== */
    metrics.consoleErrorCount = cdp.consoleErrors.length;
    metrics.pageErrorCount = cdp.pageErrors.length;
    record('稳定性', '全程 console.error === 0 且 pageerror === 0',
      cdp.consoleErrors.length === 0 && cdp.pageErrors.length === 0,
      cdp.consoleErrors.length || cdp.pageErrors.length
        ? `consoleErrors=${JSON.stringify(cdp.consoleErrors.slice(0, 5))}, pageErrors=${JSON.stringify(cdp.pageErrors.slice(0, 5))}`
        : '0 errors');

  } catch (err) {
    record('运行异常', 'E2E 脚本执行出现未捕获异常', false, String(err && err.stack || err));
  } finally {
    if (cdp) cdp.close();
  }

  const passed = results.filter(r => r.pass).length;
  const failed = results.length - passed;
  console.log('\n=== V10 E2E METRICS ===');
  console.log(JSON.stringify(metrics, null, 2));
  console.log(`\n=== V10 E2E SUMMARY: ${passed}/${results.length} passed, ${failed} failed ===`);
  process.exit(failed > 0 ? 1 : 0);
})();
