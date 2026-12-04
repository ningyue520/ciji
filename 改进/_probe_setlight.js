/* 只把首页切成浅色主题，供 A/B 截图对照（图片异步加载交给 _shot_eval 的 700ms 等待） */
(function(){
  settings.theme='light';
  applyTheme();
  var im=document.querySelector('.hf-deco img');
  return {theme:document.body.className, src:im?im.getAttribute('src'):null,
          decoH:im?Math.round(im.parentElement.getBoundingClientRect().height):null};
})()
