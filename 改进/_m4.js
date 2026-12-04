(function(){
  var p=document.querySelectorAll('.phone')[3];
  var sh=p.querySelector('.sheet'), bn=p.querySelector('.banner');
  var cs=getComputedStyle(sh), cb=getComputedStyle(bn);
  return {sheetMarginTop:cs.marginTop, sheetFlex:cs.flex, sheetH:cs.height,
    bannerMB:cb.marginBottom, bannerH:cb.height, bannerPB:cb.paddingBottom,
    phoneH:getComputedStyle(p).height, tabTop:getComputedStyle(p.querySelector('.tabbar')).height};
})()
