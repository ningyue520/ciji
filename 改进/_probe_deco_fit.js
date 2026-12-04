/* 首页底部装饰贴图 · 多视口自适应验收探针（2026-11-08，v9.2）
   两个主题各量一次：
     ① 图片不能被「盒子高度」放大（旧写法 cover 取较大缩放比，左右会裁掉亭子/花枝）：
        渲染宽高比必须等于原图比例，且渲染宽度必须等于盒子宽度。
     ② 缩放只跟屏宽走：img 渲染宽 / 盒子宽 恒为 1，高度按原图比例推算。
     ③ 首页仍然锁死一屏，不出现滚动。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" <W> <H> out.png 1 - - _probe_deco_fit.js 4500
*/
(async function(){
  var o={viewport:{w:innerWidth,h:innerHeight}};
  async function measure(theme){
    settings.theme=theme; applyTheme();
    var d=document.querySelector('.hf-deco'), im=d&&d.querySelector('img');
    if(im){ for(var i=0;i<40 && (!im.complete || !im.naturalWidth);i++) await new Promise(function(r){setTimeout(r,50);}); }
    await new Promise(function(r){setTimeout(r,80);});
    var r={theme:theme};
    if(!d||!im){ r.error='没找到装饰图'; return r; }
    var db=d.getBoundingClientRect();
    r.deco={w:+db.width.toFixed(1),h:+db.height.toFixed(1)};
    r.img={w:im.offsetWidth,h:im.offsetHeight,natW:im.naturalWidth,natH:im.naturalHeight,
           src:im.getAttribute('src'),cls:im.className,objectFit:getComputedStyle(im).objectFit};
    r.renderRatio=+(im.offsetWidth/im.offsetHeight).toFixed(4);
    r.natRatio=+(im.naturalWidth/im.naturalHeight).toFixed(4);
    r.widthFill=+(im.offsetWidth/db.width).toFixed(4);
    r.scaleX=+(im.offsetWidth/im.naturalWidth).toFixed(4);
    r.PASS_noZoom=Math.abs(r.renderRatio-r.natRatio)<0.02 && Math.abs(r.widthFill-1)<0.01;
    r.PASS_widthDriven=Math.abs(im.offsetHeight-im.offsetWidth*im.naturalHeight/im.naturalWidth)<2;
    return r;
  }
  o.light=await measure('light');
  o.dark=await measure('dark');
  /* 还原成用户截图里的浅色，方便截图对照 */
  settings.theme='light'; applyTheme();
  var area=document.getElementById('deckArea');
  o.area=area?{clientH:area.clientHeight,scrollH:area.scrollHeight}:null;
  o.PASS_noScroll=!area || area.scrollHeight<=area.clientHeight+2;
  o.ALL_PASS=o.light.PASS_noZoom&&o.light.PASS_widthDriven&&o.dark.PASS_noZoom&&o.dark.PASS_widthDriven&&o.PASS_noScroll;
  return o;
})()
