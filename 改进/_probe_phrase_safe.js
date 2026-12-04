(function(){
  var o={}, real=settings.studyMode;
  try{
    settings.studyMode="phrase";
    try{ renderStartPanel(); o.home="ok"; }catch(e){ o.home="EXC "+e; }
    try{
      todayListKind="review"; todayListMode="all";
      renderTodayList();
      o.list="ok";
      o.groups=document.querySelectorAll(".seg-group").length;
      o.modeWrap=(document.getElementById("todayModeWrap")||{}).style.display;
    }catch(e){ o.list="EXC "+e; }
  }finally{
    settings.studyMode=real;
  }
  return o;
})();
