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
      /* 模拟切后台 / 关页面那条保存通道 */
      try{ _saveDirty=true; flushSave(); o.flushTried=true; }catch(e){ o.flushErr=e.message; }
      o.afterFlush=dump();
      try{
        document.querySelectorAll('[data-dl="know"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="forget"]').forEach(function(b){b.click();});
        document.querySelectorAll('[data-dl="run"]').forEach(function(b){b.click();});
      }catch(e){ o.err=e.message; }
      o.after=dump();
      o.same=o.before===o.after;
      o.stateKey=localStorage.getItem('wordnote_state_v1')?
        String(localStorage.getItem('wordnote_state_v1')).slice(0,60):'(无)';
      res(o);
    },1500);
  });
})();
