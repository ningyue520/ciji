(function(){
  var D=86400e3, H=3600e3, T=Date.now(), i, n=0;
  function mk(o){
    n++;
    var w={id:"_v15a_"+n, bookIds:["cet6"], word:"word"+n, phonetic:"/'wɜːd/",
      meanings:[{pos:"n.",text:"探针词条 "+n}], freq:n, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var arr=[];
  for(i=0;i<2;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:0, inspFail:0}));
  for(i=0;i<3;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:1, inspFail:0}));
  for(i=0;i<5;i++) arr.push(mk({stage:0, learnedAt:T-5*D, lastResultAt:T-3*H, nextReviewAt:T-2*H, okAt:T-3*H}));
  for(i=0;i<2;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-30*H, nextReviewAt:T-2*H, okAt:T-30*H, inspBase:3, inspStep:2, inspFail:0}));
  for(i=0;i<4;i++) arr.push(mk({stage:1, learnedAt:T-5*D, lastResultAt:T-30*H, nextReviewAt:T-2*H, okAt:T-30*H}));
  for(i=0;i<6;i++) arr.push(mk({stage:2, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
  for(i=0;i<4;i++) arr.push(mk({stage:4, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
  for(i=0;i<2;i++) arr.push(mk({stage:6, learnedAt:T-20*D, lastResultAt:T-20*D, nextReviewAt:T-2*H, okAt:T-20*D}));
  words=arr;
  planAllWords=function(){ return words; };
  ensureDailyNew=function(){}; syncInspSchedule=function(){};
  settings.studyMode="word"; settings.theme="light";
  try{ applyTheme(); }catch(e){}
  ["wnSplash","scrInk","scrTech"].forEach(function(id){
    var e=document.getElementById(id); if(e){ e.style.display="none"; e.classList.remove("play"); }
  });
  settings.segDenom=null; settings.stage2OpenAt=0;
  document.querySelectorAll(".view").forEach(function(v){ v.classList.remove("active"); });
  var vt=document.getElementById("view-today"); if(vt) vt.classList.add("active");
  todayListKind="review"; todayListMode="all"; todayShowCount=200;
  renderTodayList();
  return "ok";
})();
