(function(){
  var out=[];
  [].forEach.call(document.querySelectorAll('.phone'),function(p,idx){
    var body=p.querySelector('.body');
    var br=body.getBoundingClientRect();
    var tab=p.querySelector('.tabbar');
    var kids=[], maxb=0;
    [].forEach.call(body.querySelectorAll('*'),function(k){
      var r=k.getBoundingClientRect();
      if (r.height>0 && r.bottom-br.top>maxb) maxb=Math.round(r.bottom-br.top);
    });
    [].forEach.call(body.children,function(k){
      var r=k.getBoundingClientRect();
      kids.push(String(k.className).slice(0,20)+' h'+Math.round(r.height)+' '+Math.round(r.top-br.top)+'→'+Math.round(r.bottom-br.top));
    });
    out.push({n:idx+1, cls:p.className.replace('phone ',''), bodyH:Math.round(br.height),
      scroll:body.scrollHeight, over:body.scrollHeight-Math.round(br.height),
      maxChildBottom:maxb, phoneH:Math.round(p.getBoundingClientRect().height), kids:kids});
  });
  return out;
})()
