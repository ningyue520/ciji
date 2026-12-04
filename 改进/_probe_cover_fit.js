/* 「遮盖中文」候选样式自适应量测：一次打开，把 5 个版本 × 6 档屏宽全跑一遍。
   检查：模拟屏宽是否精确、遮盖键是否还在可视区、模式行有没有换行、
   每行的遮盖块有没有超出释义栏、整页有没有横向溢出。
   跑法：cd 改进 && node _shot_eval.js "遮盖样式demo.html#v=a&th=light&w=324&st=0&shot=1" 460 700 _cover_fit.png 1 - - _probe_cover_fit.js 1400
*/
(function(){
  var VS=['now','a','b','c','d'], WS=[280,300,324,360,412,460];
  var out={total:0,bad:[],samples:[]};
  WS.forEach(function(w){
    VS.forEach(function(v){
      window.__demoSet({v:v,w:w,st:0,th:'light'});
      var bad=[];
      var ph=document.querySelector('.phone');
      var pw=ph.getBoundingClientRect().width;
      if(Math.abs(pw-w)>1) bad.push('屏宽 '+pw.toFixed(1)+' 不等于 '+w);
      var bar=document.querySelector('.p-filter');
      var br=bar.getBoundingClientRect();
      var cv=document.querySelector('#cvBtn').getBoundingClientRect();
      if(cv.right>br.right+1) bad.push('遮盖键被挤出可视区 '+cv.right.toFixed(0)+'>'+br.right.toFixed(0));
      var chips=[].slice.call(bar.querySelectorAll('.chip'));
      var ys=chips.map(function(c){return Math.round(c.getBoundingClientRect().top);});
      if(ys.some(function(y){return y!==ys[0];})) bad.push('模式行换行');
      var rows=[].slice.call(document.querySelectorAll('.row'));
      rows.forEach(function(r,i){
        var m=r.querySelector('.m'), mr=m.getBoundingClientRect(), rr=r.getBoundingClientRect();
        if(mr.right>rr.right+1) bad.push('r'+i+' 释义栏越界');
        var vis=[].slice.call(m.querySelectorAll('.cu>span')).filter(function(e){
          return getComputedStyle(e).display!=='none';
        });
        if(vis.length!==1) bad.push('r'+i+' 可见遮盖块='+vis.length);
        vis.forEach(function(e){
          var a=e.getBoundingClientRect();
          if(a.width>mr.width+1) bad.push('r'+i+' '+e.className+' 宽 '+a.width.toFixed(0)+'>'+mr.width.toFixed(0));
          if(a.right>mr.right+1||a.left<mr.left-1) bad.push('r'+i+' '+e.className+' 横向越界');
        });
      });
      if(document.documentElement.scrollWidth>innerWidth+1) bad.push('页面横向溢出');
      if(bad.length) out.bad.push({v:v,w:w,err:bad.slice(0,4)});
      out.total++;
      if(w===324){
        var m0=document.querySelector('.row .m');
        var v0=[].slice.call(m0.querySelectorAll('.cu>span')).filter(function(e){
          return getComputedStyle(e).display!=='none';
        })[0];
        out.samples.push({v:v,meanW:+m0.getBoundingClientRect().width.toFixed(0),
                          coverW:v0?+v0.getBoundingClientRect().width.toFixed(0):0});
      }
    });
  });
  window.__demoSet({v:'a',w:324,st:0,th:'light'});
  out.ALL_PASS=out.bad.length===0;
  return out;
})()
