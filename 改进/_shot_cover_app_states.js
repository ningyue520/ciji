/* 主程序「遮盖中文」四主题 × 三态截图（一个 Edge 实例跑完，省去反复冷启动）。
   跑法：cd 改进 && node _shot_cover_app_states.js
   产物：改进/遮盖样式截图/主程序/*.png
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = path.join(__dirname, '..', '下方中文释义版', '源码', '词记主程序.html');
const OUT = path.join(__dirname, '遮盖样式截图', '主程序');
fs.mkdirSync(OUT, { recursive: true });
const PORT = 9590 + Math.floor(Math.random() * 20);
const sleep = ms => new Promise(r => setTimeout(r, ms));

const THS = [['light', '浅色'], ['dark', '深色'], ['navy', '海军蓝'], ['ice', '冰蓝']];
const STS = [['0', '全盖'], ['1', '预览一行'], ['2', '全部释义']];

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_appstates_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=1',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=324,760', 'about:blank'
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 120; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(200);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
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
  await send('Emulation.setDeviceMetricsOverride', {
    width: 324, height: 760, deviceScaleFactor: 1, mobile: false
  });
  await send('Page.navigate', { url: 'file:///' + HTML.replace(/\\/g, '/') });
  await sleep(5000); // 词库 19,582 词，冷启动要等

  const evalJS = code => send('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true });

  for (const [th, thName] of THS) {
    for (const [st, stName] of STS) {
      const setup = `(function(){
        try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
        try{ location.hash='#/all'; }catch(e){}
        settings.theme='${th}'; applyTheme();
        settings.coverMode=${st}; renderView();
        try{ renderAllWords(); }catch(e){}
        try{ var t=document.getElementById('toastWrap'); if(t) t.innerHTML=''; }catch(e){}
        return document.querySelectorAll('.word-row.simple').length;
      })()`;
      const r = await evalJS(setup);
      if (r.exceptionDetails) console.log('！设状态失败', th, st, JSON.stringify(r.exceptionDetails).slice(0, 200));
      await sleep(320);
      const s = await send('Page.captureScreenshot', {
        format: 'png', captureBeyondViewport: false,
        clip: { x: 0, y: 0, width: 324, height: 760, scale: 1 }
      });
      const f = path.join(OUT, `${th}_st${st}_${stName}.png`);
      fs.writeFileSync(f, Buffer.from(s.data, 'base64'));
      console.log('已存', path.basename(f), fs.statSync(f).size, 'bytes');
    }
  }
  ws.close(); proc.kill(); process.exit(0);
})();
