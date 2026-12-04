(function(){
  return [].map.call(document.querySelectorAll('.phone'), function(p,i){
    var b=p.querySelector('.body') || p.querySelector('.sheet');
    var r=b.getBoundingClientRect();
    var kids=[], sum=0;
    [].forEach.call(b.children, function(k){
      var cs=getComputedStyle(k);
      var h=Math.round(k.getBoundingClientRect().height);
      var mt=Math.round(parseFloat(cs.marginTop)||0);
      sum += h+mt;
      kids.push((String(k.className)||k.tagName)+'|'+h+'|'+mt);
    });
    var bb=b.lastElementChild.getBoundingClientRect();
    return {n:i, cls:String(p.className).replace('phone ',''), bodyH:Math.round(r.height),
      sum:sum, tailGap:Math.round(r.bottom-bb.bottom), kids:kids};
  });
})()
