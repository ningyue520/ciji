/* 词记 v10.0 · 规则 v2.0 定稿与速记模式（第 8 章 + T10）全自动端到端专项探针
   用法：node 改进/_probe_quicknote.js [htmlPath] */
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
const SHOT_DIR = process.env.WN_SHOT_DIR || path.join(
  'C:/Users/momo/.gemini/antigravity/brain/ca0c3830-4032-4868-bfc2-417d8cad452c/scratch'
);
fs.mkdirSync(SHOT_DIR, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const results = [];
function record(group, name, pass, detail = '') {
  results.push({ group, name, pass: !!pass, detail: String(detail || '') });
  console.log(`[${pass ? 'PASS' : 'FAIL'}] [${group}] ${name}${detail ? ' -> ' + detail : ''}`);
}

async function createSession(width = 400, height = 840) {
  const port = 9800 + Math.floor(Math.random() * 120);
  const udd = path.join(os.tmpdir(), 'wn_qn_probe_' + Date.now() + '_' + Math.floor(Math.random() * 1000));
  const proc = spawn(BROWSER, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + port,
    `--window-size=${width},${height}`, 'about:blank'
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
  if (!list) { proc.kill(); throw new Error('无法连接 CDP'); }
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
      pageErrors.push((ed.exception && ed.exception.description) || ed.text || 'unknown');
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
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 2, mobile: true });

  async function evalVal(expr) {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) {
      const msg = (r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text;
      throw new Error('Eval Exception: ' + msg);
    }
    return r.result ? r.result.value : undefined;
  }
  async function navigate(url = URL) {
    await send('Page.navigate', { url });
    for (let i = 0; i < 80; i++) {
      try {
        if (await evalVal('document.readyState==="complete" && typeof words!=="undefined" && typeof renderStartPanel==="function"') === true) break;
      } catch (e) {}
      await sleep(100);
    }
    await sleep(300);
  }
  async function shot(name) {
    const res = await send('Page.captureScreenshot', { format: 'png' });
    const out = path.join(SHOT_DIR, name);
    fs.writeFileSync(out, Buffer.from(res.data, 'base64'));
    return out;
  }
  async function longPress(selector, holdMs = 660) {
    const box = await evalVal(`(()=>{
      const el = document.querySelector(${JSON.stringify(selector)});
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.left + r.width/2, y: r.top + r.height/2, w: r.width, h: r.height };
    })()`);
    if (!box || box.w <= 0) throw new Error('longPress target missing: ' + selector);
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: box.x, y: box.y, button: 'left', clickCount: 1 });
    await sleep(holdMs);
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: box.x, y: box.y, button: 'left', clickCount: 1 });
    await sleep(180);
  }
  async function close() {
    try { ws.close(); } catch (e) {}
    try { proc.kill(); } catch (e) {}
    try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  }
  return { send, evalVal, navigate, shot, longPress, close, consoleErrors, pageErrors };
}

(async () => {
  const s = await createSession(400, 840);
  try {
    await s.navigate();
    await s.evalVal(`(() => {
      localStorage.clear();
      seedData();
      settings.onboarded = true;
      settings.theme = "light";
      saveData(); flushSave();
      applyTheme(); renderAllViews();
    })()`);
    await sleep(200);

    // 建立正式学习基准样本，用来验证速记全程零污染
    const formalSnap0 = await s.evalVal(`(() => {
      ensureDailyNew();
      const t0 = todayStart();
      const first2 = words.filter(w => w.learnedAt && w.learnedAt >= t0).slice(0, 2);
      knowWord(first2[0].id);
      forgetWord(first2[1].id);
      flushSave();
      const g = sessionGroups(Date.now(), t0);
      const hn = homeNumbers(g.g, t0);
      return JSON.stringify({
        home: hn,
        stats: studyStats,
        dailyQuota: settings.dailyQuota,
        progress: collectProgressAndImported().progress
      });
    })()`);

    // 1. 入口可见性（单词显示，短语隐藏）
    await s.evalVal(`location.hash="#/all";`);
    await sleep(250);
    const entryVis = await s.evalVal(`(() => {
      const btn = document.getElementById("qnEntryBtn");
      const r1 = btn ? btn.getBoundingClientRect() : {width:0,height:0};
      const wVis = !!btn && getComputedStyle(btn).display !== "none" && r1.width > 20;
      settings.studyMode = "phrase";
      renderAllWords();
      const pHid = getComputedStyle(btn).display === "none";
      settings.studyMode = "word";
      renderAllWords();
      const overflowX = document.documentElement.scrollWidth - window.innerWidth;
      return { wVis, pHid, overflowX };
    })()`);
    record('1.入口', '单词页显示/短语页隐藏且无横向溢出', entryVis.wVis && entryVis.pHid && entryVis.overflowX <= 0, JSON.stringify(entryVis));
    await s.shot('qn_mobile_all.png');

    // 2. 配置半屏弹层默认值 + 无滑块
    await s.evalVal(`document.getElementById("qnEntryBtn").click();`);
    await sleep(260);
    const cfgDefault = await s.evalVal(`(() => {
      const mask = document.getElementById("qnMask");
      const chips = Array.from(document.querySelectorAll('#qnBookChips [data-qnb]'));
      const activeCnt = chips.filter(c => c.classList.contains('active') && !c.classList.contains('ex')).length;
      const qfOn = document.getElementById("qnQfRow").classList.contains("on");
      const countVal = document.getElementById("qnCountInput").value;
      const hasRange = mask.querySelectorAll('input[type="range"]').length;
      const order = (mask.querySelector('#qnOrderChips .chip.active')||{}).dataset?.qno;
      const info = qnBuildCandidatePool();
      return { on: mask.classList.contains("on"), totalChips: chips.length, activeCnt, qfOn, countVal, hasRange, order, poolLen: info.pool.length, wordsLen: words.length };
    })()`);
    record('2.配置默认态', '默认全选19,581词/遗忘默认不勾/纯手动输入/随机排序',
      cfgDefault.on && cfgDefault.totalChips === cfgDefault.activeCnt && cfgDefault.activeCnt === 5 && !cfgDefault.qfOn && cfgDefault.countVal === '' && cfgDefault.hasRange === 0 && cfgDefault.order === 'random' && cfgDefault.poolLen === cfgDefault.wordsLen,
      JSON.stringify(cfgDefault));
    await s.shot('qn_mobile_cfg.png');

    // 3. 长按剔除某本词书与再长按恢复 + 全剔除置灰
    await s.longPress('#qnBookChips [data-qnb="cet4"]', 660);
    const afterExCet4 = await s.evalVal(`(() => {
      const ch = document.querySelector('#qnBookChips [data-qnb="cet4"]');
      return { ex: ch.classList.contains('ex'), txt: ch.textContent, pool: qnBuildCandidatePool().pool.length, wordsLen: words.length };
    })()`);
    await s.longPress('#qnBookChips [data-qnb="cet4"]', 660);
    const afterReCet4 = await s.evalVal(`(() => {
      const ch = document.querySelector('#qnBookChips [data-qnb="cet4"]');
      return { ex: ch.classList.contains('ex'), pool: qnBuildCandidatePool().pool.length, wordsLen: words.length };
    })()`);
    const allExState = await s.evalVal(`(() => {
      qnSelectableBooks().forEach(b => qnCfg.excludedBooks.add(b.id));
      qnCfg.includeQf = false;
      renderQnConfig();
      const btn = document.getElementById("qnStartBtn");
      const disabled = !!btn.disabled;
      const label = btn.textContent;
      qnCfg.excludedBooks.clear();
      renderQnConfig();
      return { disabled, label, restoredPool: qnBuildCandidatePool().pool.length, wordsLen: words.length };
    })()`);
    record('3.长按剔除', '长按剔除cet4词数真实减少且再长按恢复/全剔除置灰',
      afterExCet4.ex && afterExCet4.pool < afterExCet4.wordsLen && !afterReCet4.ex && afterReCet4.pool === afterReCet4.wordsLen && allExState.disabled && allExState.restoredPool === allExState.wordsLen,
      JSON.stringify({ afterExCet4, afterReCet4, allExState }));

    // 4. 数量手动输入边界（0 / -1 / abc / 999999 / 10）
    const countBounds = await s.evalVal(`(() => ({
      empty: qnResolveCount("", 100),
      zero: qnResolveCount("0", 100),
      neg: qnResolveCount("-5", 100),
      abc: qnResolveCount("abc", 100),
      over: qnResolveCount("999999", 100),
      exact: qnResolveCount("10", 100)
    }))()`);
    record('4.数量边界', '空/0/负/字母视作全部，超限钳制，正常值精确',
      countBounds.empty === 100 && countBounds.zero === 100 && countBounds.neg === 100 && countBounds.abc === 100 && countBounds.over === 100 && countBounds.exact === 10,
      JSON.stringify(countBounds));

    // 5. 真实卡片流：输入 10 词（仅选 gk 以可控），7 次认识 + 3 次回炉（含翻面）
    await s.evalVal(`(() => {
      ["cet4","cet6","ky","top2w"].forEach(id => qnCfg.excludedBooks.add(id));
      const inp = document.getElementById("qnCountInput");
      inp.value = "10";
      inp.dispatchEvent(new Event("input"));
      document.querySelector('#qnOrderChips [data-qno="origin"]').click();
      document.getElementById("qnStartBtn").click();
    })()`);
    await sleep(250);
    const cardCheck = await s.evalVal(`(() => {
      const card = document.getElementById("qnCard");
      const hasTrack = !!card.querySelector(".track-box");
      const hasFav = !!card.querySelector('[data-act="fav"]');
      const hasMaster = !!card.querySelector('[data-act="mastered"]');
      document.getElementById("qnMeanEl").click();
      const meanOpen = document.getElementById("qnMeanEl").classList.contains("open");
      const qLen = qnSession.queue.length;
      const firstId = String(qnSession.queue[0].id);
      const secondId = String(qnSession.queue[1].id);
      const thirdId = String(qnSession.queue[2].id);
      return { hash: location.hash, hasTrack, hasFav, hasMaster, meanOpen, qLen, firstId, secondId, thirdId };
    })()`);
    await s.shot('qn_mobile_card.png');

    // 第 1/2/3 张点回炉，第 4..10 张点认识
    await s.evalVal(`(() => {
      for(let i=0;i<3;i++) document.getElementById("qnForgetBtn").click();
      for(let i=0;i<7;i++) document.getElementById("qnKnowBtn").click();
    })()`);
    await sleep(200);
    const afterRound1 = await s.evalVal(`(() => ({
      doneLine: (document.querySelector(".qn-done-line")||{}).textContent,
      qfKeys: Object.keys(quickForget),
      n1: quickForget[${JSON.stringify(cardCheck.firstId)}]?.n,
      hasBook: !!quickForget[${JSON.stringify(cardCheck.firstId)}]?.book,
      hasLastAt: !!quickForget[${JSON.stringify(cardCheck.firstId)}]?.lastAt
    }))()`);
    await s.shot('qn_mobile_done.png');

    record('5.卡片流程', '10词3回炉7认识，认识不写、回炉精准写quickForget n=1且无正式控件',
      cardCheck.hash === '#/quick' && !cardCheck.hasTrack && !cardCheck.hasFav && !cardCheck.hasMaster && cardCheck.meanOpen && cardCheck.qLen === 10
      && afterRound1.doneLine === '本轮过了 10 个，回炉 3 个' && afterRound1.qfKeys.length === 3 && afterRound1.n1 === 1 && afterRound1.hasBook && afterRound1.hasLastAt,
      JSON.stringify({ cardCheck, afterRound1 }));

    // 6. 再筛一遍这 3 个：对第 1 个词再连续两次回炉（两次子轮），验证 n 累加到 3
    await s.evalVal(`(() => {
      document.getElementById("qnRescreenBtn").click();
      const targetId = ${JSON.stringify(cardCheck.firstId)};
      while(qnSession.active){
        const cur = qnSession.queue[qnSession.cursor];
        if(String(cur.id) === targetId) document.getElementById("qnForgetBtn").click();
        else document.getElementById("qnKnowBtn").click();
      }
      document.getElementById("qnRescreenBtn").click();
      while(qnSession.active){
        document.getElementById("qnForgetBtn").click();
      }
    })()`);
    const nAfter3 = await s.evalVal(`quickForget[${JSON.stringify(cardCheck.firstId)}]?.n`);
    record('6.次数累加', '多次速记回炉同一词 n 累加至 3（只加不减）', nAfter3 === 3, 'n=' + nAfter3);

    // 7. 彻底隔离校验（对比速记前后的正式快照）
    const formalSnap1 = await s.evalVal(`(() => {
      const g = sessionGroups(Date.now(), todayStart());
      const hn = homeNumbers(g.g, todayStart());
      return JSON.stringify({
        home: hn,
        stats: studyStats,
        dailyQuota: settings.dailyQuota,
        progress: collectProgressAndImported().progress
      });
    })()`);
    record('7.红线5彻底隔离', '速记全流程后正式首页/统计/配额/progress 零字节变化', formalSnap0 === formalSnap1);

    // 8. 混选去重：仅选 cet4 + 勾选速记遗忘（含 1 个纯 top2w 词 + 3 个 gk 词，其中部分在 cet4 部分不在）
    const mixCheck = await s.evalVal(`(() => {
      const pureTopWord = words.find(w => Array.isArray(w.bookIds) && !w.bookIds.some(t => ["gk","cet4","cet6","ky"].includes(t)));
      quickForget[String(pureTopWord.id)] = { n: 2, lastAt: Date.now(), book: "top2w", word: pureTopWord.word };
      qnCfg = { excludedBooks: new Set(["gk","cet6","ky","top2w"]), includeQf: true, count: "", order: "random" };
      const info = qnBuildCandidatePool();
      const cet4Ids = new Set(words.filter(w => inBook(w, "cet4")).map(w => String(w.id)));
      const extraFromQf = Object.keys(quickForget).filter(id => !cet4Ids.has(id)).length;
      const uniq = new Set(info.pool.map(w => String(w.id)));
      return { poolLen: info.pool.length, uniqLen: uniq.size, expected: cet4Ids.size + extraFromQf };
    })()`);
    record('8.混选去重', '四级 + 速记遗忘混选按 wordId 精准去重', mixCheck.poolLen === mixCheck.uniqLen && mixCheck.poolLen === mixCheck.expected, JSON.stringify(mixCheck));

    // 9. 「速记遗忘」页：降序、门槛筛选、已掌握 + 3 秒撤销 + 永久移除 + 一键速记
    await s.evalVal(`openQnForgetView();`);
    await sleep(250);
    const qfViewCheck = await s.evalVal(`(() => {
      const rows = Array.from(document.querySelectorAll("#qfList .qf-row"));
      const counts = rows.map(r => Number((r.querySelector(".qf-cnt")||{}).textContent.replace(/[^0-9]/g,"")));
      const sorted = counts.every((v,i)=> i===0 || counts[i-1] >= v);
      document.querySelector('#qfFilterBar [data-qfm="2"]').click();
      const ge2 = document.querySelectorAll("#qfList .qf-row").length;
      document.querySelector('#qfFilterBar [data-qfm="3"]').click();
      const ge3 = document.querySelectorAll("#qfList .qf-row").length;
      document.querySelector('#qfFilterBar [data-qfm="1"]').click();
      return { totalRows: rows.length, counts, sorted, ge2, ge3 };
    })()`);
    await s.shot('qn_mobile_qforget.png');

    // 点「已掌握」→ 出现撤销 → 点撤销还原 → 再点「已掌握」持久移除
    const masterUndoCheck = await s.evalVal(`(() => {
      const firstRow = document.querySelector("#qfList .qf-row");
      const targetId = firstRow.dataset.qfId;
      firstRow.querySelector('[data-qfa="master"]').click();
      const removedTemp = !quickForget[targetId];
      const undoBar = document.querySelector('.qf-undo-row[data-qf-undo="'+targetId+'"]');
      const hasUndo = !!undoBar;
      undoBar.querySelector("button").click();
      const restored = !!quickForget[targetId];
      const rowAgain = document.querySelector('#qfList .qf-row[data-qf-id="'+targetId+'"]');
      rowAgain.querySelector('[data-qfa="master"]').click();
      return { targetId, removedTemp, hasUndo, restored, finalDeleted: !quickForget[targetId] };
    })()`);
    record('9.速记遗忘页', '降序+筛选(>=2/>=3)+已掌握3秒可撤销+确认移除持久生效',
      qfViewCheck.sorted && qfViewCheck.totalRows === 4 && qfViewCheck.ge2 === 2 && qfViewCheck.ge3 === 1
      && masterUndoCheck.removedTemp && masterUndoCheck.hasUndo && masterUndoCheck.restored && masterUndoCheck.finalDeleted,
      JSON.stringify({ qfViewCheck, masterUndoCheck }));

    // 10. 重置正式进度保留 quickForget + v2 备份/恢复 + 老备份兼容 + 独立清空
    const backupCheck = await s.evalVal(`(() => {
      const beforeKeys = Object.keys(quickForget).sort();
      resetLearningProgress();
      const afterResetKeys = Object.keys(quickForget).sort();
      const v2 = buildBackupV2();
      const hasQfInV2 = !!(v2.quickForget && Object.keys(v2.quickForget).length === beforeKeys.length);
      quickForget = {};
      restoreFromBackupData(v2, {skipPreSnapshot:true});
      const restoredKeys = Object.keys(quickForget).sort();
      const oldBackup = { format:"wordnote_backup_v2", version:2, settings:{}, stats:{days:{}}, progress:[] };
      restoreFromBackupData(oldBackup, {skipPreSnapshot:true});
      const oldCompatEmpty = Object.keys(quickForget).length === 0;
      restoreFromBackupData(v2, {skipPreSnapshot:true});
      // 二次确认独立清空
      const btn = document.getElementById("clearQfBtn");
      clearQuickForgetArm(btn);
      const armed = btn.dataset.st === "armed";
      clearQuickForgetArm(btn);
      const cleared = Object.keys(quickForget).length === 0;
      return {
        preservedOnReset: JSON.stringify(beforeKeys) === JSON.stringify(afterResetKeys),
        hasQfInV2,
        restoredOk: JSON.stringify(beforeKeys) === JSON.stringify(restoredKeys),
        oldCompatEmpty,
        armed,
        cleared
      };
    })()`);
    record('10.重置与备份', '重置正式进度保留quickForget/v2备份恢复一致/老备份兼容/独立二次清空',
      Object.values(backupCheck).every(Boolean), JSON.stringify(backupCheck));

    // 11. 规则 v2.0 (2026-12-05 修订点专项)：5.3 顺延 vs 6.3 跨4点 + 6.2 (+2天04:00) + 5.2 okAt + HELP_DATA
    const ruleDeltaCheck = await s.evalVal(`(() => {
      // (a) 6.2: 5h轮跨4点补做 -> L3 压到今天04:00 -> 第3场答对 -> L4 且 dueAt === +2天04:00 (非+6天)
      localStorage.clear(); seedData(); settings.onboarded = true;
      const now = Date.now(), t0 = todayStart();
      const w62 = words[10];
      w62.learnedAt = t0 - 86400e3;
      w62.lastResultAt = t0 - 86400e3 + 3600e3;
      w62.stage = 1;
      w62.nextReviewAt = dayCutAt(t0) - 1000;
      knowWord(w62.id); // 补做升L3压今天04:00
      const afterCarryFix = { stage: w62.stage, isComp: isL2Comp(w62), dueEqToday04: w62.nextReviewAt === dueDayAt(now, 0) };
      knowWord(w62.id); // 第3场再答对 -> 升L4(stage=3), +2天04:00
      const due2 = dueDayAt(Date.now(), 2);
      const due6 = dueDayAt(Date.now(), 6);
      const afterCompOk = { stage: w62.stage, dueIs2d: Math.abs(w62.nextReviewAt - due2) < 5000, not6d: w62.nextReviewAt !== due6 };

      // (b) 5.3 没搭上顺延（不作废 step） vs 6.3 到点没做跨4点（作废回到 step=0）
      // 先将已发新词全部推进到 L2（s2=true），排除前面 knowWord 触发 ensureDailyNew 残留的未答新词
      words.forEach(x => {
        if (x.learnedAt && x.learnedAt >= t0) {
          x.stage = 1; x.lastResultAt = t0 + 2000; x.nextReviewAt = now + 10000;
        }
      });
      const wNew = words[20];
      wNew.learnedAt = t0 + 1000; wNew.lastResultAt = t0 + 2000; wNew.stage = 1; wNew.nextReviewAt = now + 10000;
      const w53 = words[21];
      w53.stage = 3; w53.inspBase = 3; w53.inspStep = 0; w53.inspFail = 0; w53.nextReviewAt = dayCutAt(t0);
      knowWord(w53.id); // 新词批已进 L2 (s2=true), 没搭上当天1h轮 -> inspStep=1 且 nextReviewAt=明天04:00
      const tomorrow04 = dueDayAt(Date.now(), 1);
      const nextIsTomorrow04 = w53.nextReviewAt === tomorrow04;
      // 跨 4 点到次日时，因 w53.nextReviewAt === tomorrow04 >= dayCutAt(t0+86400e3)，走 5.3 顺延不作废 step
      settings.resetDay = "";
      rolloverL1Reset(t0 + 86400e3);
      const res53 = { step: w53.inspStep, nextIsTomorrow04, keptStepAfterRollover: (w53.inspStep|0) === 1 };

      const w63 = words[22];
      w63.stage = 3; w63.inspBase = 3; w63.inspStep = 1; w63.inspFail = 1; w63.nextReviewAt = dayCutAt(t0) - 5000;
      settings.resetDay = "";
      rolloverL1Reset(t0);
      const res63 = { step: w63.inspStep, failKept: w63.inspFail === 1 };

      // (c) 5.2 okAt: 回炉不写 okAt，getTodayPool().done 不虚涨
      const wf = words[30];
      wf.learnedAt = t0 + 1000;
      forgetWord(wf.id);
      const okAtAfterForget = wf.okAt;
      const poolDoneCount = getTodayPool().done.filter(x => x.id === wf.id).length;

      // (d) HELP_DATA 文案对账
      const helpStr = JSON.stringify(HELP_DATA);
      const helpClean = !helpStr.includes("不会降档") && !helpStr.includes("三栏直接相加可能比它大") && helpStr.includes("三步检验") && helpStr.includes("速记模式");

      return { afterCarryFix, afterCompOk, res53, res63, okAtNull: !okAtAfterForget && poolDoneCount === 0, helpClean };
    })()`);
    record('11.v2.0定稿对账', '6.2(+2天04:00)/5.3vs6.3边界/5.2(okAt)/HELP_DATA全面对齐',
      ruleDeltaCheck.afterCarryFix.stage === 2 && ruleDeltaCheck.afterCarryFix.isComp && ruleDeltaCheck.afterCarryFix.dueEqToday04
      && ruleDeltaCheck.afterCompOk.stage === 3 && ruleDeltaCheck.afterCompOk.dueIs2d && ruleDeltaCheck.afterCompOk.not6d
      && ruleDeltaCheck.res53.step === 1 && ruleDeltaCheck.res53.nextIsTomorrow04 && ruleDeltaCheck.res53.keptStepAfterRollover
      && ruleDeltaCheck.res63.step === 0 && ruleDeltaCheck.res63.failKept
      && ruleDeltaCheck.okAtNull && ruleDeltaCheck.helpClean,
      JSON.stringify(ruleDeltaCheck));

    // 12. 平板深色模式 768x1024 视觉复测
    await s.send('Emulation.setDeviceMetricsOverride', { width: 768, height: 1024, deviceScaleFactor: 2, mobile: true });
    await s.evalVal(`(() => {
      settings.theme = "dark"; applyTheme();
      quickForget = {};
      for(let i=0;i<4;i++) quickForget[String(words[i].id)] = { n: 4-i, lastAt: Date.now()-i*60000, book: "cet4", word: words[i].word };
      location.hash = "#/all";
      renderAllViews();
    })()`);
    await sleep(250);
    await s.shot('qn_tablet_dark_all.png');
    await s.evalVal(`document.getElementById("qnEntryBtn").click();`);
    await sleep(250);
    await s.shot('qn_tablet_dark_cfg.png');
    await s.evalVal(`closeQnConfig(); openQnForgetView();`);
    await sleep(250);
    const padCheck = await s.evalVal(`({
      overflowX: document.documentElement.scrollWidth - window.innerWidth,
      qfRows: document.querySelectorAll("#qfList .qf-row").length
    })`);
    await s.shot('qn_tablet_dark_qf.png');
    record('12.平板深色视口', '768x1024 深色下速记入口/配置/遗忘本零溢出', padCheck.overflowX <= 0 && padCheck.qfRows === 4, JSON.stringify(padCheck));

    record('13.运行时纯净', '全程 console.error=0 且 pageerror=0',
      s.consoleErrors.length === 0 && s.pageErrors.length === 0,
      `console=${s.consoleErrors.length}, page=${s.pageErrors.length}`);
  } finally {
    await s.close();
  }

  const failed = results.filter(r => !r.pass);
  console.log(`\n=== 汇总: ${results.length - failed.length}/${results.length} 通过, ${failed.length} 失败 ===`);
  if (failed.length) {
    failed.forEach(f => console.error(`  FAIL: [${f.group}] ${f.name} -> ${f.detail}`));
    process.exit(1);
  }
})();
