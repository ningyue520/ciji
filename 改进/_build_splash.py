# -*- coding: utf-8 -*-
"""把 改进/开屏动画demo.html 里的开屏动画注入真机主程序，生成一个能看见
   「开屏 → 真实首页」衔接的试验页。

   产出：下方中文释义版/源码/开屏试验.html
   （必须和主程序同目录：它要加载 wordnote_books.js / deco_*.webp 这些相对资源）

   用法：改完 demo 后跑一次 python 改进/_build_splash.py
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEMO = os.path.join(HERE, '开屏动画demo.html')
APP  = os.path.join(ROOT, '下方中文释义版', '源码', '词记主程序.html')
OUT  = os.path.join(ROOT, '下方中文释义版', '源码', '开屏试验.html')


def cut(src, a, b):
    i = src.index(a) + len(a)
    j = src.index(b, i)
    return src[i:j]


demo = io.open(DEMO, encoding='utf-8').read()

css = cut(demo, '/*#A#*/', '/*#MOCK_START#*/') + cut(demo, '/*#MOCK_END#*/', '/*#B#*/')
html = cut(demo, '<!--#H#-->', '<!--#/H#-->')
# 首页模拟层只服务 demo（它和真首页并排放没意义），注入 App 时整段去掉
_i = html.index('<!--#MH#-->'); _j = html.index('<!--#/MH#-->') + len('<!--#/MH#-->')
html = html[:_i] + html[_j:]
js = cut(demo, '//#J#', '//#/J#')

# id=stage 改名，免得跟以后主程序里的同名节点打架
css = css.replace('#stage', '#wnsp')
html = html.replace('id="stage"', 'id="wnsp"')
js = js.replace("qs('#stage')", "qs('#wnsp')")

OVERRIDE = r'''
/* ================================================================
   注入到 App 时的覆盖层样式（只对试验页生效，不影响 demo）
   ================================================================ */
#wnsp{
  position:fixed;left:0;top:0;width:100%;height:100%;
  border-radius:0;box-shadow:none;background:transparent;
  z-index:9000;overflow:hidden;
}
/* ⚠ 别给 .screen 加透明底：挡住 App 的是 #scrInk / #scrTech 各自的底色，
   .screen 一透明，门缝里就直接漏出首页的卡片（2026-10-28 踩过）。 */
/* 试验开关：不属于 App，压得很低，避开底部标签栏 */
.wnsp-testbar{
  position:fixed;right:6px;bottom:74px;z-index:99999;
  display:flex;flex-direction:column;gap:4px;
  transition:opacity .3s ease;
}
/* 开屏结束后只留一个小圆点，别挡住首页的装饰图；点它再展开 */
.wnsp-testbar.min{opacity:0;pointer-events:none;}
.wnsp-dot{
  position:fixed;right:6px;bottom:74px;z-index:99998;
  width:22px;height:22px;border-radius:50%;
  border:1px solid rgba(150,150,160,.30);background:rgba(24,26,32,.35);
  color:rgba(240,240,240,.55);font-size:11px;line-height:20px;text-align:center;
  font-family:inherit;
}
.wnsp-testbar button{
  appearance:none;border:1px solid rgba(150,150,160,.35);
  background:rgba(24,26,32,.55);color:#EDE7DB;
  font-size:10px;padding:5px 9px;border-radius:11px;
  font-family:inherit;opacity:.55;backdrop-filter:blur(6px);
}
.wnsp-testbar button:active{background:#2F7FD1;}
'''

GLUE = r'''

/* ================================================================
   试验页专用：把开屏动画接到「真实首页」上（不进正式包）
   ================================================================ */
(function(){
  var SPLASH = document.getElementById('wnsp');

  /* ① 造一份像样的学习记录：只在「一条进度都没有」时造，造过一次就不再碰。
        目的不是假数据好看，而是要看到「有三档待办 + 能量条 + 七天数据」时首页真实的高度，
        这正是之前贴图被压扁的那个状态。 */
  function seedHome(){
    try{
      if(typeof words === 'undefined' || !words || !words.length) return;
      /* ⚠ 别用「有没有 learnedAt」判断是否造过：init 里 ensureDailyNew 已经把今天那批
         新词标成 learnedAt 了，那样判断永远会提前 return（第一版就踩了这个坑）。 */
      var done = false;
      try{ done = !!localStorage.getItem('wn_demo_seed_v1'); }catch(e){}
      if(done) return;
      try{ localStorage.setItem('wn_demo_seed_v1', '1'); }catch(e){}
      var now = Date.now(), t0 = todayStart(), D = 86400000;
      var pool = words.filter(function(w){ return w && w.word && !w.archived && !w.learnedAt; });
      var p = 0;
      function take(n, patch){
        for(var k = 0; k < n && p < pool.length; k++, p++) Object.assign(pool[p], patch);
      }
      take(14, {learnedAt: t0 - D,       nextReviewAt: now - 3600000, stage: 1, reviewCount: 2, lastResultAt: t0 - D + 60000});
      take(19, {learnedAt: t0 - 6 * D,   nextReviewAt: now - 7200000, stage: 3, reviewCount: 6, lastResultAt: t0 - D});
      studyStats.days = studyStats.days || {};
      var hist = [58, 64, 71, 49, 82, 66, 54];
      for(var d = 0; d < 7; d++){
        var dt = new Date(); dt.setHours(0, 0, 0, 0); dt.setDate(dt.getDate() - (6 - d));
        var ok = Math.round(hist[d] * 0.82);
        studyStats.days[dayKey(dt.getTime())] = {ok: ok, ng: hist[d] - ok, nw: 0};
      }
      settings.theme = 'light';
      applyTheme();
      renderHome();
    }catch(e){}
  }

  /* ② 主题 → 门型：明亮/浅蓝用竹门，全暗/深蓝用机甲 */
  function variant(){
    return document.body.classList.contains('theme-dark') ? 'tech' : 'ink';
  }
  function playNow(){ try{ show(variant()); }catch(e){} }

  /* ③ 动画收尾：.faded 已经把画面对到首页了，这里把整层撤掉，别挡触摸 */
  window.__wnSplashDone = function(){
    setTimeout(function(){
      if(!SPLASH) return;
      SPLASH.style.transition = 'opacity .18s linear';
      SPLASH.style.opacity = '0';
      setTimeout(function(){ SPLASH.style.display = 'none'; }, 200);
    }, 200);
  };

  /* ④ 轻触开始：浏览器不点一下不放声音（进 App 由原生壳播放，不需要这一层） */
  var tap = document.getElementById('tapStart');
  if(tap){
    tap.addEventListener('click', function(){
      tap.classList.add('gone');
      try{ ac(); }catch(e){}
      setTimeout(playNow, 120);
    });
  }

  /* ⑤ 试验开关 */
  var bar = document.createElement('div');
  bar.className = 'wnsp-testbar';
  bar.innerHTML = '<button data-t="ink">竹门</button><button data-t="tech">机甲</button><button data-t="re">重播</button>';
  document.body.appendChild(bar);
  var dot = document.createElement('button');
  dot.className = 'wnsp-dot'; dot.textContent = '⚙';
  document.body.appendChild(dot);
  /* 看首页时说"这就进入首页了"，所以开关自动收起，只留一个小圆点 */
  setTimeout(function(){ bar.classList.add('min'); }, 2600);
  dot.addEventListener('click', function(){ bar.classList.remove('min'); setTimeout(function(){ bar.classList.add('min'); }, 6000); });
  bar.addEventListener('click', function(e){
    var b = e.target.closest('button'); if(!b) return;
    var t = b.getAttribute('data-t');
    if(SPLASH){ SPLASH.style.display = ''; SPLASH.style.opacity = ''; }
    bar.classList.remove('min');
    if(t === 're'){ playNow(); return; }
    settings.theme = (t === 'tech') ? 'dark' : 'light';
    applyTheme();
    playNow();
  });

  seedHome();
})();
'''

app = io.open(APP, encoding='utf-8').read()

head = '<style id="wnSplashCSS">\n' + css + OVERRIDE + '</style>\n</head>'
if '</head>' not in app:
    sys.exit('找不到 </head>')
app = app.replace('</head>', head, 1)

m = re.search(r'<body[^>]*>', app)
app = app[:m.end()] + '\n<!-- 开屏动画层（试验用，正式接入时改成壳内的启动页） -->\n' + html + app[m.end():]

# ⚠ 主程序里有个"导出为独立 HTML"的功能，JS 字符串里带着 </body></head></style> 这些标签。
# 用 replace 会命中字符串里那个，把脚本注进字符串里 —— 必须从尾部找真的结束标签。
_k = app.rindex('</body>')
app = app[:_k] + '<script>\n' + js + GLUE + '\n</script>\n' + app[_k:]

io.open(OUT, 'w', encoding='utf-8').write(app)
print('built:', OUT)
print('css %d / html %d / js %d bytes' % (len(css), len(html), len(js)))
print('total %.1f KB' % (len(app.encode('utf-8')) / 1024))
