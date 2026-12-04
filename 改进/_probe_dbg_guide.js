(function(){
  function g(){ var e=document.getElementById('dlNext'); return e?e.innerText.replace(/\s+/g,' ').trim():''; }
  return new Promise(function(res){
    setTimeout(function(){
      var o={}, steps=[];
      try{
        o.init=g();
        o.hasGo=!!document.querySelector('[data-dl="go"]');

        /* 连点引导条主按钮，记录每一步的提示 */
        var guard=0;
        while(guard++<80){
          var go=document.querySelector('[data-dl="go"],[data-dl="gorun"]');
          if(!go) break;
          var before=g();
          go.click();
          var after=g();
          steps.push({i:guard, before:before.slice(0,40), after:after.slice(0,40), same:(before===after)});
          if(before===after) break;      /* 卡住就是 bug */
        }
        o.clicked=steps.length;
        o.stuck=steps.filter(function(s){return s.same;}).length;
        o.final=g();
        o.sum=(document.getElementById('dlSum')||{}).textContent;
        o.copyBtn=!!document.querySelector('[data-dl="copy"]');
        o.first3=steps.slice(0,3);
        o.last2=steps.slice(-2);
      }catch(e){ o.err=e.message+' @ '+e.stack; }
      res(o);
    },1500);
  });
})();
