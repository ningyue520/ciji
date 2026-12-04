/* 截主程序「原版卡片页」，只读内存、不写存档。
   用法：node _shot_eval.js ../下方中文释义版/源码/词记主程序.html 324 740 _dm_app.png 3 - - _probe_origcard.js 2600 */
(function(){
  try{
    ['wnSplash','scrTech','scrInk'].forEach(function(id){
      var e=document.getElementById(id); if(e){ e.style.display='none'; e.classList.remove('play'); }
    });
    document.body.classList.remove('splash-on');
  }catch(e){}
  try{
    settings.theme='dark'; applyTheme();
    currentView='home';
    document.querySelectorAll('.view').forEach(function(v){ v.classList.toggle('active', v.id==='view-home'); });

    var w = words.find(function(x){ return String(x.word).toLowerCase()==='abandon'; }) || words[10];
    w.learnedAt=Date.now()-3600e3; w.stage=0; w.nextReviewAt=null;
    w.okAt=null; w.reviewCount=0; w.archived=false;

    mQueue=[w]; mCursor=0; mSessionTotal=1;
    mServed=new Set([String(w.id)]); mKeyOf=new Map(); mSessionActive=true;
    renderDeck();

    setTimeout(function(){
      var card=document.querySelector('#deckArea .card');
      if(!card) return;
      var m=card.querySelector('.mean');
      if(m && m.querySelector('.mask')) m.click();
      setTimeout(function(){
        var c2=document.querySelector('#deckArea .card');
        if(c2) c2.style.height=(document.getElementById('deckArea').clientHeight-36)+'px';
        /* 顶栏数字对齐 demo，免得对比图里一个 0/1 一个 6/97 分散注意 */
        try{
          document.getElementById('mhLearned').textContent='6';
          document.getElementById('mhDaily').textContent='97';
          document.getElementById('mhPct').textContent='6%';
          var b=document.getElementById('mhBar'); if(b) b.style.width='6%';
        }catch(e){}
      },240);
    },420);
    return 'ok';
  }catch(e){ return 'EXC:'+e.message+'\n'+e.stack; }
})();
