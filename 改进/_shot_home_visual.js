(function(){
  var D=86400e3, H=3600e3, T=Date.now(), i, n=0;
  function mk(o){
    n++;
    var w={id:"_hv_"+n, bookIds:["cet6"], word:"word"+n, phonetic:"/'wɜːd/",
      meanings:[{pos:"n.",text:"探针词条 "+n}], freq:n, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var arr=[];
  for(i=0;i<3;i++) arr.push(mk({stage:3, learnedAt:T-20*D, lastResultAt:T-5*D, nextReviewAt:T-2*D, okAt:T-5*D}));
  for(i=0;i<10;i++) arr.push(mk({stage:2, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
  words=arr;
  planAllWords=function(){ return words; };
  ensureDailyNew=function(){};
  syncInspSchedule=function(){};
  settings.studyMode="word"; settings.segDenom=null;
  document.querySelectorAll(".view").forEach(function(v){ v.classList.remove("active"); });
  var vh=document.getElementById("view-home")||document.getElementById("view-today");
  if(vh) vh.classList.add("active");
  renderStartPanel();
  return "ok";
})();
