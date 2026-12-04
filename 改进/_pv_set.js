(function(){
  ['scrTech','wnSplash'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; });
  settings.theme='light'; settings.doneStyle='k';
  try{ applyTheme(); }catch(e){}
  document.querySelectorAll('.view').forEach(function(v){ v.style.display='none'; v.classList.remove('active'); });
  var sv=document.getElementById('view-settings');
  sv.style.display='block'; sv.classList.add('active');
  try{ renderSettings(); }catch(e){ return 'ERR '+e.message; }
  var tb=document.getElementById('tabbar'); if(tb) tb.style.display='none';
  var mh=document.getElementById('mobileHeader'); if(mh) mh.style.display='none';
  /* 展开「学习体验」并定位到那一段 */
  var f=document.getElementById('foldFeel'); if(f) f.open=true;
  var seg=document.getElementById('doneStyleSeg');
  if(seg) seg.scrollIntoView({block:'center'});
  return 'OK seg='+!!seg+' active='+(seg?seg.querySelector('.active')?.textContent:'-');
})()
