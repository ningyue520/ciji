(function(){
  var p=document.querySelectorAll('.phone')[3];
  var pr=p.getBoundingClientRect();
  function r(sel){var e=p.querySelector(sel);if(!e)return null;var b=e.getBoundingClientRect();
    return {t:Math.round(b.top-pr.top),h:Math.round(b.height),b:Math.round(b.bottom-pr.top)};}
  return {phoneH:Math.round(pr.height), sb:r('.sb'), appbar:r('.appbar'), banner:r('.banner'),
    sheet:r('.sheet'), tabbar:r('.tabbar'), phoneB:Math.round(pr.bottom),
    tabB:Math.round(p.querySelector('.tabbar').getBoundingClientRect().bottom)};
})()
