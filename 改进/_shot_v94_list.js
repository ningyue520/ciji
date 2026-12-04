/* 单词列表（全部释义态）的橙字密度检查：v9.4 一个词性最多标 3 个义项，
   要看预览行有没有因此被截断、有没有糊成一片。
   跑法：node 改进/_shot_eval.js <html> 324 740 _shot_list.png 1 - - 改进/_shot_v94_list.js 6000 */
(async () => {
  const R={}, wait=ms=>new Promise(r=>setTimeout(r,ms));
  try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
  saveData=function(){}; toast=function(){};
  settings.theme="light"; settings.coverMode=2;   /* 全部释义 */
  try{ applyTheme(); }catch(e){}
  words.forEach(w=>{ w.archived=false; });
  location.hash="#/all";
  await wait(1200);
  const list=document.getElementById("allList");
  if(list){
    /* 直接铺一批多义词，别依赖常考排序前几名 */
    const picks=["to","in","that","course","state","point","value","figure","term","share"];
    const arr=picks.map(x=>words.find(w=>w.word===x)).filter(Boolean);
    list.innerHTML=arr.map(w=>wordRowHtml(w,{})).join("");
    await wait(300);
    const rows=[...list.querySelectorAll(".word-row")];
    R.行数=rows.length;
    R.每行=rows.map((r,i)=>({
      词:arr[i]&&arr[i].word,
      橙字:[...r.querySelectorAll(".mean-preview .key")].map(k=>k.textContent),
      预览高:Math.round(r.querySelector(".mean-preview").getBoundingClientRect().height),
      预览文:r.querySelector(".mean-preview").textContent
    }));
    /* 预览行有没有被裁（scrollWidth 超 clientWidth 说明横向截断） */
    R.横向截断=rows.filter(r=>{ const p=r.querySelector(".mean-preview"); return p && p.scrollWidth>p.clientWidth+2; }).length;
    list.scrollIntoView({block:"start"});
    await wait(300);
  }else R.找不到列表=true;
  await wait(200);
  return R;
})();
