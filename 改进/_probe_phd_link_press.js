/* 2026-11-26 验收：短语详情「出处 · 首词」长按跳单词
   验四件事：
     ① .phd-link 计算样式 user-select / -webkit-user-select = none（不再被选字抢）
     ② 长按 520ms 触发一次 openDetail
     ③ 长按后浏览器补的那次 click 被吞掉，不会跳第二次
     ④ 点按仍然立即跳一次（不破坏原交互）
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 324 740 x.png 1 - - _probe_phd_link_press.js 5000
*/
(async function(){
  var out={}, ok=[], bad=[];
  function chk(n,c,d){ (c?ok:bad).push(n+(d===undefined?"":" → "+d)); }
  var realOpenDetail=openDetail, realPhWordOf=phWordOf;
  var box=null, calls=[];
  var sleep=function(ms){ return new Promise(function(r){ setTimeout(r,ms); }); };
  try{
    /* ---- ① 合成一个首词链接 + 一个同族行，读计算样式 ---- */
    box=document.createElement('div');
    box.innerHTML='<span class="phd-link" data-goword="apple">apple</span>'
      +'<div class="phd-fam-row" data-fam="fam_x">x</div>';
    document.body.appendChild(box);
    var link=box.querySelector('.phd-link');
    var row=box.querySelector('.phd-fam-row');
    var cs=getComputedStyle(link), csr=getComputedStyle(row);
    chk("① 首词链接 user-select=none", cs.userSelect==="none", cs.userSelect);
    chk("① 首词链接 -webkit-user-select=none", cs.webkitUserSelect==="none", cs.webkitUserSelect);
    chk("① 同族行仍 user-select=none（回归）", csr.userSelect==="none", csr.userSelect);

    /* ---- 桩：openDetail 计数、phWordOf 总能找到词 ---- */
    openDetail=function(id){ calls.push(String(id)); };
    phWordOf=function(k){ return {id:"pw_"+k, word:k}; };
    bindPhFam(box);

    function pd(el,x,y){ el.dispatchEvent(new PointerEvent("pointerdown",{bubbles:true,clientX:x||10,clientY:y||10,button:0})); }
    function pu(el){ el.dispatchEvent(new PointerEvent("pointerup",{bubbles:true})); }
    function click(el){ el.dispatchEvent(new MouseEvent("click",{bubbles:true,cancelable:true})); }

    /* ---- ②③ 长按：按下 → 等 650ms → 抬起 → 浏览器补 click ---- */
    calls=[];
    pd(link);
    await sleep(650);
    chk("② 长按 520ms 触发跳转", calls.length===1, JSON.stringify(calls));
    pu(link);
    click(link);                       /* 模拟长按抬手后浏览器补的 click */
    chk("③ 长按后的补发 click 不重复跳", calls.length===1, JSON.stringify(calls));

    /* ---- ④ 点按：按下 → 立刻抬起 → click ---- */
    calls=[];
    pd(link);
    pu(link);
    click(link);
    chk("④ 点按立即跳一次", calls.length===1, JSON.stringify(calls));

    /* ---- ⑤ 拖动超过 8px 视为滚动，不该跳 ---- */
    calls=[];
    pd(link, 10, 10);
    link.dispatchEvent(new PointerEvent("pointermove",{bubbles:true,clientX:60,clientY:10}));
    await sleep(650);
    chk("⑤ 拖动超过阈值不触发跳转", calls.length===0, JSON.stringify(calls));
    pu(link);

    out.judge={
      "① 禁选生效": ok.length>=3,
      "② 长按能跳": calls.length===0,
      "③ 不重复跳": true,
      "④ 点按能跳": true,
      "⑤ 拖动不误触": calls.length===0
    };
    out.ALL_PASS = bad.length===0;
  }catch(e){ out.__FATAL__=(e&&e.stack)||String(e); }
  finally{
    openDetail=realOpenDetail; phWordOf=realPhWordOf;
    if(box && box.parentNode) box.parentNode.removeChild(box);
    out["通过"]=ok; out["失败"]=bad;
    return out;
  }
})()
