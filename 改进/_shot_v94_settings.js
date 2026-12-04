/* 设置页「每日选词顺序」三档版式检查（324 宽会不会挤/换行）
   跑法：node 改进/_shot_eval.js <html> 324 740 _shot_settings.png 1 - - 改进/_shot_v94_settings.js 5000 */
(async () => {
  const R={};
  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData=function(){}; toast=function(){};
  settings.theme="light"; settings.order="hard"; try{ applyTheme(); }catch(e){}
  location.hash="#/settings";
  await new Promise(r=>setTimeout(r,700));
  try{ renderSettings(); }catch(e){ R.err=String(e); }
  await new Promise(r=>setTimeout(r,300));
  const row=document.getElementById("rowOrderSeg");
  if(row){
    const sc=document.querySelector("#view-settings")||document.scrollingElement;
    row.scrollIntoView({block:"center"});
    const seg=row.querySelector("#orderSeg");
    const btns=[...seg.querySelectorAll("button")];
    R.按钮=btns.map(b=>b.textContent+(b.classList.contains("active")?"(选中)":""));
    R.行宽=Math.round(row.getBoundingClientRect().width);
    R.段宽=Math.round(seg.getBoundingClientRect().width);
    R.按钮宽=btns.map(b=>Math.round(b.getBoundingClientRect().width));
    R.换行=btns.some((b,i)=>i>0 && Math.abs(b.getBoundingClientRect().top-btns[0].getBoundingClientRect().top)>2);
  }else R.找不到行=true;
  await new Promise(r=>setTimeout(r,300));
  return R;
})();
