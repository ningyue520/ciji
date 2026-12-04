/* 在 MuMu 的 WebView 里真点一下（CDP Input.dispatchTouchEvent），
   量「变色亮到什么时候才收」以及这一下有没有真的放音频。
   为什么要这个脚本：`element.click()` 是脚本调用，不算用户手势，
   自动播放策略会把 a.play() 拦掉 —— 于是「读完才收回」那条路根本走不到，
   只能测到按字数估算的那条。手指点才算手势。

   用法：node 改进/_emu_tap.js [选择器] [观察毫秒]
   默认 '.dt2-frow .fw'、6000ms。
   前置同 _emu_eval.js：adb connect + adb forward tcp:9222，且页面已停在详情页。 */
const SEL = process.argv[2] || '.dt2-frow .fw';
const WATCH = parseInt(process.argv[3] || '6000', 10);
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
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text);
    return r.result.value;
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');

  const rect = await evalJs(`(function(){
    var c=document.querySelector(${JSON.stringify(SEL)});
    if(!c) return null;
    var r=c.getBoundingClientRect();
    return {x:r.left+r.width/2, y:r.top+r.height/2, txt:(c.dataset.say||c.textContent).trim().slice(0,24)};
  })()`);
  if (!rect) { console.error('找不到元素:', SEL); process.exit(1); }

  /* 量法（2026-10-27 改）：不再用页内 rAF 记时间。
     rAF 轮询的 t0 存在页面上，上一轮的循环会和这一轮抢同一个 __tapRec，
     测出过「变色持续 29801ms / 55849ms」这种明显是旧循环写进去的假数据。
     现在改成 Node 侧每 150ms 查一次页面状态，时间基准全在 Node 端，不会串。 */
  await send('Input.dispatchTouchEvent', {
    type: 'touchStart',
    touchPoints: [{ x: rect.x, y: rect.y, radiusX: 2, radiusY: 2, force: 1, id: 1 }]
  });
  await sleep(70);            /* 真手指也不会按住 0ms */
  await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  const t0 = Date.now();

  /* SHOT=路径：点完默认 320ms 立刻截屏（要等过 transition:color .26s 才看得见目标色）。
     必须在同一个进程里截 —— 另开一次 adb screencap 要 300ms+，换个 shell 还会丢 forward。
     SHOT_DELAY 可改等待毫秒。 */
  if (process.env.SHOT) {
    await sleep(parseInt(process.env.SHOT_DELAY || '320', 10));
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    require('fs').writeFileSync(process.env.SHOT, Buffer.from(shot.data, 'base64'));
    console.log('已截图', process.env.SHOT);
  }

  const est = await evalJs(`(function(){ try{ return flashEstimate(${JSON.stringify(rect.txt)}); }catch(e){ return 0; } })()`);

  let onAt = 0, offAt = 0, audioAt = 0, audioDur = 0, left = false;
  const step = 150;
  for (let i = 0; i < Math.ceil(WATCH / step); i++) {
    await sleep(step);
    const st = await evalJs(`(function(){
      var c=document.querySelector(${JSON.stringify(SEL)});
      /* 必须用裸标识符 lastRealAudio：它是 let 声明，不挂 window */
      var a=(typeof lastRealAudio!=="undefined")?lastRealAudio:null;
      return {on:!!(c&&c.classList.contains('tapflash')),
              playing:!!(a&&!a.paused),
              dur:a?Math.round((a.duration||0)*1000):0};
    })()`);
    const el = Date.now() - t0;
    if (st.on) {
      if (!onAt) onAt = el;
      left = true;
    } else if (onAt) {
      offAt = el; left = false; break;     /* 已收回，提前结束 */
    }
    if (st.playing && !audioAt) { audioAt = el; audioDur = st.dur; }
    left = st.on;
  }

  console.log('目标:', rect.txt, '@', Math.round(rect.x) + ',' + Math.round(rect.y));
  console.log('记录:', JSON.stringify({ onAt, offAt, audioAt, audioDur, est }));
  console.log('变色仍在:', left);
  console.log(offAt
    ? '✓ 变色持续 ' + offAt + 'ms（按字数估算 ' + est + 'ms）'
      + (audioAt ? '，音频在放，时长 ' + audioDur + 'ms' : '，未检出音频（走估算）')
    : '✗ 观察窗内没收（异常）');

  try { ws.close(); } catch (e) {}
  process.exit(0);
})();
