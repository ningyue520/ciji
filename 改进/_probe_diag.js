/* 诊断释义框：溢出判定、箭头位置、块宽。（返回 Promise，让 _shot_eval 等异步结果） */
(function(){
  try{
    ['wnSplash','scrTech','scrInk'].forEach(function(id){
      var e=document.getElementById(id); if(e){ e.style.display='none'; e.classList.remove('play'); }
    });
    document.body.classList.remove('splash-on');
    settings.theme='dark'; applyTheme();
    currentView='home';
    document.querySelectorAll('.view').forEach(function(v){ v.classList.toggle('active', v.id==='view-home'); });
    var w=words.find(function(x){ return String(x.word).toLowerCase()==='turn'; }) || words[10];
    w.learnedAt=Date.now()-3600e3; w.stage=0; w.nextReviewAt=null; w.okAt=null; w.reviewCount=0;
    mQueue=[w]; mCursor=0; mSessionTotal=1; mServed=new Set([String(w.id)]); mKeyOf=new Map(); mSessionActive=true;
    renderDeck();
    return new Promise(function(resolve){
      setTimeout(function(){
        var card=document.querySelector('#deckArea .card'); if(!card) return resolve('no card');
        var m=card.querySelector('.mean'); if(m && m.querySelector('.mask')) m.click();
        setTimeout(function(){
          var m2=document.querySelector('#deckArea .card .mean');
          var more=m2.querySelector('.mean-more'), inn=m2.querySelector('.mean-in');
          var r=m2.getBoundingClientRect(), mr=more?more.getBoundingClientRect():null, ir=inn?inn.getBoundingClientRect():null;
          var cs=more?getComputedStyle(more):null;
          resolve(JSON.stringify({
            cls:m2.className, clientH:m2.clientHeight, scrollH:m2.scrollHeight, scrollTop:m2.scrollTop,
            box:[Math.round(r.top),Math.round(r.bottom)],
            more:mr?{top:Math.round(mr.top),bottom:Math.round(mr.bottom),h:Math.round(mr.height)}:null,
            moreStyle:cs?{display:cs.display,pos:cs.position,bottom:cs.bottom,z:cs.zIndex,op:cs.opacity}:null,
            inn:ir?{top:Math.round(ir.top),bottom:Math.round(ir.bottom),w:Math.round(ir.width),l:Math.round(ir.left)}:null,
            meanW:Math.round(r.width), meanL:Math.round(r.left), senseN:m2.querySelectorAll('.sense').length
          }));
        },700);
      },420);
    });
  }catch(e){ return 'EXC:'+e.message; }
})();
