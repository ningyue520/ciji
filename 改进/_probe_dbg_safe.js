(function(){
  return new Promise(function(res){
    setTimeout(function(){
      var o={};
      function dump(){
        var a=[];
        try{ for(var i=0;i<localStorage.length;i++){ var k=localStorage.key(i); a.push(k+'='+String(localStorage.getItem(k)).length); } }catch(e){ a=['ERR'+e]; }
        return a.sort().join('|');
      }
      o.before=dump();
      try{
        document.querySelectorAll('[data-dl="know"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="forget"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="run"]').forEach(function(b){b.click();});
      }catch(e){ o.err=e.message; }
      o.after=dump();
      o.same=o.before===o.after;
      o.keys=o.before?o.before.split('|').length:0;
      o.sum=(document.getElementById('dlSum')||{}).textContent;
      res(o);
    },1500);
  });
})();
