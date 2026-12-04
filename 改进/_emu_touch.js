/* 在 MuMu 的 WebView 里做一次「按住 → 松开」，用 CDP 的 Input.dispatchTouchEvent。
   这是唯一能可靠验证长按手势的办法：adb input swipe 同点长按在 MuMu 上会被吃成一次瞬时点按。

   用法：node 改进/_emu_touch.js [按住毫秒] [选择器]
   默认 900ms、'#bookChips .chip'（第一颗词书胶囊）。
   前置同 _emu_eval.js：adb connect + adb forward tcp:9222。 */
const HOLD = parseInt(process.argv[2] || '900', 10);
const SEL = process.argv[3] || '#bookChips .chip';
const P = process.env.EMU_PORT || '9222';

const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await (await fetch('http://127.0.0.1:' + P + '/json')).json();
  const page = list.find(t => t.type === 'page');
  if (!page) { console.error('没有找到 page'); process.exit(1); }
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const d = JSON.parse(ev.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id); pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
    }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  const evalJs = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.text);
    return r.result.value;
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');

  const rect = await evalJs(`(function(){
    var c=document.querySelector(${JSON.stringify(SEL)});
    if(!c) return null;
    var r=c.getBoundingClientRect();
    return {x:r.left+r.width/2, y:r.top+r.height/2, txt:c.textContent.trim()};
  })()`);
  if (!rect) { console.error('找不到元素:', SEL); process.exit(1); }
  console.log('目标:', rect.txt, '中心点 CSS:', Math.round(rect.x), Math.round(rect.y));

  const before = await evalJs(`({ex:(typeof excludeBooks==='undefined'?[]:excludeBooks.slice()),
    chipEx:document.querySelectorAll('#bookChips .chip.ex').length})`);
  console.log('按住前:', JSON.stringify(before));

  await send('Input.dispatchTouchEvent', {
    type: 'touchStart',
    touchPoints: [{ x: rect.x, y: rect.y, radiusX: 2, radiusY: 2, force: 1, id: 1 }]
  });
  await sleep(HOLD);
  await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await sleep(400);

  const after = await evalJs(`({ex:(typeof excludeBooks==='undefined'?[]:excludeBooks.slice()),
    chipEx:document.querySelectorAll('#bookChips .chip.ex').length,
    gkRows:(function(){var n=0;document.querySelectorAll('#allList .word-row').forEach(function(r){
      var w=findWord(r.dataset.id);var ids=w?(Array.isArray(w.bookIds)?w.bookIds:[w.bookId]):[];
      if(ids.indexOf('gk')>=0) n++;});return n;})()})`);
  console.log('按住后:', JSON.stringify(after));
  console.log(after.chipEx > 0 ? '✓ 长按生效' : '✗ 长按没生效');

  try { ws.close(); } catch (e) {}
  process.exit(0);
})();
