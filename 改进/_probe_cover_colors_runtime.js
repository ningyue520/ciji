/* 只采「中文释义配色」的运行时颜色，给改动前 / 改动后两份源码各跑一次做逐值比对。
   跑法：node _shot_eval.js "<html>" 324 760 _x.png 1 - - _probe_cover_colors_runtime.js 4500
   输出 JSON 存成文件后由 _cmp_cover_colors.py 比对。
*/
(function(){
  var o={};
  function rgb(el,prop){ return el ? getComputedStyle(el)[prop||'color'] : '(缺元素)'; }
  function sample(){
    var rows=[].slice.call(document.querySelectorAll('.word-row.simple'));
    var row=rows.filter(function(r){return r.querySelector('.mean-preview .mp-sep');})[0]||rows[0];
    if(!row) return null;
    var pos=row.querySelector('.mean-preview .pos'),
        key=row.querySelector('.mean-preview .key'),
        sep=row.querySelector('.mean-preview .mp-sep'),
        pv =row.querySelector('.mean-preview'),
        fu =row.querySelector('.mean-full'),
        fullPos=row.querySelector('.mean-full .pos'),
        fullKey=row.querySelector('.mean-full .key');
    return {
      pos:rgb(pos), posWeight:rgb(pos,'fontWeight'),
      key:rgb(key), keyWeight:rgb(key,'fontWeight'),
      sep:rgb(sep),
      pv:rgb(pv), pvBg:rgb(pv,'backgroundColor'), pvBd:rgb(pv,'borderTopColor'),
      fu:rgb(fu), fullPos:rgb(fullPos), fullKey:rgb(fullKey),
      // 顺便记录字号/行高/内边距，确认「只改样式」没顺手改排版
      pvFs:rgb(pv,'fontSize'), pvLh:rgb(pv,'lineHeight'), pvPad:rgb(pv,'paddingLeft'),
      fuFs:rgb(fu,'fontSize'), fuLh:rgb(fu,'lineHeight')
    };
  }
  try{
    try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
    try{ location.hash='#/all'; }catch(e){}
    ['light','dark','navy','ice'].forEach(function(th){
      settings.theme=th; applyTheme();
      [0,1,2].forEach(function(st){
        settings.coverMode=st; renderView(); try{ renderAllWords(); }catch(e){}
        // 全盖态释义是隐藏的，computed color 仍可读，但只以展开态为准做主比对
        o[th+'_st'+st]=sample();
      });
    });
    settings.theme='light'; applyTheme(); settings.coverMode=0;
  }catch(e){ o.error=String(e); }
  return o;
})()
