/* 开屏帧率诊断：量「哪一段掉帧」+「主程序占主线程多久」。
   用法：node _diag_fps.js <html> <宽> <高> [theme]
   产出：控制台帧间隔直方图 + 长任务列表
*/
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const TARGET = 'file:///' + path.resolve(process.argv[2]).replace(/\\/g, '/');
const W = parseInt(process.argv[3] || '324', 10);
const H = parseInt(process.argv[4] || '692', 10);
const THEME = process.argv[5] || 'dark';
const PORT = 10000 + Math.floor(Math.random() * 40);
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_fps_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',' + Math.max(H, 400), TARGET
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch('http://127.0.0.1:' + PORT + '/json/list'); list = await r.json();
      if (list.some(t => t.type === 'page')) break; } catch (e) {}
    await sleep(200);
  }
  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) { const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result); }
  };
  const send = (m, p) => new Promise((res, rej) => { const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} })); });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 2, mobile: true });

  const NOAUDIO = (process.env.NOAUDIO === '1') ? '1' : '';
  const KILL = (process.env.KILL || '').replace(/\\/g,'\\\\').replace(/`/g,'\\`').replace(/\$/g,'\\$');
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: `var process_env_kill = ${JSON.stringify(KILL)}; var process_env_noaudio = ${JSON.stringify(NOAUDIO)};` + `

      try{
        if(!sessionStorage.getItem('__fpsSeed')){
          localStorage.setItem('wordnote_state_v1', JSON.stringify({settings:{theme:${JSON.stringify(THEME)}}}));
          sessionStorage.setItem('__fpsSeed','1');
        }
      }catch(e){}
      window.__frames = []; window.__long = []; window.__t0 = performance.now();
      (function loop(){
        window.__frames.push(performance.now() - window.__t0);
        if(performance.now() - window.__t0 < 6000) requestAnimationFrame(loop);
      })();
      try{
        new PerformanceObserver(function(l){
          l.getEntries().forEach(function(e){
            window.__long.push({t: Math.round(e.startTime - window.__t0), d: Math.round(e.duration)});
          });
        }).observe({entryTypes:['longtask']});
      }catch(e){}
      /* 主程序脚本执行时长：包一层，量 DOMContentLoaded 到脚本末尾 */

      /* NOAUDIO=1：把 Web Audio 换成空壳，用来确认「900ms 单帧停顿」是不是它 */
      if (process_env_noaudio) {
        function P(v){ return {value:v, setValueAtTime:function(){}, linearRampToValueAtTime:function(){},
                               exponentialRampToValueAtTime:function(){}, setTargetAtTime:function(){}}; }
        function node(extra){
          var o = {connect:function(){return o;}, disconnect:function(){}, start:function(){}, stop:function(){}};
          for (var k in extra) o[k] = extra[k];
          return o;
        }
        window.AudioContext = function(){
          var self = this;
          this.state='running'; this.currentTime=0; this.sampleRate=44100;
          this.destination = node({});
          this.createGain = function(){ return node({gain:P(1)}); };
          this.createOscillator = function(){ return node({type:'sine', frequency:P(440), detune:P(0)}); };
          this.createBuffer = function(ch,n){ return {getChannelData:function(){return new Float32Array(n||1);}, duration:1}; };
          this.createBufferSource = function(){ return node({buffer:null, playbackRate:P(1), loop:false}); };
          this.createBiquadFilter = function(){ return node({type:'lowpass', frequency:P(1000), Q:P(1), gain:P(1)}); };
          this.createDynamicsCompressor = function(){ return node({threshold:P(0),knee:P(0),ratio:P(1),attack:P(0.01),release:P(0.1)}); };
          this.resume = function(){ return Promise.resolve(); };
          this.suspend = function(){ return Promise.resolve(); };
          this.decodeAudioData = function(){ return Promise.resolve({duration:1, getChannelData:function(){return new Float32Array(1);}}); };
        };
        window.webkitAudioContext = window.AudioContext;
      }
      /* KILL=1 时注入一段 CSS，把可疑的高开销属性全部禁掉，用来做对照实验 */
      if (process_env_kill) {
        var st = document.createElement('style');
        st.textContent = process_env_kill;
        document.addEventListener('DOMContentLoaded', function(){
          (document.head||document.documentElement).appendChild(st);
        });
      }
      window.__marks = [];
      document.addEventListener('DOMContentLoaded', function(){
        window.__marks.push({k:'DCL', t: Math.round(performance.now()-window.__t0)});
      });
      window.addEventListener('load', function(){
        window.__marks.push({k:'load', t: Math.round(performance.now()-window.__t0)});
      });
    `
  });

  await send('Page.navigate', { url: TARGET });
  await sleep(5200);

  const r = await send('Runtime.evaluate', { expression:
    'JSON.stringify({f:window.__frames,l:window.__long,m:window.__marks,n:performance.getEntriesByType("navigation").length?performance.getEntriesByType("navigation")[0].domContentLoadedEventEnd:0})',
    returnByValue: true });
  const d = JSON.parse(r.result.value || '{}');

  const fr = d.f || [];
  console.log('=== 帧统计 ===');
  console.log('总帧数', fr.length, ' 总时长', Math.round(fr[fr.length-1] || 0) + 'ms',
              ' 平均', fr.length ? (fr[fr.length-1]/fr.length).toFixed(1) : '-', 'ms/帧');

  // 按 200ms 分桶，算每桶平均帧间隔
  const BUCKET = 200;
  const buckets = {};
  for (let i = 1; i < fr.length; i++) {
    const gap = fr[i] - fr[i-1];
    const b = Math.floor(fr[i] / BUCKET) * BUCKET;
    if (!buckets[b]) buckets[b] = { n: 0, sum: 0, max: 0 };
    buckets[b].n++; buckets[b].sum += gap;
    if (gap > buckets[b].max) buckets[b].max = gap;
  }
  console.log('\n=== 每 200ms 帧间隔（平均 / 最差） ===');
  Object.keys(buckets).sort((a,b)=>a-b).forEach(k => {
    const v = buckets[k], avg = v.sum / v.n;
    const bar = '#'.repeat(Math.min(50, Math.round(avg / 2)));
    const flag = avg > 34 ? '  <<< 掉帧' : '';
    console.log(String(k).padStart(5) + '-' + String(+k + BUCKET).padStart(5) + 'ms  ' +
      avg.toFixed(1).padStart(6) + 'ms  max ' + String(v.max).padStart(5) + '  ' + bar + flag);
  });

  /* 只看开屏播放窗口内的帧质量（0~4.1s），排除首帧和收尾 */
  const win2 = fr.filter(t => t > 250 && t < 4100);
  const gaps2 = [];
  for (let i = 1; i < win2.length; i++) gaps2.push(win2[i] - win2[i-1]);
  const bad = gaps2.filter(g => g > 20).length;
  const worse = gaps2.filter(g => g > 50).length;
  const sorted = gaps2.slice().sort((a,b)=>a-b);
  const p95 = sorted.length ? sorted[Math.floor(sorted.length * 0.95)] : 0;
  const mean = gaps2.length ? gaps2.reduce((a,b)=>a+b,0)/gaps2.length : 0;
  console.log('\n=== 开屏窗口帧质量（0.25~4.1s，共 ' + gaps2.length + ' 帧间隔） ===');
  console.log('  平均帧间隔 ' + mean.toFixed(2) + 'ms    p95 ' + p95.toFixed(1) + 'ms');
  console.log('  掉帧(>20ms) ' + bad + ' 次  严重(>50ms) ' + worse + ' 次   掉帧率 ' +
              (gaps2.length ? (bad / gaps2.length * 100).toFixed(1) : '-') + '%');

  console.log('\n=== 长任务（>50ms 阻塞主线程） ===');
  (d.l || []).forEach(x => console.log('  @' + String(x.t).padStart(5) + 'ms  持续 ' + x.d + 'ms'));
  if (!(d.l || []).length) console.log('  （无）');

  console.log('\n=== 里程碑 ===');
  (d.m || []).forEach(x => console.log('  ' + x.k.padEnd(6) + ' @' + x.t + 'ms'));

  try { ws.close(); } catch (e) {} try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {} process.exit(0);
})();
