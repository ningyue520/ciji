(function(){
  function txt(e){ return e?e.innerText.replace(/\s+/g,' ').trim():''; }
  return new Promise(function(res){
    setTimeout(function(){
      var o={cards:[],judges:[],batches:[]};
      try{
        var cards=document.querySelectorAll('#dlRoot .dl-card[id^="dlCard"]');
        Array.prototype.forEach.call(cards,function(el){
          var id=el.id.replace('dlCard','');
          var t1=el.querySelector('.dl-t1'), t2=el.querySelector('.dl-t2');
          var kb=el.querySelector('[data-dl="know"]'), fb=el.querySelector('[data-dl="forget"]');
          if(kb) kb.click();
          if(fb) fb.click();
          var res=el.querySelector('.dl-res');
          var rows=res?res.querySelectorAll('.dl-row'):[];
          var out={id:id,title:txt(t1),init:txt(t2),rows:[]};
          Array.prototype.forEach.call(rows,function(r){ out.rows.push(txt(r)); });
          o.cards.push(out);
        });
        var jr=document.querySelectorAll('#dlJudge .dl-jrow');
        Array.prototype.forEach.call(jr,function(r){ o.judges.push(txt(r)); });
        var bs=document.querySelectorAll('#dlRoot .dl-card[id^="dlBc"]');
        Array.prototype.forEach.call(bs,function(el){
          var id=el.id.replace('dlBc','');
          var btn=el.querySelector('[data-dl="run"]');
          if(btn) btn.click();
          o.batches.push({id:id,title:txt(el.querySelector('.dl-t1')),
            desc:txt(el.querySelector('.dl-t2')),
            exp:txt(el.querySelector('.dl-note')),
            got:txt(el.querySelector('.dl-res'))});
        });
        o.sum=txt(document.getElementById('dlSum'));
      }catch(e){ o.err=e.message+' @ '+e.stack; }
      res(o);
    },1500);
  });
})();
