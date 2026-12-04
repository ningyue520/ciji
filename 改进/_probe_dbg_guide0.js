(function(){
  return new Promise(function(res){
    setTimeout(function(){
      var e=document.getElementById('dlNext');
      var cur=document.querySelector('.dl-card.dl-cur');
      res({txt:e?e.innerText.replace(/\s+/g,' '):'', cur:cur?cur.id:'(无)', hasGo:!!document.querySelector('[data-dl="go"]')});
    },1500);
  });
})();
