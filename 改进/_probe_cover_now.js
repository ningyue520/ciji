/* 现状记录：把「遮盖中文」切到全盖态（coverMode=0），量出那个虚线空框的实际尺寸。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 692 _cover_now.png 1 - - _probe_cover_now.js 4200
   深色版：sed 's/PROBE_LIGHT/PROBE_DARK/' 另存后跑。 */
(function(){
  var o={};
  try{
    try{
      settings.theme = ('PROBE_LIGHT'==='PROBE_DARK') ? 'dark' : 'light';
      applyTheme();
    }catch(e){ o.themeErr=String(e); }
    settings.coverMode=0;
    try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
    try{ location.hash='#/all'; }catch(e){}
    renderView();
    try{ renderAllWords(); }catch(e){}
    try{ syncCoverBtn(document.getElementById('coverToggle')); }catch(e){}
    var rows=[].slice.call(document.querySelectorAll('.word-row.simple')).filter(function(e){return e.offsetParent!==null;});
    o.visibleRows=rows.length;
    var c=rows.length?rows[0].querySelector('.mean-cell'):null;
    if(c){
      var r=c.getBoundingClientRect();
      o.coverBox={w:+r.width.toFixed(1),h:+r.height.toFixed(1)};
      o.covered=c.classList.contains('covered');
    }
    var rowBox=rows.length?rows[0].getBoundingClientRect():null;
    if(rowBox) o.rowBox={w:+rowBox.width.toFixed(1),h:+rowBox.height.toFixed(1)};
    o.mode=coverModeNow();
    o.theme=settings.theme;
  }catch(e){ o.error=String(e); }
  return o;
})()
