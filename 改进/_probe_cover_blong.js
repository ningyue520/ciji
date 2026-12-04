/* B 斜纹遮罩条「加长到跟展开后一样长」的量测。
   检查 4 档屏宽 × 4 主题：遮盖条宽 == 预览框宽 == 完整释义框宽（±1px），
   且遮盖条不越出释义栏、不超过 26px 高、右端眼睛仍在框内。
   跑法：node _shot_eval.js "<绝对>/遮盖样式demo.html#v=b&shot=1" 480 760 _probe_blong.png 1 - - _probe_cover_blong.js 1400
*/
(function(){
  var WS=[280,324,412,460], THS=['light','dark','navy','ice'];
  var out={total:0,bad:[],samples:[]};
  WS.forEach(function(w){
    THS.forEach(function(th){
      window.__demoSet({v:'b',th:th,w:w,st:0});
      var m=document.querySelector('.row .m'), mr=m.getBoundingClientRect();
      var bar=m.querySelector('.cu-b'), br=bar.getBoundingClientRect();
      var eye=bar.querySelector('.eye'), er=eye.getBoundingClientRect();
      var st1=window.__demoSet({st:1});
      var pv=m.querySelector('.pv').getBoundingClientRect();
      var st2=window.__demoSet({st:2});
      var fu=m.querySelector('.fu').getBoundingClientRect();
      var bad=[];
      if(Math.abs(br.width-pv.width)>1) bad.push('遮条'+br.width.toFixed(0)+'≠预览'+pv.width.toFixed(0));
      if(Math.abs(br.width-fu.width)>1) bad.push('遮条'+br.width.toFixed(0)+'≠全文'+fu.width.toFixed(0));
      if(br.left<mr.left-1||br.right>mr.right+1) bad.push('横向越界');
      if(br.height>27) bad.push('高度'+br.height.toFixed(0)+'>26');
      if(er.right>br.right-2) bad.push('眼睛贴边');
      if(st1.st!==1||st2.st!==2) bad.push('三态切换失败');
      if(document.documentElement.scrollWidth>innerWidth+1) bad.push('页面横向溢出');
      if(bad.length) out.bad.push({w:w,th:th,err:bad});
      out.total++;
      if(th==='light') out.samples.push({w:w,bar:+br.width.toFixed(0),
        preview:+pv.width.toFixed(0),full:+fu.width.toFixed(0),barH:+br.height.toFixed(0)});
      window.__demoSet({st:0});
    });
  });
  window.__demoSet({v:'b',th:'light',w:324,st:0});
  out.ALL_PASS=out.bad.length===0;
  return out;
})()
