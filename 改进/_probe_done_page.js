/* 探针：直接渲染结算页（票根），确认 ① 版式还在 ② 顶栏返回键出现了。
   只改内存，不写存档。末尾返回一段字符串给 _shot_eval 打印。 */
(function(){
  try{
    const area=document.getElementById("deckArea");
    mSessionActive=true;
    mSessionTotal=20;
    mLearned=20;
    mSessOk=17;
    mSessNg=3;
    mSessT0=Date.now()-9*60000;
    renderDeckDone(area, 20);
    updateMobileHeader();
    const hdr=document.getElementById("mobileHeader");
    const back=(document.getElementById("mhBack")||{}).offsetParent;
    return "done="+area.classList.contains("done-mode")
      +" hasBack="+(hdr?hdr.classList.contains("has-back"):"?")
      +" backVisible="+(!!back)
      +" ticket="+!!document.querySelector(".k-ticket");
  }catch(e){ return "ERR "+e.message; }
})()
