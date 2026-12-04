(function(){
  return new Promise(function(res){
    setTimeout(function(){
      var ks=document.querySelectorAll('[data-dl="know"]');
      var fs=document.querySelectorAll('[data-dl="forget"]');
      if(ks[4]) ks[4].click();
      if(fs[4]) fs[4].click();
      if(fs[9]) fs[9].click();
      var el=document.getElementById('dlRes5');
      if(el&&el.scrollIntoView) el.scrollIntoView({block:'center'});
      var r=document.getElementById('dlRoot');
      res({top:r?r.scrollTop:0, txt:el?el.innerText:''});
    },1500);
  });
})();
