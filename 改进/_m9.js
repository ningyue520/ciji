(function(){
  var out=[];
  [].forEach.call(document.querySelectorAll('.phone'),function(p,idx){
    var host=p.querySelector('.ticket')||p.querySelector('.paper')||p.querySelector('.sheet');
    if(!host) return;
    var hr=host.getBoundingClientRect();
    var kids=[];
    [].forEach.call(host.querySelectorAll(':scope > *'),function(k){
      var r=k.getBoundingClientRect();
      kids.push(String(k.className).slice(0,16)+' h'+Math.round(r.height)
        +' '+Math.round(r.top-hr.top)+'→'+Math.round(r.bottom-hr.top));
    });
    out.push({n:idx+1,cls:p.className.replace('phone ',''),hostH:Math.round(hr.height),
      inner:host.scrollHeight, kids:kids});
  });
  return out;
})()
