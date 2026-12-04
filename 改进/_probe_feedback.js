/* 点击反馈探针：不截屏，只取数值。三件事各自量出证据，别靠眼睛猜。
   用法：node 改进/_probe_feedback.js
   ① 水滴音：用一个假的 AudioContext 录下 sfxDrop() 真实设置的增益与频率参数，
      报「峰值增益」和「音高是升还是降」—— 旧版是 0.55 + 下降，靠这两个数对比。
   ② 点词变色：详情页标题 / 卡片上的词 / 列表行 三处，各查 tapflash 有没有挂上、
      以及 CSS 解析出来的颜色是不是 --hx-accent。
   ③ 「现在该复习」胶囊：深色主题下取三色，确认不再是写死的粉红。 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const PORT = 9357;

const sleep = ms => new Promise(r => setTimeout(r, ms));

/* ---------- ① 录音（离线渲染真波形） ----------
   不靠听：把 sfxDrop() 挂到 OfflineAudioContext 上渲染 0.3 秒，
   直接从采样点算峰值（响不响）+ 分窗过零率（音高往上还是往下）。 */
const AUDIO = `(async function(){
  var SR=44100, DUR=0.30;
  var ctx=new OfflineAudioContext(1, Math.round(SR*DUR), SR);
  var err=null;
  try{ sfxDrop(ctx); }catch(e){ err=String(e && e.message); }
  var buf;
  try{ buf=await ctx.startRendering(); }
  catch(e){ return {renderErr:String(e && e.message), err:err}; }
  var d=buf.getChannelData(0);
  var peak=0;
  for(var i=0;i<d.length;i++){ var a=Math.abs(d[i]); if(a>peak) peak=a; }
  function freq(t0,t1){
    var i0=Math.max(0,Math.round(t0*SR)), i1=Math.min(d.length-1,Math.round(t1*SR));
    var zc=0;
    for(var i=i0+1;i<=i1;i++){ if(d[i-1]<0 && d[i]>=0) zc++; }
    return Math.round(zc/((i1-i0)/SR));
  }
  function rms(t0,t1){
    var i0=Math.max(0,Math.round(t0*SR)), i1=Math.min(d.length-1,Math.round(t1*SR));
    var s=0; for(var i=i0;i<=i1;i++) s+=d[i]*d[i];
    return Math.sqrt(s/Math.max(1,i1-i0+1));
  }
  return {
    err:err,
    sfxVol:(typeof SFX_VOL!=="undefined"?SFX_VOL:null),
    peak:+peak.toFixed(4),
    peakDb:+(20*Math.log10(peak||1e-9)).toFixed(1),
    f10_40:freq(0.010,0.040),      /* 起手：气泡刚形成 */
    f60_100:freq(0.060,0.100),     /* 中段 */
    rise:(freq(0.060,0.100) > freq(0.010,0.040) ? "升（水滴特征）" : "降（不是水滴）"),
    rmsMain:+rms(0.010,0.150).toFixed(4),
    tailRms:+rms(0.16,0.24).toFixed(5),   /* 0.16s 之后应基本静音 */
    lenMs:Math.round(d.length/SR*1000)
  };
})()`;

/* ---------- ②③ 变色与胶囊 ---------- */
const COLOR = `(function(){
  var out={};
  document.body.classList.remove("theme-light","theme-dark","theme-navy","theme-ice");
  document.body.classList.add("theme-dark");
  out.accentDark=getComputedStyle(document.documentElement).getPropertyValue("--hx-accent").trim();

  /* 详情页：造一个复习已过期的词，打开详情 */
  var w=words[0];
  w.nextReviewAt=Date.now()-3600e3;
  location.hash="#/detail?id="+encodeURIComponent(w.id);
  renderDetail();
  var wrap=document.getElementById("detailWrap")||document.body;
  var tw=wrap.querySelector(".dt2-word");
  out.detail={hasWord:!!tw};
  if(tw){
    var before=getComputedStyle(tw).color;
    tw.click();
    out.detail.flashClass=tw.classList.contains("tapflash");
    out.detail.beforeColor=before;
    /* 探针：把带 tapflash 的同类节点插进同一个容器，直接读目标色
       （点击瞬间还在 260ms 过渡里，读 tw 本身只能读到中间色） */
    var p=document.createElement("span"); p.className="dt2-word tapflash"; p.textContent="x";
    wrap.appendChild(p);
    out.detail.flashColor=getComputedStyle(p).color;
    p.remove();
  }
  /* 该复习胶囊 */
  var chip=wrap.querySelector(".dt2-chip.due");
  out.due={found:!!chip};
  if(chip){
    var cs=getComputedStyle(chip);
    out.due.bg=cs.backgroundColor; out.due.bd=cs.borderTopColor; out.due.fg=cs.color;
  }

  /* 卡片上的词 */
  var cb=document.createElement("div"); cb.className="card-body";
  var cw=document.createElement("div"); cw.className="word"; cw.textContent="probe";
  cb.appendChild(cw); document.body.appendChild(cb);
  flashWord(cw);
  /* 这三条都带 transition:color .26s，加类当帧读到的还是起始色，
     所以另插一个「类已经在身上」的探针节点读目标色 */
  var cw2=document.createElement("div"); cw2.className="word tapflash"; cw2.textContent="p";
  cb.appendChild(cw2);
  out.card={flashClass:cw.classList.contains("tapflash"),
            color:getComputedStyle(cw2).color};
  cb.remove();

  /* 列表行：直接传文字节点 + 传容器两条路径都要认 */
  var d1=document.createElement("div"); d1.className="word-en"; d1.textContent="probe";
  document.body.appendChild(d1); flashWord(d1);
  var d1b=document.createElement("div"); d1b.className="word-en tapflash"; d1b.textContent="p";
  document.body.appendChild(d1b);
  out.rowDirect={flashClass:d1.classList.contains("tapflash"), color:getComputedStyle(d1b).color};
  d1.remove(); d1b.remove();

  var box=document.createElement("div");
  var d2=document.createElement("div"); d2.className="word-en"; d2.textContent="probe";
  box.appendChild(d2); document.body.appendChild(box);
  flashWord(box);   /* 传容器，应能找到里面的 .word-en */
  var d2b=document.createElement("div"); d2b.className="word-en tapflash"; d2b.textContent="p";
  box.appendChild(d2b);
  out.rowViaBox={flashClass:d2.classList.contains("tapflash"), color:getComputedStyle(d2b).color};
  box.remove();

  /* 再确认一次四主题下胶囊三色不重复（浅色/浅蓝也取一下） */
  out.dueByTheme={};
  ["theme-light","theme-dark","theme-navy"].forEach(function(t){
    document.body.classList.remove("theme-light","theme-dark","theme-navy","theme-ice");
    document.body.classList.add(t);
    var c=wrap.querySelector(".dt2-chip.due");
    if(c){ var s=getComputedStyle(c);
      out.dueByTheme[t]=s.backgroundColor+" / "+s.borderTopColor+" / "+s.color; }
  });
  return out;
})()`;

const ROWCLICK = `(function(){
  /* 真点一次列表行，确认事件链上真的会闪（不是只有函数能调） */
  var out={};
  location.hash="#/all"; renderAllWords();
  var cell=document.querySelector(".word-list .word-cell[data-act=speak]");
  out.hasCell=!!cell;
  if(cell){
    cell.click();
    var en=cell.querySelector(".word-en");
    out.flashClass=!!en && en.classList.contains("tapflash");
    out.hash=location.hash;
  }
  return out;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_probe_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--mute-audio',
    '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT,
    '--window-size=360,760',
    HTML
  ], { stdio: 'ignore' });

  let list = null;
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      list = await r.json();
      if (list.some(t => t.type === 'page')) break;
    } catch (e) {}
    await sleep(250);
  }
  if (!list) { console.error('无法连接 CDP'); proc.kill(); process.exit(1); }

  const page = list.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let seq = 0;
  const pend = new Map();
  ws.onmessage = ev => {
    const d = JSON.parse(ev.data);
    if (d.id && pend.has(d.id)) {
      const { res, rej } = pend.get(d.id);
      pend.delete(d.id);
      d.error ? rej(new Error(JSON.stringify(d.error))) : res(d.result);
    }
  };
  const send = (method, params) => new Promise((res, rej) => {
    const id = ++seq;
    pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params: params || {} }));
  });
  const evl = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return { EXCEPTION: r.exceptionDetails.text || String(r.exceptionDetails) };
    return r.result.value;
  };

  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable');
  await send('Runtime.enable');
  await sleep(2200);

  console.log('=== ① 水滴音 ===');
  console.log(JSON.stringify(await evl(AUDIO), null, 1));

  console.log('=== ②③ 变色与胶囊（深色主题）===');
  const col = await evl(COLOR);
  console.log(JSON.stringify(col, null, 1));

  console.log('=== 真点列表行 ===');
  console.log(JSON.stringify(await evl(ROWCLICK), null, 1));

  /* SHOT=路径 顺手截一张详情页（默认深色），看「现在该复习」改色后的实际观感。
     THEME=light/navy 可换主题。 */
  if (process.env.SHOT) {
    await send('Emulation.setDeviceMetricsOverride',
      { width: 360, height: 760, deviceScaleFactor: 2, mobile: true });
    const th = process.env.THEME || 'dark';
    /* ice 是双类选择器（body.theme-light.theme-ice），只加一个类会掉回默认主题 */
    const cls = th === 'ice' ? ['theme-light', 'theme-ice'] : ['theme-' + th];
    await evl(`(function(){
      document.body.classList.remove("theme-light","theme-dark","theme-navy","theme-ice");
      ${cls.map(c => 'document.body.classList.add(' + JSON.stringify(c) + ');').join(' ')}
      var w=words[0]; w.nextReviewAt=Date.now()-3600e3;
      location.hash="#/detail?id="+encodeURIComponent(w.id); renderDetail();
      return 1;
    })()`);
    await sleep(700);
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(process.env.SHOT, Buffer.from(shot.data, 'base64'));
    console.log('已保存', process.env.SHOT, '主题', th);
  }

  ws.close();
  proc.kill();
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
