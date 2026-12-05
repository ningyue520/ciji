/* 批量运行核心规则 v1.5 探针 + 启动性能基线测量
   用法：node 改进/_run_probes.js [htmlPath] */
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
if (!BROWSER) { console.error('找不到可用浏览器'); process.exit(1); }

const ROOT = path.resolve(__dirname, '..');
const HTML = path.resolve(process.argv[2] || path.join(ROOT, '下方中文释义版/源码/词记主程序.html'));
const URL = 'file:///' + HTML.replace(/\\/g, '/');

const PROBES = [
  '_probe_inspect_v3.js',
  '_probe_repass.js',
  '_probe_rollover_c.js',
  '_probe_no_new_day.js',
  '_probe_home_fraction_v2.js',
  '_probe_home_cells.js',
  '_probe_all_segments_v2.js',
  '_probe_insp1_visible.js',
  '_probe_session_boundary.js',
  '_probe_batch_v2.js',
  '_probe_9stage.js',
  '_probe_rollover_b.js',
  '_probe_batch_v3.js',
  '_probe_gate_round.js',
  '_probe_session_flow.js',
  '_probe_carry_rule.js',
  '_probe_early_window.js',
];

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function runOne(send, probeFile) {
  await send('Emulation.setDeviceMetricsOverride', { width: 420, height: 900, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: 'about:blank' });
  await sleep(80);
  await send('Page.navigate', { url: URL });
  for (let i = 0; i < 60; i++) {
    const r = await send('Runtime.evaluate', {
      expression: 'document.readyState === "complete" && typeof words !== "undefined" && typeof renderStartPanel === "function"',
      returnByValue: true
    });
    if (r.result && r.result.value === true) break;
    await sleep(100);
  }
  await sleep(200);
  await send('Runtime.evaluate', { expression: 'try{ localStorage.clear(); }catch(e){}', returnByValue: true });

  const perfRes = await send('Runtime.evaluate', {
    expression: `(function(){
      var n = performance.getEntriesByType('navigation')[0];
      return n ? { dcl: Math.round(n.domContentLoadedEventEnd), load: Math.round(n.loadEventEnd) } : null;
    })()`,
    returnByValue: true
  });

  const code = fs.readFileSync(path.join(__dirname, probeFile), 'utf8');
  const res = await send('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true });
  if (res.exceptionDetails) {
    const msg = (res.exceptionDetails.exception && res.exceptionDetails.exception.description) || res.exceptionDetails.text;
    return { probeFile, pass: false, total: 0, passed: 0, failed: ['EXC: ' + msg], perf: perfRes.result && perfRes.result.value };
  }
  const val = res.result ? res.result.value : null;
  if (!val || typeof val !== 'object') {
    return { probeFile, pass: false, total: 0, passed: 0, failed: ['INVALID_RESULT: ' + JSON.stringify(val)], perf: perfRes.result && perfRes.result.value };
  }
  // 兼容两种探针格式：{ 通过: N, 失败: M, 明细失败/失败明细 } vs { 断言名: true/失败串 }
  if (typeof val['通过'] === 'number' && typeof val['失败'] === 'number') {
    const passedN = val['通过'];
    const failedN = val['失败'];
    const totalN = passedN + failedN;
    const failedList = [];
    if (failedN > 0) {
      if (Array.isArray(val['明细失败'])) failedList.push(...val['明细失败'].map(String));
      else if (val['失败明细']) failedList.push(String(val['失败明细']));
      else failedList.push(`失败 ${failedN} 项`);
    }
    return {
      probeFile,
      pass: failedN === 0,
      total: totalN,
      passed: passedN,
      failed: failedList,
      perf: perfRes.result && perfRes.result.value
    };
  }
  const INFO_KEYS = new Set(['结论', 'bad', 'summary', 'note']);
  const keys = Object.keys(val).filter(k => !k.startsWith('_') && !INFO_KEYS.has(k));
  const failed = [];
  for (const k of keys) {
    if (val[k] !== true) failed.push(`${k}: ${val[k]}`);
  }
  if (val['结论'] && String(val['结论']) !== '全部通过' && failed.length === 0) {
    failed.push('结论: ' + val['结论']);
  }
  if (val._pass === false && failed.length === 0) {
    failed.push('_errs: ' + JSON.stringify(val._errs));
  }
  return {
    probeFile,
    pass: failed.length === 0 && (val._pass !== false),
    total: keys.length,
    passed: keys.length - failed.length,
    failed,
    perf: perfRes.result && perfRes.result.value
  };
}

(async () => {
  const port = 9610 + Math.floor(Math.random() * 80);
  const udd = path.join(os.tmpdir(), 'wn_probes_' + Date.now());
  const proc = spawn(BROWSER, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + port,
    '--window-size=420,900', 'about:blank'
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
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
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

  let allTotal = 0, allPassed = 0, failedProbes = 0;
  const dcls = [];
  for (const p of PROBES) {
    const r = await runOne(send, p);
    allTotal += r.total; allPassed += r.passed;
    if (r.perf && r.perf.dcl) dcls.push(r.perf.dcl);
    const mark = r.pass ? 'PASS' : 'FAIL';
    console.log(`[${mark}] ${r.probeFile.padEnd(28)} ${r.passed}/${r.total}${r.perf ? '  DCL=' + r.perf.dcl + 'ms' : ''}`);
    if (!r.pass) {
      failedProbes++;
      for (const f of r.failed.slice(0, 10)) console.log('   -> ' + f);
    }
  }

  const avgDcl = dcls.length ? Math.round(dcls.reduce((a, b) => a + b, 0) / dcls.length) : 0;
  console.log(`\nSummary: ${PROBES.length - failedProbes}/${PROBES.length} probes passed, ${allPassed}/${allTotal} assertions passed, avg DCL=${avgDcl}ms`);

  ws.close(); proc.kill();
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(failedProbes > 0 ? 1 : 0);
})();
