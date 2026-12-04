/* 生词本口径验收探针（2026-11-09，只收点过回炉的词 / 答对不减 / 与收藏分开）
   真调 forgetWord() / knowWord() / cycleMark()，再真调 renderWrong() 读 DOM：
     ① 回炉次数累加、答对不减；收藏既不写回炉时间也不产生回炉次数
     ② 「回炉次数」按次数降序、右上角显示 ×N 小角标（绝对定位、不挤释义框）；★收藏 / 已归档不混入
     ③ 「最近回炉」按时间倒序、不再有「只看今天」闸门
     ④ 两个 chip 文案、空态文案同步
     ⑤ 「遮盖中文」键与全部单词页共用三态，生词本行跟着盖 / 预览 / 全展开
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 800 _wrongbook.png 1 - - _probe_wrongbook.js 4500
*/
(function(){
  var o={}, errs=[];
  try{
    if(typeof words==='undefined' || !words.length){ o.error='词库没准备好'; return o; }
    var ws=words.filter(function(w){ return w && w.id!=null && !w.archived; }).slice(0,5);
    if(ws.length<5){ o.error='可用词不足 5 个'; return o; }
    var A=ws[0], B=ws[1], C=ws[2], D=ws[3], E=ws[4];
    function clean(w){
      w.lapseTotal=0; w.markAt=0; w.mark=0; w.archived=false;
      w.stage=0; w.inspBase=0; w.inspFail=0; w.lastResultAt=0;
      w.okAt=0; w.lapseStreak=0; w.nextReviewAt=null;
    }
    ws.forEach(clean);
    /* 让每次回炉都走 L0 分支：只验计数，别把检验态的分支牵扯进来 */
    function resetStage(w){ w.stage=0; w.inspBase=0; w.inspFail=0; w.lastResultAt=0; }
    var prevNoRender = (typeof mobileNoRender!=='undefined') ? mobileNoRender : false;
    try{ mobileNoRender=true; }catch(e){}
    function forget(w){ resetStage(w); forgetWord(w.id); }
    forget(A); forget(A); forget(A);          /* A 回炉 3 次 */
    forget(B);                                 /* B 回炉 1 次 */
    forget(C); forget(C);                      /* C 回炉 2 次 */
    resetStage(C); knowWord(C.id);             /* C 答对 1 次 */
    resetStage(C); knowWord(C.id);             /* C 再答对 1 次 */
    cycleMark(D.id); cycleMark(D.id); cycleMark(D.id);  /* D 只收藏（开关点 3 次，最后是收藏） */
    forget(E); E.archived=true;                /* E 回炉过但已熟记归档 */
    try{ mobileNoRender=prevNoRender; }catch(e){}

    o.countA=A.lapseTotal; o.countB=B.lapseTotal; o.countC=C.lapseTotal;
    o.markD=D.mark; o.markAtD=D.markAt; o.markAtA=A.markAt;
    o.PASS_accumulate     = (A.lapseTotal===3 && B.lapseTotal===1);
    o.PASS_okNotDecrease  = (C.lapseTotal===2);
    o.PASS_favNoTime      = (D.mark===1 && (D.markAt||0)===0);
    o.PASS_favNotLapse    = ((D.lapseTotal||0)===0);
    o.PASS_lapseTimeWrote = (A.markAt>0);

    /* 时间错开到 1970 年：既能验「最近回炉」排序，又能验「只看今天」闸门确实没了 */
    A.markAt=1000; B.markAt=3000; C.markAt=2000;
    wrongMode='rank';
    renderWrong();
    var rows1=[].slice.call(document.querySelectorAll('#wrongList .word-row'));
    o.rankIds=rows1.map(function(r){ return r.dataset.id; });
    o.rankBadges=rows1.map(function(r){ var b=r.querySelector('.lapse-count'); return b?b.textContent:''; });
    o.PASS_rankOrder = (rows1.length===3 && o.rankIds[0]===String(A.id) &&
                        o.rankIds[1]===String(C.id) && o.rankIds[2]===String(B.id));
    o.PASS_badge = (o.rankBadges[0]==='×3' && o.rankBadges[1]==='×2' &&
                    o.rankBadges[2]==='×1');
    o.PASS_favExcluded     = o.rankIds.indexOf(String(D.id))<0;
    o.PASS_archivedExcluded= o.rankIds.indexOf(String(E.id))<0;
    var chips=[].slice.call(document.querySelectorAll('#view-wrong [data-wm]'));
    o.chips=chips.map(function(c){ return c.dataset.wm+':'+c.textContent; });
    o.PASS_chips = (o.chips.join('|')==='rank:回炉次数|recent:最近回炉');

    wrongMode='recent';
    renderWrong();
    var rows2=[].slice.call(document.querySelectorAll('#wrongList .word-row'));
    o.recentIds=rows2.map(function(r){ return r.dataset.id; });
    o.PASS_recentOrder = (rows2.length===3 && o.recentIds[0]===String(B.id) &&
                          o.recentIds[1]===String(C.id) && o.recentIds[2]===String(A.id));
    o.PASS_noTodayGate = (rows2.length===3);

    ws.forEach(function(w){ w.lapseTotal=0; });
    wrongMode='rank'; renderWrong();
    var empty=document.querySelector('#wrongList .empty');
    o.emptyText = empty ? empty.textContent.slice(0,90) : '(无空态)';
    o.PASS_empty = !!empty && o.emptyText.indexOf('回炉')>=0 && o.emptyText.indexOf('遗忘标记')<0;

    /* 收尾：把数据摆回去，让探针截图落在「有词」的生词本页，肉眼看角标和遮盖键 */
    A.lapseTotal=3; B.lapseTotal=1; C.lapseTotal=2;
    A.markAt=1000; B.markAt=3000; C.markAt=2000;
    wrongMode='rank';
    try{ location.hash='#/wrong'; renderView(); }catch(e){ renderWrong(); }  /* 把页面真正切到生词本，截图才看得到 */

    /* ⑤ 角标：×N、绝对定位在右上角、不压行尾箭头 */
    var row0=document.querySelector('#wrongList .word-row');
    var b0=row0?row0.querySelector('.lapse-count'):null;
    var cs=b0?getComputedStyle(b0):null;
    var rb=b0?b0.getBoundingClientRect():null, rr=row0?row0.getBoundingClientRect():null;
    var arrow=row0?row0.querySelector('.diff-btn'):null;
    var ra=arrow?arrow.getBoundingClientRect():null;
    o.badgeStyle=cs?{pos:cs.position,right:cs.right,text:b0.textContent}:null;
    o.PASS_badgeCorner = !!cs && cs.position==='absolute' && b0.textContent==='×3'
      && parseFloat(cs.right)>=38 && !!rb && !!ra && rb.right<=ra.left+1
      && !!rr && rb.top<rr.top+14;

    /* ⑥ 遮盖中文键：三态循环、生词本行跟随、与「全部单词」页同一个状态 */
    var cv=document.getElementById('wrongCoverToggle');
    var m0=coverModeNow();
    var states=[];
    for(var i=0;i<3;i++){
      if(cv) cv.click();
      states.push({
        m:coverModeNow(),
        label:cv?cv.textContent:'',
        allLabel:(document.getElementById('coverToggle')||{}).textContent,
        covered:document.querySelectorAll('#wrongList .mean-cell.covered').length,
        full:document.querySelectorAll('#wrongList .mean-cell.show-full').length,
        rows:document.querySelectorAll('#wrongList .word-row').length
      });
    }
    o.coverStates=states;
    o.PASS_coverBtn = !!cv && states.length===3
      && states[0].label===COVER_LABEL[states[0].m]
      && states[2].m===m0
      && states.every(function(s){
           return (s.m===0 ? s.covered===s.rows && s.full===0 :
                   s.m===2 ? s.full===s.rows && s.covered===0 :
                             s.covered===0 && s.full===0)
               && s.allLabel===s.label;
         });
    settings.coverMode=m0; renderWrong();
    try{ var tw=document.getElementById('toastWrap'); if(tw) tw.innerHTML=''; }catch(e){}

    var keys=['PASS_accumulate','PASS_okNotDecrease','PASS_favNoTime','PASS_favNotLapse',
              'PASS_lapseTimeWrote','PASS_rankOrder','PASS_badge','PASS_favExcluded',
              'PASS_archivedExcluded','PASS_chips','PASS_recentOrder','PASS_noTodayGate','PASS_empty',
              'PASS_badgeCorner','PASS_coverBtn'];
    o.ALL_PASS = keys.every(function(k){ return o[k]===true; }) && errs.length===0;
    o.failed = keys.filter(function(k){ return o[k]!==true; });
    o.errs=errs;
  }catch(e){ o.error=String(e); o.stack=(e.stack||'').slice(0,400); o.ALL_PASS=false; }
  return o;
})()
