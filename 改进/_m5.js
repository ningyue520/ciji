(function(){
  var p=document.querySelectorAll('.phone')[3];
  var out=[];
  [].forEach.call(p.children,function(k){
    var b=k.getBoundingClientRect();
    out.push({c:String(k.className),top:Math.round(b.top),bot:Math.round(b.bottom),h:Math.round(b.height)});
  });
  return {phoneTop:Math.round(p.getBoundingClientRect().top),
    phoneBot:Math.round(p.getBoundingClientRect().bottom), kids:out};
})()
