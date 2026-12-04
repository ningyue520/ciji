/* 把首页卡片垫到真机高度（装饰带约 140px），再切浅色，供 A/B 截图对照。
   无头环境里卡片少一行「下一轮复习」，装饰带会被撑到 257px，跟真机不是一回事。 */
(function(){
  settings.theme='light'; applyTheme();
  var d=document.querySelector('.hf-deco'), sp=document.querySelector('.sp2');
  var need=Math.max(0, d.getBoundingClientRect().height-140);
  if(sp && need) sp.style.marginBottom=need+'px';
  return {need:need, decoH:Math.round(d.getBoundingClientRect().height)};
})()
