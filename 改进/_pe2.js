(function(){
  var t=document.getElementById('scrTech'); if(t){ t.style.display='none'; }
  try{ settings.theme='light'; applyTheme(); }catch(e){ return 'ERR theme '+e.message; }
  settings.doneStyle='k';
  mSessOk=31; mSessNg=2; mSessT0=Date.now()-268000;
  renderDeckDone(document.getElementById('deckArea'),33);
  var a=document.getElementById('deckArea');
  var o={
    body:document.body.className,
    bodyBg:getComputedStyle(document.body).backgroundColor,
    deckBg:getComputedStyle(a).backgroundColor,
    deckRect:JSON.stringify(a.getBoundingClientRect()),
    viewHome:getComputedStyle(document.getElementById('view-home')).display,
    nb:null, tech:null, rect:JSON.stringify(document.querySelector('.rsw').getBoundingClientRect())
  };
  var nb=document.querySelector('.notebook'); if(nb) o.nb=getComputedStyle(nb).backgroundColor+' '+JSON.stringify(nb.getBoundingClientRect());
  var tk=document.querySelector('.k-ticket'); if(tk) o.tk=getComputedStyle(tk).backgroundColor+' '+getComputedStyle(tk).borderColor;
  return JSON.stringify(o);
})()
