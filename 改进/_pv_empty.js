(function(){
  ['scrTech','wnSplash'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; });
  settings.theme='light'; settings.doneStyle='k';
  try{ applyTheme(); }catch(e){}
  /* 不造任何数据：模拟刚装、今天背完第一批 */
  window.planAllWords=function(){ return []; };
  mSessOk=33; mSessNg=0; mSessT0=Date.now()-60000;
  var a=document.getElementById('deckArea');
  try{ renderDeckDone(a,33); }catch(e){ return 'ERR '+e.message; }
  return 'OK '+a.scrollHeight+'/'+a.clientHeight+' rows='+document.querySelectorAll('.rsb-row').length;
})()
