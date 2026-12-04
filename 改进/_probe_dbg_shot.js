(function(){
  return new Promise(function(res){
    setTimeout(function(){
      var o={};
      o.panel=!!document.getElementById('dlRoot');
      var r=document.getElementById('dlRoot');
      o.scrollH=r?r.scrollHeight:0;
      o.clientH=r?r.clientHeight:0;
      o.cards=document.querySelectorAll('.dl-card').length;
      // 点前两张卡的「认识/回炉」，看结果行排版
      var ks=document.querySelectorAll('[data-dl="know"]');
      if(ks[4]) ks[4].click();
      var fs=document.querySelectorAll('[data-dl="forget"]');
      if(fs[4]) fs[4].click();
      if(fs[7]) fs[7].click();
      o.res=(document.getElementById('dlRes5')||{}).innerText||'';
      res(o);
    },1500);
  });
})();
