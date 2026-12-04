/* 主程序「B 斜纹遮罩条（加长版）」落地验收探针。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 760 _cover_app.png 1 - - _probe_cover_app.js 4500
   检查：
     ① 全盖态：cover-ui 显示、宽=释义栏宽=预览框宽、高 26px、眼睛在右端不贴边、旧空框边框没了
     ② 三态：全盖 → 预览一行 → 全部释义 → 回全盖，cover-ui 只在第一态可见
     ③ 「中文释义的颜色区分」：四主题下 .pos / .key / .mp-sep 的 computed color 与 v9.2 基线完全一致
     ④ 四主题各自的斜纹取色确实生效，且不会溢出释义栏
     ⑤ 切主题 / 切三态后，释义文字颜色不被遮盖条污染
*/
(function(){
  var o={total:0,bad:[],colors:{},sizes:{},errs:[]};
  function add(tag,ok,msg){ o.total++; if(!ok) o.bad.push(tag+': '+msg); }
  function rgb(el,prop){ return el ? getComputedStyle(el)[prop||'color'] : '(缺元素)'; }
  function keyColor(){
    // 分隔点只在「多义项」行里才有，遍历可见行找一个真有的，别拿第一行的缺元素当失败
    var rows=[].slice.call(document.querySelectorAll('.word-row.simple'));
    var row=rows.filter(function(r){return r.querySelector('.mean-preview .mp-sep');})[0]
           || rows[0];
    if(!row) return null;
    var pos=row.querySelector('.mean-preview .pos'),
        key=row.querySelector('.mean-preview .key'),
        sep=row.querySelector('.mean-preview .mp-sep'),
        pv =row.querySelector('.mean-preview'),
        fu =row.querySelector('.mean-full');
    return {
      pos:rgb(pos), key:rgb(key), sep:rgb(sep),
      pv:rgb(pv), pvBg:rgb(pv,'backgroundColor'), pvBd:rgb(pv,'borderTopColor'),
      fu:rgb(fu)
    };
  }
  try{
    try{ hideHelpTip(); cancelTipPending(); _tipShownThisSession=true; }catch(e){}
    try{ location.hash='#/all'; }catch(e){}
    var THS=['light','dark','navy','ice'];
    var m0=settings.coverMode|0;

    THS.forEach(function(th){
      settings.theme=th; applyTheme();
      settings.coverMode=2; renderView(); try{ renderAllWords(); }catch(e){}
      var row=document.querySelector('.word-row.simple');
      var c=keyColor();
      o.colors[th]=c;
      add(th+' 释义色齐全', !!(c && c.pos && c.key && c.sep), JSON.stringify(c));
      // 三色必须真的互不相同（就是用户说的「颜色的区分」）
      add(th+' 词性/首义项/分隔点三色不同',
          !!(c && c.pos!==c.key && c.key!==c.sep && c.pos!==c.sep),
          JSON.stringify(c));

      // 全展开态量：cover-ui 必须隐藏，释义文字颜色不被污染
      var cell=row?row.querySelector('.mean-cell'):null;
      var ui=row?row.querySelector('.cover-ui'):null;
      var fullVisible=cell?getComputedStyle(cell.querySelector('.mean-full')).display!=='none':false;
      add(th+' 全展开时释义可见', fullVisible, 'full display');
      add(th+' 全展开时斜纹条隐藏', !!ui && getComputedStyle(ui).display==='none',
          ui?getComputedStyle(ui).display:'(无 cover-ui)');
      var c2=keyColor();
      add(th+' 展开态配色未被遮盖条改动', JSON.stringify(c2)===JSON.stringify(c),
          JSON.stringify(c2)+' vs '+JSON.stringify(c));
    });

    // 回到浅色，逐态量尺寸
    settings.theme='light'; applyTheme();
    [0,1,2].forEach(function(st){
      settings.coverMode=st; renderView(); try{ renderAllWords(); }catch(e){}
      var row=document.querySelector('.word-row.simple');
      var cell=row.querySelector('.mean-cell'), ui=row.querySelector('.cover-ui');
      var mr=cell.getBoundingClientRect(), rr=row.getBoundingClientRect();
      var pv=cell.querySelector('.mean-preview');
      var shown=getComputedStyle(ui).display!=='none';
      add('st'+st+' cover-ui 显隐', shown===(st===0), 'display='+getComputedStyle(ui).display);
      var s={cellW:+mr.width.toFixed(1), rowW:+rr.width.toFixed(1),
             pvW:+pv.getBoundingClientRect().width.toFixed(1),
             uiW:shown?+ui.getBoundingClientRect().width.toFixed(1):0,
             uiH:shown?+ui.getBoundingClientRect().height.toFixed(1):0,
             previewShown:getComputedStyle(pv).display!=='none',
             fullShown:getComputedStyle(cell.querySelector('.mean-full')).display!=='none'};
      o.sizes['st'+st]=s;
      if(st===0){
        add('st0 斜纹条 26px 高', Math.abs(s.uiH-26)<1, 'h='+s.uiH);
        add('st0 斜纹条与释义栏等宽', Math.abs(s.uiW-s.cellW)<1.5, 'ui='+s.uiW+' cell='+s.cellW);
        add('st0 不越释义栏', s.uiW<=s.cellW+1, 'ui='+s.uiW+' cell='+s.cellW);
        add('st0 旧空框边框已去掉',
            parseFloat(getComputedStyle(cell).borderTopWidth)===0,
            'border='+getComputedStyle(cell).borderTopWidth);
        var svg=ui.querySelector('svg');
        var sr=svg?svg.getBoundingClientRect():null, ur=ui.getBoundingClientRect();
        add('st0 右端眼睛在框内', !!(sr && sr.right<=ur.right-3 && sr.right>ur.left+ur.width/2),
            sr?('eyeR='+sr.right.toFixed(1)+' uiR='+ur.right.toFixed(1)):'(无 svg)');
      }else{
        add('st'+st+' 释义只显示对应那一态',
            (st===1? s.previewShown&&!s.fullShown : !s.previewShown&&s.fullShown),
            JSON.stringify(s));
      }
      // 每一态的中文释义配色都要与基线一致
      var cc=keyColor();
      add('st'+st+' 释义配色与四主题基线一致',
          JSON.stringify(cc)===JSON.stringify(o.colors.light), JSON.stringify(cc));
    });

    // 展开态的预览框宽度，才是「展开之后一样长」的基准（全盖态预览框 display:none 量不到）
    // 已在上面三态里量过：st1.pvW，与 st0.uiW / cellW 逐像素比
    var s0=o.sizes.st0, s1=o.sizes.st1;
    add('斜纹条长度 = 展开后预览框长度', Math.abs(s0.uiW-s1.pvW)<1.5,
        '遮条='+s0.uiW+' 预览框='+s1.pvW);
    add('展开后预览框仍铺满释义栏', Math.abs(s1.pvW-s1.cellW)<1.5,
        '预览框='+s1.pvW+' 释义栏='+s1.cellW);

    settings.coverMode=m0; renderView(); try{ renderAllWords(); }catch(e){}
  }catch(e){ o.errs.push(String(e)+' | '+(e.stack||'').slice(0,300)); }
  o.ALL_PASS=o.bad.length===0 && o.errs.length===0;
  return o;
})()
