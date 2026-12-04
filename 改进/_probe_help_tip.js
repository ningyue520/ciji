/* 现场气泡视觉验收：切到「全部单词」，清掉已读标记，真走一次首次进页流程，
   让气泡停在屏幕上给截图看位置 / 大小 / 是否遮住词库胶囊。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 800 _help_tip.png 1 - - _probe_help_tip.js 4200
*/
(async function(){
  var o={};
  var sleep=ms=>new Promise(function(r){ setTimeout(r,ms); });
  try{
    location.hash='#/home'; await sleep(350);
    Object.keys(localStorage).filter(function(k){return k.indexOf('wn_tip_')===0;})
      .forEach(function(k){ localStorage.removeItem(k); });
    hideHelpTip(); cancelTipPending();
    _helpFirstRender=false; _tipShownThisSession=false;
    location.hash='#/all'; renderView(); await sleep(800);
    var t=document.getElementById('wnTip'), r=t.getBoundingClientRect();
    o.text=t.textContent;
    o.visible=t.classList.contains('on');
    o.box={l:Math.round(r.left),t:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)};
    o.anchor=(function(){var a=document.querySelector('#bookChips');if(!a)return null;var b=a.getBoundingClientRect();return {t:Math.round(b.top),b:Math.round(b.bottom)};})();
    o.side=(o.anchor && o.box.t+o.box.h<=o.anchor.t) ? 'above' : 'below';
    o.PASS=o.visible && o.text.indexOf('长按词书名')>=0 && o.anchor && o.side==='above'
      && Math.abs((o.box.t+o.box.h)-(o.anchor.t-8))<3;
  }catch(e){ o.error=String(e); o.PASS=false; }
  return o;
})()
