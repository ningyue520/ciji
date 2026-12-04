/* 能量条像素探针（2026-10-29）：量一张"目标样式"截图里格子条的真实几何。
   输出：每行的 y 范围、每格的 x 范围/宽度/平均色、格间距、格高。
   用法：node 改进/_probe_bar.js <图片绝对路径> */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const IMG = process.argv[2];
if (!IMG) { console.error('用法: node _probe_bar.js <图片>'); process.exit(1); }
const PORT = 9421;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const toUrl = p => 'file:///' + p.replace(/\\/g, '/').replace(/^\//, '');

const EXPR = `(function(){
  return new Promise(function(res){
    var img=new Image();
    img.onload=function(){
      var W=img.naturalWidth,H=img.naturalHeight;
      var cv=document.createElement('canvas'); cv.width=W; cv.height=H;
      var cx=cv.getContext('2d',{willReadFrequently:true});
      cx.drawImage(img,0,0);
      var D=cx.getImageData(0,0,W,H).data;
      function px(x,y){var i=((y|0)*W+(x|0))*4;return [D[i],D[i+1],D[i+2]];}
      function lum(p){return 0.2126*p[0]+0.7152*p[1]+0.0722*p[2];}
      function sat(p){var mx=Math.max(p[0],p[1],p[2]),mn=Math.min(p[0],p[1],p[2]);return mx-mn;}

      /* 背景色：取图片最右上一块（远离文字与条带）的中位近似 */
      var bg=px(W-3,3);

      /* 1) 找"右侧条带"的行段 —— 只看 x>36% 的区域，避开左侧文字与圆点。
         判据用「与背景色差」，不能用饱和度：未点亮的暗格饱和度接近 0，
         但和背景仍有 ~60 的亮度差（2026-10-29 第一版踩过，rowMax 只有 61）。 */
      var rows=[];
      var xFrom=Math.floor(W*0.36);
      for(var y=0;y<H;y++){
        var c=0;
        for(var x=xFrom;x<W;x+=2){
          var p=px(x,y);
          if(Math.abs(p[0]-bg[0])+Math.abs(p[1]-bg[1])+Math.abs(p[2]-bg[2])>18)c++;
        }
        rows.push(c);
      }
      var segs=[],cur=null;
      for(var y=0;y<H;y++){
        if(rows[y]>6){ if(!cur)cur={y0:y,y1:y,mx:rows[y]}; else {cur.y1=y;cur.mx=Math.max(cur.mx,rows[y]);} }
        else if(cur){segs.push(cur);cur=null;}
      }
      if(cur)segs.push(cur);
      /* 只保留"够宽"的行段（条带占比大），排除零星噪点 */
      segs=segs.filter(function(s){return s.mx>(W-xFrom)*0.25;});

      var out={W:W,H:H,bg:bg,segs:[],dbg:{rowMax:Math.max.apply(null,rows), segsRaw:segs.length, thr:W*0.13}};
      segs.forEach(function(s){
        var yc=Math.round((s.y0+s.y1)/2);
        /* 2) 沿该行扫描：与背景色差 > 10 视为条带像素 */
        var runs=[],run=null;
        for(var x=0;x<W;x++){
          var p=px(x,yc);
          var d=Math.abs(p[0]-bg[0])+Math.abs(p[1]-bg[1])+Math.abs(p[2]-bg[2]);
          if(d>14){ if(!run)run={x0:x,x1:x,n:1,r:p[0],g:p[1],b:p[2]}; else {run.x1=x;run.n++;run.r+=p[0];run.g+=p[1];run.b+=p[2];} }
          else if(run){runs.push(run);run=null;}
        }
        if(run)runs.push(run);
        /* 太窄的当噪点丢掉 */
        runs=runs.filter(function(r){return r.x1-r.x0>=2;});
        /* 3) 量高度：找最宽的一段，中间竖扫 */
        var widest=runs.slice().sort(function(a,b){return (b.x1-b.x0)-(a.x1-a.x0);})[0];
        var yTop=-1,yBot=-1;
        if(widest){
          var xm=Math.round((widest.x0+widest.x1)/2);
          for(var y=s.y0-8;y<=s.y1+8;y++){
            if(y<0||y>=H)continue;
            var p=px(xm,y);
            var d=Math.abs(p[0]-bg[0])+Math.abs(p[1]-bg[1])+Math.abs(p[2]-bg[2]);
            if(d>14){ if(yTop<0)yTop=y; yBot=y; }
          }
        }
        /* 暗格（最后一格）的真实高度：竖扫它自己的中心列，不含亮格的光晕 */
        var darkH=0, darkTop=-1, darkBot=-1;
        var dk=runs[runs.length-1];
        if(dk && (dk.x1-dk.x0)>=5 && (dk.x1-dk.x0)<=20){
          var xd=Math.round((dk.x0+dk.x1)/2);
          for(var yy=s.y0-10;yy<=s.y1+10;yy++){
            if(yy<0||yy>=H)continue;
            var q=px(xd,yy);
            var dd=Math.abs(q[0]-bg[0])+Math.abs(q[1]-bg[1])+Math.abs(q[2]-bg[2]);
            if(dd>14){ if(darkTop<0)darkTop=yy; darkBot=yy; }
          }
          if(darkTop>=0) darkH=darkBot-darkTop+1;
        }
        out.segs.push({
          y0:s.y0,y1:s.y1,yc:yc,h:(yBot>=0?yBot-yTop+1:0),yTop:yTop,yBot:yBot,
          darkH:darkH, darkTop:darkTop, darkBot:darkBot,
          cells:runs.map(function(r){
            return {x0:r.x0,x1:r.x1,w:r.x1-r.x0+1,
                    rgb:[Math.round(r.r/r.n),Math.round(r.g/r.n),Math.round(r.b/r.n)],
                    lum:Math.round(lum([r.r/r.n,r.g/r.n,r.b/r.n])),
                    sat:Math.round(sat([r.r/r.n,r.g/r.n,r.b/r.n]))};
          })
        });
      });
      res(out);
    };
    img.onerror=function(){res({ok:false});};
    img.src=window.__s;
  });
})()`;

(async () => {
  const udd = path.join(os.tmpdir(), 'edge_bar_' + Date.now());
  const work = path.join(os.tmpdir(), 'barsrc_' + Date.now());
  fs.mkdirSync(work, { recursive: true });
  const local = path.join(work, 'src' + (path.extname(IMG) || '.png'));
  fs.copyFileSync(IMG, local);
  const pageHtml = path.join(work, 'index.html');
  fs.writeFileSync(pageHtml, '<!doctype html><meta charset=utf-8><body></body>');
  const proc = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--allow-file-access-from-files', '--hide-scrollbars', '--user-data-dir=' + udd,
    '--remote-debugging-port=' + PORT, toUrl(pageHtml)], { stdio: 'ignore' });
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
  let seq = 0; const pend = new Map();
  ws.onmessage = ev => {
    const dd = JSON.parse(ev.data);
    if (dd.id && pend.has(dd.id)) {
      const { res, rej } = pend.get(dd.id); pend.delete(dd.id);
      dd.error ? rej(new Error(JSON.stringify(dd.error))) : res(dd.result);
    }
  };
  const send = (m, p) => new Promise((res, rej) => {
    const id = ++seq; pend.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method: m, params: p || {} }));
  });
  await new Promise(r => { ws.onopen = r; });
  await send('Page.enable'); await send('Runtime.enable');
  await send('Runtime.evaluate', { expression: 'window.__s=' + JSON.stringify(toUrl(local)) });
  const r = await send('Runtime.evaluate', { expression: EXPR, awaitPromise: true, returnByValue: true });
  const v = r.result.value;
  if (!v || v.ok === false) { console.error('读图失败', JSON.stringify(v)); proc.kill(); process.exit(1); }

  console.log("图片", v.W + "x" + v.H, " 背景 rgb", JSON.stringify(v.bg)); console.log("dbg", JSON.stringify(v.dbg));
  v.segs.forEach((s, i) => {
    console.log('');
    console.log('=== 行 ' + (i + 1) + '  y=' + s.y0 + '~' + s.y1 + '  亮段高(含晕)=' + s.h + '  暗格高=' + s.darkH + ' (' + s.darkTop + '~' + s.darkBot + ') ===');
    let prevEnd = null;
    s.cells.forEach((c, j) => {
      const gap = prevEnd === null ? '' : ' gap=' + (c.x0 - prevEnd - 1);
      console.log('  #' + String(j + 1).padStart(2, '0') +
        '  x=' + String(c.x0).padStart(4) + '~' + String(c.x1).padStart(4) +
        '  w=' + String(c.w).padStart(3) +
        '  rgb(' + c.rgb.join(',') + ')' + '  lum=' + c.lum + ' sat=' + c.sat + gap);
      prevEnd = c.x1;
    });
    const ws2 = s.cells.map(c => c.w);
    console.log('  格数=' + s.cells.length + '  宽度 min/max=' + Math.min(...ws2) + '/' + Math.max(...ws2));
    if (s.cells.length > 1) {
      const gaps = [];
      for (let k = 1; k < s.cells.length; k++) gaps.push(s.cells[k].x0 - s.cells[k - 1].x1 - 1);
      gaps.sort((a, b) => a - b);
      console.log('  间距中位=' + gaps[Math.floor(gaps.length / 2)]);
      console.log('  条总宽=' + (s.cells[s.cells.length - 1].x1 - s.cells[0].x0 + 1) +
        '  步进=' + ((s.cells[s.cells.length - 1].x0 - s.cells[0].x0) / (s.cells.length - 1)).toFixed(1));
    }
  });
  proc.kill();
  process.exit(0);
})();
