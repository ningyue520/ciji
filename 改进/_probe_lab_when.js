/* v8.39 时间选择区渲染探针：只开弹层、不跑测试，露出「什么时候响」那一块。
   node _shot_eval.js <html> 324 740 lab_when.png 3 - - _probe_lab_when.js 5200 */
(function(){
  window.AndroidBridge={
    labRun:function(m,d){ return JSON.stringify({ok:true,steps:[],verdict:""}); },
    labReview:function(){ return JSON.stringify({ok:false}); },
    labSnapshot:function(){
      return JSON.stringify({notif:true,chanOnce:3,chanDaily:3,exact:true,battery:false,
        calPerm:true,calId:12,calCount:2,sdk:34,brand:"Xiaomi 2211133C",
        pkg:"com.wordnote.mobile",pending:{ones:[],daily:null}});
    },
    labCleanup:function(){ return '{"ok":true}'; },
    copyText:function(){ return true; }
  };
  var MODE=(window.__LAB_MODE__||"abs");
  openLab();
  setTimeout(function(){
    labWhenSet(MODE);
    if(MODE==="abs"){
      /* 填个明显的值，看夹逼和提示对不对 */
      document.getElementById("labAH").value="23";
      document.getElementById("labAM").value="59";
      document.getElementById("labAS").value="30";
      labAbsSync();
    }
  }, 120);
  setTimeout(function(){
    var dump={
      when:LAB.when, rel:LAB.rel, absSec:LAB.absSec,
      relHint:"", absHint:"",
      absDelay:null
    };
    labWhenSet("rel"); dump.relHint=document.getElementById("labWhenHint").textContent;
    labWhenSet("abs"); dump.absHint=document.getElementById("labWhenHint").textContent;
    var o=labAbsDelay(); dump.absDelay={sec:o.sec,cross:o.cross};
    labWhenSet(MODE);
    window.__LAB_DUMP__=dump;
    console.log("LAB_DUMP "+JSON.stringify(dump));
  }, 260);
})();
