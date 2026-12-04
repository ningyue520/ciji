(function(){
  var o={};
  try{
    var c=document.querySelector(".sp2-cells");
    if(!c){ return {err:"没有 .sp2-cells"}; }
    var cs=getComputedStyle(c);
    o.wrapDisplay=cs.display; o.wrapFlex=cs.flex; o.wrapWidth=cs.width;
    var is=c.querySelectorAll("i");
    var i0=is[0];
    var ci=getComputedStyle(i0);
    o.iCount=is.length;
    o.iDisplay=ci.display; o.iFlex=ci.flex; o.iWidth=ci.width; o.iMinW=ci.minWidth;
    o.html=c.outerHTML.slice(0,260);
    /* 手动量前 3 个 */
    o.boxes=[].slice.call(is,0,3).map(function(x){ var r=x.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.width)]; });
  }catch(e){ o.err=String(e); }
  return o;
})();
