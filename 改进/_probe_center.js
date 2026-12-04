/* 截「单义项短释义」的卡片，看居中效果。用法同 _probe_origcard.js，末位可传词名。
   node _shot_eval.js ../下方中文释义版/源码/词记主程序.html 324 740 out.png 3 - - _probe_center.js 2600 */
(function(){
  var TARGET = (window.__TARGET || 'abate');
  try{
    ['wnSplash','scrTech','scrInk'].forEach(function(id){
      var e=document.getElementById(id); if(e){ e.style.display='none'; e.classList.remove('play'); }
    });
    document.body.classList.remove('splash-on');
  }catch(e){}
  try{
    settings.theme = window.__THEME || 'light'; applyTheme();
    currentView='home';
    document.querySelectorAll('.view').forEach(function(v){ v.classList.toggle('active', v.id==='view-home'); });

    var w = words.find(function(x){ return String(x.word).toLowerCase()===TARGET; }) || words[10];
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
      },240);
    },420);
    var ms = (typeof sensesOf==='function') ? sensesOf(w) : [];
    return '词='+w.word+' 义项数='+ms.length+' | '+ms.map(function(x){return (x.pos||'')+x.def;}).join(' ; ');
  }catch(e){ return 'EXC:'+e.message; }
})();
