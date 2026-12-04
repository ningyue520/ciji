/* 开屏验证：证明「每次冷启动都播」，且老机器残留的 wn_splash_v=1 不再拦它。
   用法：node _verify_splash.js <html> <宽> <高>
   产出：_v_boot1.png  第一次冷启动 t=1.3s（应在播开屏）
         _v_boot2.png  第二次冷启动 t=1.3s（也应该在播 —— 这就是用户要的）
         _v_home_dark.png  播完后的深色首页
         _v_home_light.png 切浅色后的首页
   刻意在页面脚本前塞进 wn_splash_v=1，复现「上一版装过、localStorage 里留着旧标记」的真机状态。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const W = parseInt(process.argv[3] || '324', 10);
const H = parseInt(process.argv[4] || '692', 10);
const PORT = 9900 + Math.floor(Math.random() * 50);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_sv_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(250);
  }
  if (!list || !list.some(t => t.type === 'page')) {
    console.error('无法连接 CDP'); try { proc.kill(); } catch (e) {} process.exit(1);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map(); const logs = [];
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
    if (dd.method === 'Runtime.exceptionThrown') {
      const d = dd.params.exceptionDetails;
      logs.push('EXC: ' + ((d.exception && d.exception.description) || d.text));
    }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });

  // 每次导航前都先塞旧标记：模拟用户手机（装过 10-29 11:01 那版）
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: 'try{if(!sessionStorage.getItem("__seeded")){localStorage.setItem("wn_splash_v","1");sessionStorage.setItem("__seeded","1");}}catch(e){}'
  });

  const shot = async name => {
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const p = path.resolve(name);
    fs.writeFileSync(p, Buffer.from(r.data, 'base64'));
    console.log('截图', name);
  };
  const state = async () => {
    const r = await send('Runtime.evaluate', { expression: `(()=>{
      var s=document.getElementById('wnSplash');
      var ls={}; try{ ls.splash=localStorage.getItem('wn_splash_v'); }catch(e){ ls.splash='(err)'; }
      return { has:!!s, disp:s?getComputedStyle(s).display:'-', op:s?getComputedStyle(s).opacity:'-',
               cls:s?(s.className||''):'-', ls:ls.splash,
               vh:innerHeight, scroll:document.documentElement.scrollHeight,
               bootKeys:Object.keys(sessionStorage) };
    })()`, returnByValue: true });
    return r.result.value;
  };

  // ---- 第一次冷启动 ----
  await send('Page.navigate', { url: TARGET });
  await sleep(1300);
  console.log('boot1:', JSON.stringify(await state()));
  await shot('_v_boot1.png');

  // 等开屏播完（竹门 3.44s / 机甲 3.4s）+ 淡出
  await sleep(3200);
  console.log('after:', JSON.stringify(await state()));
  await shot('_v_home_dark.png');

  // 切浅色看首页
  await send('Runtime.evaluate', { expression:
    "try{settings.theme='light';applyTheme();renderStartPanel();}catch(e){}" });
  await sleep(800);
  const homeLight = await state();
  console.log('homeLight:', JSON.stringify(homeLight));
  await shot('_v_home_light.png');

  // ---- 第二次冷启动（同一台"手机"，localStorage 里已经有 wn_splash_v=1）----
  await send('Page.navigate', { url: TARGET });
  await sleep(1300);
  const b2 = await state();
  console.log('boot2:', JSON.stringify(b2));
  await shot('_v_boot2.png');

  const ok = b2.has && b2.disp !== 'none' && parseFloat(b2.op) > 0.5;
  console.log(ok ? '✅ 第二次冷启动仍然在播开屏' : '❌ 第二次冷启动没有开屏');
  if (logs.length) console.log('JS异常:\n' + logs.join('\n')); else console.log('无JS异常');

  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
