(function(){
  var D=86400e3, H=3600e3, T=Date.now(), i, n=0;
  function mk(o){
    n++;
    var w={id:"_vis_"+n, bookIds:["cet6"], word:"word"+n, phonetic:"/'wɜːd/",
      meanings:[{pos:"n.",text:"探针词条 "+n}], freq:n, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var arr=[];
  for(i=0;i<5;i++) arr.push(mk({stage:0, learnedAt:T, lastResultAt:T-H, nextReviewAt:T-H, okAt:T-H, word:"review"+(i+1)}));
  for(i=0;i<6;i++) arr.push(mk({stage:2, learnedAt:T-3*D, lastResultAt:T-3*D, nextReviewAt:T-2*H, okAt:T-3*D, word:"day"+(i+1)}));
  words=arr;
  planAllWords=function(){ return words; };
  settings.studyMode="word";
  settings.segDenom=null;
  document.querySelectorAll(".view").forEach(function(v){ v.classList.remove("active"); });
  var vt=document.getElementById("view-today"); if(vt) vt.classList.add("active");
  todayListKind="review"; todayListMode="all"; todayShowCount=200;
  renderTodayList();
  return "ok";
})();
