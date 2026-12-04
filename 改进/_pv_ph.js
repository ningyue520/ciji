(function(){
  ['scrTech','wnSplash'].forEach(function(id){ var e=document.getElementById(id); if(e) e.style.display='none'; });
  settings.theme='light';
  settings.studyMode='phrase'; try{ applyTheme(); }catch(e){}
  settings.doneStyle='k';
  /* 用假数据源，确保时间轴三行、累计/明日都有值（改 words 会被 applyTheme 的重建冲掉） */
  var now=Date.now(), fake=[];
  var d2=new Date(); d2.setDate(d2.getDate()+1); d2.setHours(7,0,0,0);
  for(var i=0;i<5;i++) fake.push({id:'a'+i, learnedAt:now-900000, nextReviewAt:now+3600000, archived:false});
  for(var j=0;j<27;j++) fake.push({id:'b'+j, learnedAt:now-900000, nextReviewAt:d2.getTime(), archived:false});
  for(var k=0;k<96;k++) fake.push({id:'c'+k, learnedAt:now-86400000*3, nextReviewAt:now+86400000*3, archived:false});
  window.planAllWords=function(){ return fake; };
  /* 造 7 天统计，否则折线/柱子全是 0 */
  try{
    var vals=[7,42,28,34,20,26,33], ks=lastDays(7);
    studyStats.days=studyStats.days||{};
    ks.forEach(function(k,i){ studyStats.days[k]={ok:Math.max(0,vals[i]-2), ng:2, nw:vals[i]}; });
    settings.since=now-86400000*11;
  }catch(e){}

  mSessOk=31; mSessNg=2; mSessT0=Date.now()-268000;
  var a=document.getElementById('deckArea');
  try{ renderDeckDone(a,33); }catch(e){ return 'ERR '+e.message+' @@ '+(e.stack||'').split('\n').slice(0,3).join(' | '); }
  return 'OK '+a.scrollHeight+'/'+a.clientHeight+' rows='+document.querySelectorAll('.rsb-row').length;
})()
