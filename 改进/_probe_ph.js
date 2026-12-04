/* 探针 5：短语模式是否与单词完全同一套分档 / 回炉 */
(function(){
  try{ ['wnSplash','scrTech'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; }); }catch(e){}
  return new Promise(function(res){
    var done=false;
    function finish(o){ if(done) return; done=true; res(JSON.stringify(o)); }
    setTimeout(function(){ finish({err:'超时', 有短语库:(typeof WN_PH!=='undefined')}); }, 20000);
    try{
      ensurePhraseData(function(){
        setTimeout(function(){
          try{
            settings.studyMode='phrase';
            var all=phAllWords();
            if(!all.length){ finish({err:'短语库为空'}); return; }
            var now=Date.now(), t0=todayStart(), D=86400e3;
            var pp=phPP(); for(var k in pp) delete pp[k];
            var o={ 库条数:all.length };
            var a=all[0], b=all[1], c=all[2], d=all[3];
            a.learnedAt=t0+1000; a.stage=0; a.nextReviewAt=t0+1000;
            b.learnedAt=t0-D;    b.stage=0; b.nextReviewAt=t0-D;
            c.learnedAt=t0+1000; c.stage=2; c.nextReviewAt=now-1000; c.lastResultAt=now-D;
            d.learnedAt=t0+1000; d.stage=0; d.nextReviewAt=t0+1000; d.lastResultAt=null;
            o.分档={ 今日新:dueBucket(a,now,t0), 昨天没背完:dueBucket(b,now,t0), 今日到点:dueBucket(c,now,t0) };
            o.三档={ 新:todayPool('new').length, 遗留:todayPool('carry').length, 复习:todayPool('review').length };
            var dk=String(d._row.key);
            forgetWord(d.id);
            o.回炉={ 档位:d.stage, 归来落点:d.lapseStage, 分钟:Math.round((d.nextReviewAt-now)/60000), 写okAt:!!d.okAt };
            o.已落盘=(pp[dk]||{}).lapseStage;
            o.回炉后落档=dueBucket(d,now,t0);
            d.nextReviewAt=now-1000;
            o.一小时后落档=dueBucket(d,now,t0);
            settings.studyMode='word';
            finish(o);
          }catch(e){ finish({err:String((e&&e.stack)||e)}); }
        }, 300);
      });
    }catch(e){ finish({err:'throw '+e}); }
  });
})()
