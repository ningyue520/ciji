(function(){
  var ink=document.getElementById('scrInk');
  var lf=ink.querySelector('.leaf.l'), rf=ink.querySelector('.leaf.r');
  var sv=document.querySelectorAll('.doorSvg');
  return JSON.stringify({
    play:ink.className,
    cur:(window.cur||'?'),
    leafL:getComputedStyle(lf).transform,
    leafO:getComputedStyle(lf).opacity,
    svgKids:sv.length?sv[0].childNodes.length:0,
    svgWH:sv.length?[sv[0].getBoundingClientRect().width, sv[0].getBoundingClientRect().height]:null,
    front:getComputedStyle(ink.querySelector('.leaf.l .face.front')).transform,
    anims:document.getAnimations().length,
    doorAnim:document.getAnimations().filter(function(a){return (a.animationName||'')==='openInL';}).length
  });
})()
