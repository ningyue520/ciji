/* 探针 6：真实会话冒烟 —— 首页开始 → 认识一张 → 回炉一张，检查进度与队列 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  return new Promise(function(res){
    var out={}, done=false;
    function finish(){ if(done) return; done=true; res(JSON.stringify(out)); }
    setTimeout(finish, 12000);
    try{
      settings.studyMode='word';
      words.forEach(function(w){
        w.learnedAt=null; w.stage=0; w.nextReviewAt=null; w.lastResultAt=null; w.okAt=null;
        w.archived=false; w.lapseStage=0; w.relearnOk=0; w.lapseN=0; w.lapseDay=0; w.reviewCount=0; w.lapseStreak=0;
      });
      var t0=todayStart(), now=Date.now();
      var mk=[words[0],words[1],words[2]];
      mk.forEach(function(w){ w.learnedAt=now; w.stage=0; w.nextReviewAt=now; });
      settings.dailyQuota={d:String(t0),used:3};
      out.首页三档={ 新:todayPool("new").length, 遗留:todayPool("carry").length, 复习:todayPool("review").length };
      startSession();
      out.队列=mQueue.length;
      out.有卡片=document.querySelectorAll('#deckArea .card').length;
      var card1=document.querySelector('#deckArea .card');
      out.第一张=card1?String(card1.dataset.id):null;
      if(!card1){ out.err="没有渲染出卡片"; finish(); return; }
      var id1=String(card1.dataset.id);
      var btnNext=card1.querySelector('[data-act="next"]');
      out.有认识键=!!btnNext;
      if(btnNext) btnNext.click();
      setTimeout(function(){
        var w1=findWord(id1);
        out.认识后={
          档位:w1.stage, 六十分钟后:Math.round((w1.nextReviewAt-Date.now())/60000),
          写了okAt:!!w1.okAt, 剩余队列:mQueue.length, 已学计数:mLearned
        };
        var card2=document.querySelector('#deckArea .card:not(.fly-out)');
        if(!card2){ out.第二步="没有第二张卡"; finish(); return; }
        var id2=String(card2.dataset.id);
        var btnForget=card2.querySelector('[data-act="forget"]');
        out.有回炉键=!!btnForget;
        if(btnForget) btnForget.click();
        setTimeout(function(){
          var w2=findWord(id2);
          out.回炉后={
            档位:w2.stage, 归来落点:w2.lapseStage, 几分钟后:Math.round((w2.nextReviewAt-Date.now())/60000),
            写了okAt:!!w2.okAt, 剩余队列:mQueue.length, 已学计数:mLearned
          };
          out.剩余三档={ 新:todayPool("new").length, 遗留:todayPool("carry").length, 复习:todayPool("review").length };
          finish();
        }, 1100);
      }, 1100);
    }catch(e){ out.err=String((e&&e.stack)||e); finish(); }
  });
})()
