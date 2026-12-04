/* 在 MuMu 里对 App 的 WebView 远程求值（真机调试用）
   前提：MainActivity 已开 WebView.setWebContentsDebuggingEnabled(true)（MainActivity.java:664）
   用法：
     export MSYS_NO_PATHCONV=1
     PID=$(adb -s 127.0.0.1:16384 shell pidof com.wordnote.mobile | tr -d '\r')
     adb -s 127.0.0.1:16384 forward tcp:9222 localabstract:webview_devtools_remote_$PID
     node 改进/_wv_eval.js "<js 表达式>"
   ⚠ adb forward 是 daemon 状态，daemon 被回收后失效 —— forward 和 node 要在同一条命令里跑。 */
const PORT = 9222;
const EXPR = process.argv[2] || '1+1';

(async () => {
  let list = null;
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      list = await r.json();
      if (Array.isArray(list) && list.length) break;
    } catch (e) {}
    await new Promise(r => setTimeout(r, 250));
  }
  if (!list) { console.log('连不上 devtools（forward 没建好？）'); process.exit(1); }
  const page = list.find(t => t.type === 'page') || list[0];
  console.log('目标:', page.url ? page.url.slice(0, 80) : page.title);
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const d = JSON.parse(ev.data);
    if (d.id && pend.has(d.id)) { const { res } = pend.get(d.id); pend.delete(d.id); res(d.result); }
  };
  const send = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, { res }); ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');
  const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) console.log('异常:', (r.exceptionDetails.exception || {}).description);
  else console.log(JSON.stringify(r.result && r.result.value, null, 1));
  try { ws.close(); } catch (e) {}
  process.exit(0);
})();
