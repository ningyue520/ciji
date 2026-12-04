(function(){
  var out=[];
  [].forEach.call(document.querySelectorAll('.phone'),function(p,i){
    var r=p.getBoundingClientRect();
    var body=p.querySelector('.body');
    out.push({n:i+1, cls:p.className.replace('phone ',''), top:Math.round(r.top), h:Math.round(r.height),
      w:Math.round(r.width), bodyH:body?Math.round(body.getBoundingClientRect().height):null,
      scroll:body?body.scrollHeight:null,
      over:body?body.scrollHeight-Math.round(body.getBoundingClientRect().height):null});
  });
  return {docH:document.documentElement.scrollHeight, phones:out};
})()
