/* 使用说明（文档 90）验收探针：一份内容 / 两个入口 / 首次现场气泡
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 800 _help.png 1 - - _probe_help.js 4200
   检查：
     ① HELP_DATA 分节齐全、必含 9 档 / 凌晨 4 点 / 生词本与收藏 / 清后台
     ② 设置页「怎么用」看全量；顶栏 ? 只看本页；「看全部说明」能跳全量
     ③ ? 首页不挂、有说明的页挂；点击区 >=30px 且不越出顶栏
     ④ 不在开 App 时弹；首次进页贴着元素冒气泡；看过不再弹（换下一条）
     ⑤ 一次会话最多一条；点任意处收起；气泡不越出屏幕、不吃点击
     ⑥ 四主题下弹层文字均可读
   ⚠ 探针里改 location.hash 会异步再触发一次 renderView（hashchange），
     所以每次切页后都 sleep 300ms 等事件平息，气泡子测试才不会被意外消费。
*/
(async function(){
  var o={}, errs=[];
  var sleep=ms=>new Promise(function(r){ setTimeout(r,ms); });
  function clearTips(){
    Object.keys(localStorage).filter(function(k){return k.indexOf('wn_tip_')===0;})
      .forEach(function(k){ localStorage.removeItem(k); });
    hideHelpTip(); _tipShownThisSession=false;
  }
  try{
    if(typeof HELP_DATA==='undefined' && !window.WN_HELP){ o.error='HELP_DATA 没加载'; return o; }
    var H=(typeof HELP_DATA!=='undefined')?HELP_DATA:window.WN_HELP;
    var txt=JSON.stringify(H);
    var total=H.reduce(function(a,s){ return a+s.items.length; },0);
    o.sections=H.map(function(s){ return s.page+':'+s.items.length; });
    o.total=total;
    o.PASS_data = H.length>=8 && window.WN_HELP===H
      && txt.indexOf('凌晨 4')>=0 && txt.indexOf('60 天')>=0
      && txt.indexOf('清后台')>=0 && txt.indexOf('生词本和★收藏')>=0
      && txt.indexOf('长按词书名')>=0 && txt.indexOf('同族短语')>=0;

    /* ① 全量帮助弹层 */
    openHelp(null);
    var mb=document.getElementById('wnModalBody');
    o.allSec=mb.querySelectorAll('.help-sec').length;
    o.allItem=mb.querySelectorAll('.help-item').length;
    o.allHeads=[].slice.call(mb.querySelectorAll('.help-h')).map(function(e){return e.textContent;});
    o.PASS_all = document.getElementById('wnModal').style.display==='block'
      && o.allSec===H.length && o.allItem===total && o.allHeads.length===H.length;
    closeModal();

    /* ② ? 显隐与尺寸：走真实路由，等 hashchange 平息 */
    location.hash='#/home'; await sleep(320); renderView(); await sleep(120);
    var q=document.getElementById('mhHelp');
    o.homeQ=q.style.display;
    location.hash='#/all'; await sleep(320); renderView(); await sleep(120);
    o.allQ=q.style.display;
    var qr=q.getBoundingClientRect(), hr=document.getElementById('mobileHeader').getBoundingClientRect();
    var titleR=document.querySelector('#mobileHeader .mh-title').getBoundingClientRect();
    o.qBox={w:Math.round(qr.width),h:Math.round(qr.height),left:Math.round(qr.left),right:Math.round(qr.right)};
    o.PASS_q = o.homeQ==='none' && o.allQ===''
      && qr.width>=30 && qr.height>=30
      && qr.left>=hr.left && qr.right<=hr.right+1 && qr.left>=titleR.right;

    /* ③ 本页 ? 只看本页 */
    q.click();
    var pb=document.getElementById('wnModalBody');
    o.pageSec=pb.querySelectorAll('.help-sec').length;
    o.pageItem=pb.querySelectorAll('.help-item').length;
    o.PASS_pageOnly = o.pageSec===1 && o.pageItem===H.find(function(s){return s.page==='all';}).items.length
      && pb.querySelectorAll('.help-h').length===0
      && pb.textContent.indexOf('长按词书名')>=0
      && pb.textContent.indexOf('清后台')<0
      && !!pb.querySelector('.help-more');
    pb.querySelector('.help-more').click();
    o.PASS_more = document.getElementById('wnModalBody').querySelectorAll('.help-sec').length===H.length;
    closeModal();

    /* ④ 不在开 App 那次弹（_helpFirstRender 消耗掉且不冒气泡）
         先等 ②③ 真实路由产生的排队气泡全部落地，再清场，免得串进本项断言 */
    await sleep(1400);
    clearTips(); cancelTipPending(); _helpFirstRender=true; currentView='all';
    maybeShowHelpTip('all');
    await sleep(750);
    o.PASS_noLaunchTip = !document.getElementById('wnTip').classList.contains('on')
      && _helpFirstRender===false;

    /* ⑤ 首次进页：贴着词书胶囊冒气泡，且正好压在元素下方 */
    clearTips(); _helpFirstRender=false; currentView='all';
    maybeShowHelpTip('all');
    await sleep(750);
    var tip=document.getElementById('wnTip'), tr2=tip.getBoundingClientRect();
    var anchor=document.querySelector('#bookChips');
    var ar=anchor?anchor.getBoundingClientRect():null;
    o.tipText=tip.textContent;
    o.tipBox={l:Math.round(tr2.left),t:Math.round(tr2.top),w:Math.round(tr2.width),h:Math.round(tr2.height)};
    o.tipPointer=window.getComputedStyle(tip).pointerEvents;
    o.PASS_tip = tip.classList.contains('on') && o.tipText.indexOf('长按词书名')>=0
      && tr2.left>=8 && tr2.right<=window.innerWidth-8 && tr2.top>=48
      && tr2.bottom<=window.innerHeight-6
      && !!ar && (Math.abs((tr2.top+tr2.height)-(ar.top-8))<3 || Math.abs(tr2.top-(ar.bottom+8))<3)
      && o.tipPointer==='none'
      && localStorage.getItem('wn_tip_all_0')==='1';

    /* ⑥ 看过不再弹：同一页下一次改弹该页的下一条 */
    hideHelpTip(); _tipShownThisSession=false; currentView='all';
    if(!document.querySelector('#allList .word-row')){
      document.getElementById('allList').insertAdjacentHTML('afterbegin','<div class="word-row simple" data-id="__probe__">探针占位行</div>');
    }
    maybeShowHelpTip('all');
    await sleep(750);
    o.tip2=document.getElementById('wnTip').textContent;
    o.PASS_seenNoRepeat = o.tip2.indexOf('长按整行')>=0 && o.tip2.indexOf('长按词书名')<0
      && localStorage.getItem('wn_tip_all_1')==='1';

    /* ⑦ 一次会话最多一条 + 点任意处收起（重置已读标记，保证有得弹） */
    clearTips(); _helpFirstRender=false; currentView='all';
    maybeShowHelpTip('all'); await sleep(750);
    var n1=document.getElementById('wnTip').textContent;
    currentView='phd';
    maybeShowHelpTip('phd'); await sleep(600);
    var n2=document.getElementById('wnTip').textContent;
    o.PASS_sessionOnce = n1.length>0 && n1===n2;
    document.body.click();
    o.PASS_dismiss = !document.getElementById('wnTip').classList.contains('on');

    /* ⑧ 四主题下文字可读 */
    var colors={};
    ['light','dark','navy','ice'].forEach(function(t){
      try{ settings.theme=t; applyTheme(); }catch(e){}
      openHelp(null);
      var b=document.querySelector('#wnModal .help-item b');
      colors[t]=b?getComputedStyle(b).color:'';
      closeModal();
    });
    try{ settings.theme='light'; applyTheme(); }catch(e){}
    o.themeColors=colors;
    function lum(c){ var m=String(c).match(/\d+/g); return m?(+m[0]+ +m[1]+ +m[2])/3:0; }
    o.PASS_theme = lum(colors.light)<140 && lum(colors.dark)>150
      && lum(colors.navy)>150 && lum(colors.ice)<140;

    var keys=['PASS_data','PASS_all','PASS_q','PASS_pageOnly','PASS_more',
              'PASS_noLaunchTip','PASS_tip','PASS_seenNoRepeat','PASS_sessionOnce',
              'PASS_dismiss','PASS_theme'];
    o.ALL_PASS=keys.every(function(k){ return o[k]===true; }) && errs.length===0;
    o.failed=keys.filter(function(k){ return o[k]!==true; });

    /* 收尾：截图落在「设置页 + 全量使用说明」 */
    clearTips();
    try{ location.hash='#/settings'; renderView(); }catch(e){}
    openHelp(null);
  }catch(e){ o.error=String(e); o.stack=(e.stack||'').slice(0,500); o.ALL_PASS=false; }
  return o;
})()
