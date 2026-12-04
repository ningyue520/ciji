/* 义项口径诊断（2026-10-31）
   用户报：mall 在卡面只显示「n. 林荫路」，详情页却是「n. 林荫路；购物中心」。
   这里核对三处（卡面 / 全部单词列表 / 详情）拿到的是不是同一套义项，
   并顺带量 chip 的 user-select（长按不该弹选字菜单）。

   用法：node 改进/_probe_sense.js [宽] [高] [主题] [out.png] */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const HTML = 'file:///D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html';
const W = parseInt(process.argv[2] || '324', 10);
const H = parseInt(process.argv[3] || '740', 10);
const THEME = process.argv[4] || 'dark';
const OUTP = process.argv[5] || '';
const PORT = 9441;

const sleep = ms => new Promise(r => setTimeout(r, ms));

const SETUP = `
(function(){
  settings.theme=${JSON.stringify(THEME)};
  applyTheme();
  return {theme:settings.theme};
})()`;

const PROBE = `
(function(){
  var o={};
  /* 传 --sweep 时做全库扫描（19,581 词，慢一点但一次看全） */
  window.__SWEEP = ${JSON.stringify(process.argv.includes('--sweep'))};
  o.hasSense = (typeof WN_SENSE!=="undefined");
  o.senseWords = o.hasSense ? Object.keys(WN_SENSE).length : 0;
  var pick=function(id){ return (words||[]).filter(function(x){return String(x.id)===id;})[0]; };
  var names=["mall","like","good","back","away","case","dvd"];
  o.cards={};
  var area=document.getElementById("deckArea");
  names.forEach(function(id){
    var w=pick(id); if(!w) return;
    var el=document.createElement("div");
    el.className="card"; el.style.position="static";
    el.innerHTML=cardHtml(w);
    area.appendChild(el);
    try{
      revealMean(el, w);
      o.cards[id]=[].map.call(el.querySelectorAll(".mean .sense"), function(s){
        return s.textContent.replace(/\\s+/g," ").trim(); });
    }catch(e){ o.cards[id]="ERR "+e.message; }
    el.remove();
  });
  /* 卡面义项条数 vs 详情条数，必须一致 */
  var mall=pick("mall");
  if(mall){
    var el2=document.createElement("div"); el2.className="card"; el2.style.position="static";
    el2.innerHTML=cardHtml(mall);
    area.appendChild(el2); revealMean(el2, mall);
    o.cardN=el2.querySelectorAll(".mean .sense").length;
    el2.remove();
    o.detailN=dtSenses(mall).length;
    o.detailDefs=dtSenses(mall).map(function(x){return (x.pos||"")+" "+x.def;});
    o.listPreview=(function(){
      var d=document.createElement("div");
      d.innerHTML=wordRowHtml(mall,{});
      var p=d.querySelector(".mean-preview");
      return p?p.textContent.replace(/\\s+/g," ").trim():null;
    })();
    o.meaningsRaw=(mall.meanings||[]).map(function(m){return m.pos+" "+m.text;});
  }
  /* 长按选字：chip / seg / 工具行必须是 none */
  var us=function(sel,root){ var e=(root||document).querySelector(sel);
    return e?(getComputedStyle(e).webkitUserSelect||getComputedStyle(e).userSelect):"(缺)"; };
  var probeCard=document.createElement("div"); probeCard.className="card";
  probeCard.innerHTML=cardHtml(pick("mall")||{word:"x",meanings:[],id:"x"});
  document.body.appendChild(probeCard);
  var probeRow=document.createElement("div");
  probeRow.innerHTML=wordRowHtml(pick("mall")||{word:"x",meanings:[],id:"x"}, {});
  document.body.appendChild(probeRow);
  var chip=document.createElement("div"); chip.className="chip"; document.body.appendChild(chip);
  var seg=document.createElement("div"); seg.className="seg";
  seg.innerHTML="<button>x</button>"; document.body.appendChild(seg);
  o.select={chip:us(".chip"), seg:us(".seg button"), tool:us(".tool",probeCard),
            btn2:us(".btn2",probeCard), word:us(".word-en",probeRow),
            meanCell:us(".mean-cell",probeRow)};
  probeCard.remove(); probeRow.remove(); chip.remove(); seg.remove();
  /* 全库扫描：义项口径改完后，有多少词变了、有没有冒出空义项/过长义项 */
  if(window.__SWEEP){
    var st={words:0,changed:0,emptyDef:0,emptyEntries:0,gt4:0,gt6:0,maxN:0,maxWord:"",dup:0};
    var worst=[];
    (words||[]).forEach(function(w){
      st.words++;
      var ms=sensesOf(w);
      var bn=(w.meanings||[]).length;
      if(ms.length!==bn) st.changed++;
      if(ms.length>st.maxN){ st.maxN=ms.length; st.maxWord=w.word; }
      if(ms.length>4) st.gt4++;
      if(ms.length>6) st.gt6++;
      var seen={};
      ms.forEach(function(x){
        if(!String(x.def||"").trim()) st.emptyDef++;
        if(!String(x.pos||"").trim()) st.emptyEntries++;
        var k=posCat(x.pos)+"|"+String(x.def).trim();
        if(seen[k]) st.dup++; seen[k]=1;
      });
      if(ms.length>4 && worst.length<8) worst.push(w.word+":"+ms.length);
    });
    o.sweep=st; o.worst=worst;
    /* 存档不能被义项缓存污染：走一遍全量 JSON，看有没有多出 __sens 之类 */
    var probeW=(words||[])[0]||{};
    o.wordKeys=Object.keys(probeW);
    try{
      var j=JSON.stringify({books:books,settings:settings,handwrite:handwrite,progress:words});
      o.saveMB=+(j.length/1048576).toFixed(2);
      o.saveHasSens=j.indexOf("__sens")>=0;
    }catch(e){ o.saveErr=String(e); }
  }
  /* 跑到「全部单词」页，搜 mall，看列表那三行到底显示了什么（用户截图就是这个页面） */
  try{
    location.hash="#/all"; renderView();
    searchKw="mall"; renderAllWords();
    var inp=document.getElementById("allSearchInput");
    if(inp) inp.value="mall";
    o.searchRows=[].map.call(document.querySelectorAll(".word-row.simple"),function(r){
      var en=r.querySelector(".word-en"), pv=r.querySelector(".mean-preview");
      return {en:en?en.textContent.trim():"", pv:pv?pv.textContent.replace(/\s+/g," ").trim():""};
    }).slice(0,5);
  }catch(e){ o.searchErr=String(e); }
  return o;
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_sense_' + Date.now());
  const proc = spawn(EDGE, [
    '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars',
    '--user-data-dir=' + udd, '--remote-debugging-port=' + PORT,
    '--window-size=' + W + ',900', HTML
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
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 3, mobile: true });
  await sleep(5600);        /* 开屏动画 3.44s，不等它走完量到的是门 */
  const s = await send('Runtime.evaluate', { expression: SETUP, returnByValue: true });
  console.log('启动', JSON.stringify(s.result && s.result.value));
  await sleep(600);
  const r = await send('Runtime.evaluate', { expression: PROBE, returnByValue: true });
  console.log(JSON.stringify(r.result && r.result.value, null, 1));
  if (OUTP) {
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    fs.writeFileSync(OUTP, Buffer.from(shot.data, 'base64'));
    console.log('已保存', OUTP);
  }
  try { ws.close(); } catch (e) {}
  try { proc.kill(); } catch (e) {}
  try { fs.rmSync(udd, { recursive: true, force: true }); } catch (e) {}
  process.exit(0);
})();
