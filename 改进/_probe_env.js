(function(){
  var o={};
  o.words=typeof words;
  o.findWord=typeof findWord;
  o.knowWord=typeof knowWord;
  o.INTERVALS=typeof INTERVALS;
  o.ready=document.readyState;
  o.scripts=document.scripts.length;
  o.bodyLen=document.body?document.body.innerHTML.length:0;
  o.title=document.title;
  try{ o.ls=Object.keys(localStorage).slice(0,5); }catch(e){ o.ls='ERR'; }
  return o;
})();
