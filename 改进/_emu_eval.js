/* 在 MuMu 模拟器的 WebView 里执行 JS（CDP），用于真机验收。
   用法：node 改进/_emu_eval.js "表达式"
   前置（每次都要重新做，adb daemon 会重启）：
     adb connect 127.0.0.1:16448
     PID=$(adb shell pidof com.wordnote.mobile)
     adb forward tcp:9222 localabstract:webview_devtools_remote_$PID
   端口可用 EMU_PORT 覆盖（默认 9222）。 */
const P = process.env.EMU_PORT || '9222';
const EXPR = process.argv.slice(2).join(' ');

(async () => {
  const list = await (await fetch('http://127.0.0.1:' + P + '/json')).json();
  const page = list.find(t => t.type === 'page');
  if (!page) { console.error('没有找到 page'); process.exit(1); }
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0;
  const pend = new Map();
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
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');
  const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) {
    console.log('异常:', r.exceptionDetails.text, JSON.stringify(r.exceptionDetails.exception && r.exceptionDetails.exception.description, null, 1));
  } else {
    console.log(JSON.stringify(r.result.value, null, 1));
  }
  try { ws.close(); } catch (e) {}
  process.exit(0);
})();
