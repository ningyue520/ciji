/* 调节器验证（2026-10-27 深夜）
   验四件事：① 补全后的字号参数都在面板里且真的改到 CSS；② 切主题不再覆盖取景位置；
   ③ 撤回按钮能退回上一步；④ 没有 JS 异常。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/改进/首页版式调节器.html';
const PORT = 9435;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const HELP = `
  window.__pick = function(k){
    var rows=[].slice.call(document.querySelectorAll('#plist .prow'));
    for(var i=0;i<rows.length;i++){ if(rows[i].querySelector('label').title===k) return rows[i]; }
    return null;
  };
  window.__set = function(k,v){ var r=__pick(k); if(!r) return 'no '+k;
    var nm=r.querySelector('input[type=number]'); nm.value=v;
    nm.dispatchEvent(new Event('input',{bubbles:true}));
    nm.dispatchEvent(new Event('change',{bubbles:true})); return 'ok'; };
  window.__get = function(k){ var r=__pick(k); return r? r.querySelector('input[type=number]').value : 'no '+k; };
  window.__fs = function(sel){ var e=document.querySelector('#phone '+sel);
    return e? getComputedStyle(e).fontSize : 'missing'; };
  'ok';
`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_reg_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=1200,980', HTML
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const errs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.method === 'Runtime.exceptionThrown') errs.push(dd.params.exceptionDetails.text + ' ' +
      ((dd.params.exceptionDetails.exception || {}).description || ''));
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return 'EXC ' + JSON.stringify(r.exceptionDetails.text);
    return r.result.value;
  };

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(1900);
  await ev(HELP);

  // ① 参数数量与字号项
  console.log('面板参数条数：' + await ev(`document.querySelectorAll('#plist .prow').length`));
  console.log('字号默认：顶栏 ' + await ev(`__get('mhTitleSize')`) +
              ' 顶栏进度 ' + await ev(`__get('mhProgSize')`) +
              ' 底栏 ' + await ev(`__get('tabSize')`) +
              ' 日期 ' + await ev(`__get('eyebrowSize')`) +
              ' 个词 ' + await ev(`__get('unitSize')`) +
              ' 列表文字 ' + await ev(`__get('kSize')`) +
              ' 列表数字 ' + await ev(`__get('vSize')`) +
              ' 按钮 ' + await ev(`__get('startSize')`) +
              ' 倒计时 ' + await ev(`__get('cdSize')`) +
              ' 提醒我 ' + await ev(`__get('remindSize')`) +
              ' 重新排 ' + await ev(`__get('refreshSize')`));

  // ② 改字号 → 看真 CSS 是否跟着走
  console.log('改前：k=' + await ev(`__fs('.sp2-k')`) + ' v=' + await ev(`__fs('.sp2-v')`) +
              ' tab=' + await ev(`__fs('#tabbar .tab2')`) + ' title=' + await ev(`__fs('#mobileHeader .mh-title')`));
  for (const [k, v] of [['kSize', 17], ['vSize', 19], ['tabSize', 11], ['mhTitleSize', 17],
                        ['startSize', 18], ['cdSize', 14], ['unitSize', 14]]) {
    await ev(`__set('${k}',${v})`);
  }
  await sleep(500);
  console.log('改后：k=' + await ev(`__fs('.sp2-k')`) + ' v=' + await ev(`__fs('.sp2-v')`) +
              ' tab=' + await ev(`__fs('#tabbar .tab2')`) + ' title=' + await ev(`__fs('#mobileHeader .mh-title')`) +
              ' 按钮=' + await ev(`__fs('.sp2-start')`) + ' 倒计时=' + await ev(`__fs('.sp2-cd')`) +
              ' 个词=' + await ev(`__fs('.sp2-unit')`));

  // ③ 取景位置跨主题记忆
  await ev(`__set('decoPos', 72)`);
  await sleep(400);
  console.log('当前 dark 取景=' + await ev(`__get('decoPos')`));
  await ev(`document.querySelector('#themeRow [data-th="light"]').click()`);
  await sleep(400);
  console.log('切 light 取景=' + await ev(`__get('decoPos')`) + '（应是墨图自己那套）');
  await ev(`__set('decoPos', 15)`);
  await sleep(300);
  await ev(`document.querySelector('#themeRow [data-th="dark"]').click()`);
  await sleep(400);
  console.log('切回 dark 取景=' + await ev(`__get('decoPos')`) + '（应仍是 72，不再被重置）');

  // ④ 撤回
  const before = await ev(`__get('kSize')`);
  console.log('撤回按钮文案：' + await ev(`document.getElementById('btnUndo').textContent`));
  await ev(`document.getElementById('btnUndo').click()`);
  await sleep(500);
  console.log('撤回后 kSize=' + await ev(`__get('kSize')`) + '（撤回前 ' + before + '），按钮：' +
              await ev(`document.getElementById('btnUndo').textContent`));

  console.log('JS 异常：' + (errs.length ? errs.join(' | ') : '无'));

  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
