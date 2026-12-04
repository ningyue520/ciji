(function(){
  try{ var sp=document.getElementById("wnSplash"); if(sp) sp.style.display="none"; }catch(e){}
  try{ var tc=document.getElementById("scrTech"); if(tc) tc.style.display="none"; }catch(e){}
  try{ settings.theme="dark"; applyTheme(); }catch(e){ return "theme fail:"+e; }
  var im=document.querySelector("#deckArea .hf-deco img");
  if(!im) return "no img";
  im.src="file:///D:/%E8%BD%AF%E4%BB%B6%E5%AE%9E%E7%8E%B0/%E5%8D%95%E8%AF%8D%E8%AE%B0%E5%BF%86%E8%BD%AF%E4%BB%B6/%E6%94%B9%E8%BF%9B/_deco_new/decoF.webp";
  im.style.opacity="1";
  im.style.filter="brightness(1.02) saturate(.82) contrast(1.04)";
  return "ok "+im.className;
})()
