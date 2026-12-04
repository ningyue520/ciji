(function(){
  return [].map.call(document.querySelectorAll('.phone'), function(p,i){
    var b=p.querySelector('.body');
    var kids=[].map.call(b.children,function(k){return k.className+'='+Math.round(k.getBoundingClientRect().height);});
    return {n:i, cls:p.className.replace('phone ',''),
      bodyH:Math.round(b.clientHeight), need:Math.round(b.scrollHeight),
      over:Math.round(b.scrollHeight-b.clientHeight), kids:kids};
  });
})()
