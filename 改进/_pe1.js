(function(){
  var o={
    body: document.body.className,
    deck: !!document.getElementById('deckArea'),
    tech: null,
    views: []
  };
  var t=document.getElementById('scrTech');
  if(t) o.tech = getComputedStyle(t).display + '/' + getComputedStyle(t).opacity;
  document.querySelectorAll('.view').forEach(function(v){ o.views.push(v.id+':'+getComputedStyle(v).display); });
  o.hasRender = typeof renderDeckDone;
  return JSON.stringify(o);
})()
