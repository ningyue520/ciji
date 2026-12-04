(function(){
  var t=document.getElementById('scrTech'); if(t){ t.style.display='none'; }
  try{ settings.theme='light'; applyTheme(); }catch(e){}
  renderDeckDone(document.getElementById('deckArea'),33);
  var out=[];
  document.querySelectorAll('*').forEach(function(el){
    var cs=getComputedStyle(el);
    if(cs.display==='none'||cs.visibility==='hidden') return;
    var r=el.getBoundingClientRect();
    if(r.width>=320 && r.height>=600 && (cs.position==='fixed'||cs.position==='absolute')){
      out.push(el.tagName+(el.id?'#'+el.id:'')+(el.className&&typeof el.className==='string'?'.'+el.className.split(' ').slice(0,2).join('.'):'')
        +' z='+cs.zIndex+' bg='+cs.backgroundColor+' op='+cs.opacity+' pos='+cs.position);
    }
  });
  return JSON.stringify(out);
})()
