(function(){
  var D=86400e3, H=3600e3, T=Date.now(), i, n=0;
  function mk(o){
    n++;
    var w={id:"_v15_"+n, bookIds:["cet6"], word:"word"+n, phonetic:"/'wɜːd/",
      meanings:[{pos:"n.",text:"探针词条 "+n}], freq:n, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var arr=[];
  for(i=0;i<6;i++) arr.push(mk({stage:3, learnedAt:T-20*D, lastResultAt:T-5*D, nextReviewAt:T-2*D, okAt:T-5*D, word:"carry"+(i+1)}));
  for(i=0;i<8;i++) arr.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null, word:"new"+(i+1)}));
  for(i=0;i<3;i++) arr.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D, word:"insp"+(i+1), inspBase:3, inspStep:0, inspFail:0}));
  for(i=0;i<9;i++) arr.push(mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D, word:"seg1"+(i+1)}));
  words=arr;
  planAllWords=function(){ return words; };
  ensureDailyNew=function(){}; syncInspSchedule=function(){};
  settings.studyMode="word";
  settings.theme="light";
  try{ applyTheme(); }catch(e){}
  ["wnSplash","scrInk","scrTech"].forEach(function(id){
    var e=document.getElementById(id); if(e){ e.style.display="none"; e.classList.remove("play"); }
  });
  /* 三行分母故意摆不同：遗留 6（满格）、新词 20（8 剩）、到期 15（3 剩） */
  settings.segDenom={d:String(dayStartOf(Date.now())), carry:6, fresh:20, s1:15};
  document.querySelectorAll(".view").forEach(function(v){ v.classList.remove("active"); });
  var vh=document.getElementById("view-home")||document.getElementById("view-today");
  if(vh) vh.classList.add("active");
  renderStartPanel();
  return "ok";
})();
