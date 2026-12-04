(function(){
  return new Promise(function(res){
    setTimeout(function(){
      var out={};
      try{
        out.panel = !!document.getElementById('dlRoot');
        out.sum0 = (document.getElementById('dlSum')||{}).textContent;
        var nk=document.querySelectorAll('[data-dl="know"]').length;
        var nf=document.querySelectorAll('[data-dl="forget"]').length;
        var nr=document.querySelectorAll('[data-dl="run"]').length;
        out.btns=[nk,nf,nr];
        document.querySelectorAll('[data-dl="know"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="forget"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="run"]').forEach(function(b){b.click();});
        out.sum1=(document.getElementById('dlSum')||{}).textContent;
        var cb=document.querySelector('[data-dl="copy"]'); if(cb) cb.click();
        out.report=(document.getElementById('dlOutTxt')||{}).value||'';
      }catch(e){ out.err=e.message+' @ '+e.stack; }
      res(out);
    }, 1500);
  });
})();
