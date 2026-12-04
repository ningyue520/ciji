/* 详情翻面「露出下一张卡」验收探针（2026-11-08，v9.2）
   在首页卡片区造两张叠卡（前卡 + 背后露 6px 的后卡），真跑一次打开/收起详情：
     ① 翻到一半：背后卡必须被藏起来、纸垫必须在、CSS 过渡必须被关掉。
     ② 翻完：遮挡类 / 纸垫 / no-anim / data-flipping 全部清干净，后卡恢复可见，
        详情内容确实挂上了，且没有把整叠卡永久藏掉。
     ③ 收起详情走同一套，收尾一样干净。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 800 x.png 1 - - _probe_flip_stage.js 4500
*/
(async function(){
  var o={}, errs=[];
  var sleep=function(ms){ return new Promise(function(r){setTimeout(r,ms);}); };
  var area=document.getElementById('deckArea');
  var w=(typeof words!=='undefined'&&words.length)?words[0]:null;
  if(!area||!w){ o.error='卡片区或词库没准备好'; return o; }
  area.innerHTML='';
  function mk(id,top,z,pe){
    var c=document.createElement('div');
    c.className='card'; c.dataset.id=String(id);
    c.innerHTML=cardHtml(w);
    c.style.top=top+'px'; c.style.height='460px'; c.style.zIndex=String(z);
    c.style.pointerEvents=pe?'':'none';
    area.appendChild(c); return c;
  }
  var front=mk(w.id,15,12,true), back=mk('__next__',21,11,false);
  function snap(){
    return {
      cls:area.classList.contains('card-flipping'),
      backVis:getComputedStyle(back).visibility,
      plate:!!area.querySelector('.flip-plate'),
      noAnim:front.classList.contains('no-anim'),
      flipping:front.dataset.flipping||'',
      isDetail:front.classList.contains('is-detail'),
      dtc:!!front.querySelector('.dtc'),
      transform:getComputedStyle(front).transform
    };
  }
  o.before=snap();
  try{ openCardDetail(front,w); }catch(e){ errs.push('open:'+e.message); }
  await sleep(110); o.midOpen=snap();
  await sleep(760);  o.afterOpen=snap();
  try{ closeCardDetail(front,w); }catch(e){ errs.push('close:'+e.message); }
  await sleep(110); o.midClose=snap();
  await sleep(760);  o.afterClose=snap();

  function clean(s){ return !s.cls && !s.plate && !s.noAnim && s.flipping==='' && s.backVis==='visible'; }
  o.PASS_openMid = o.midOpen.cls && o.midOpen.backVis==='hidden' && o.midOpen.plate && o.midOpen.noAnim;
  o.PASS_openEnd = clean(o.afterOpen) && o.afterOpen.isDetail && o.afterOpen.dtc;
  o.PASS_closeMid = o.midClose.cls && o.midClose.backVis==='hidden' && o.midClose.plate;
  o.PASS_closeEnd = clean(o.afterClose) && !o.afterClose.isDetail && !o.afterClose.dtc;
  o.ALL_PASS = o.PASS_openMid && o.PASS_openEnd && o.PASS_closeMid && o.PASS_closeEnd && errs.length===0;
  o.errs=errs;
  return o;
})()
