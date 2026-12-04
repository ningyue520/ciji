(function(){
  var p=document.querySelectorAll('.phone')[0];
  var pa=p.querySelector('.paper');
  var kids=[].map.call(pa.children,function(k){return String(k.className)+'='+Math.round(k.getBoundingClientRect().height);});
  return {client:pa.clientHeight, scroll:pa.scrollHeight, over:pa.scrollHeight-pa.clientHeight, kids:kids};
})()
