(function(){
  function R(e){var r=e.getBoundingClientRect();return {h:Math.round(r.height),t:Math.round(r.top),b:Math.round(r.bottom)};}
  var sp2=document.querySelector('.sp2'), cs=getComputedStyle(sp2);
  var kids=[].slice.call(sp2.children).map(function(e){
    var c=getComputedStyle(e); return {c:(e.className||'')+'', h:R(e).h, mt:c.marginTop, mb:c.marginBottom, pt:c.paddingTop, pb:c.paddingBottom, fs:c.fontSize, lh:c.lineHeight};
  });
  var foot=document.querySelector('.home-foot');
  var fk=[].slice.call(foot.children).map(function(e){
    var c=getComputedStyle(e); return {c:(e.className||'')+'', h:R(e).h, mt:c.marginTop, mb:c.marginBottom, fs:c.fontSize};
  });
  return JSON.stringify({vh:innerHeight, sp2:{h:R(sp2).h, pt:cs.paddingTop, pb:cs.paddingBottom, mt:cs.marginTop, mb:cs.marginBottom}, kids:kids, foot:fk, decoH:R(document.querySelector('.hf-deco')).h, tabsTop:R(document.querySelector('#tabbar')).t}, null, 0);
})()
