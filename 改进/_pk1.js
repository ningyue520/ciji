(function(){
  ['scrTech','wnSplash'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; });
  try{ settings.theme='light'; applyTheme(); }catch(e){}
  settings.doneStyle='k';
  mSessOk=31; mSessNg=2; mSessT0=Date.now()-268000;
  var a=document.getElementById('deckArea');
  try{ renderDeckDone(a,33); }catch(e){ return 'ERR '+e.message; }
  return 'OK h='+a.scrollHeight+'/'+a.clientHeight;
})()
