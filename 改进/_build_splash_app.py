# -*- coding: utf-8 -*-
"""把 改进/开屏动画demo.html 的开屏动画正式接入 App 主程序（源码/词记主程序.html）。

与 _build_splash.py（只产试验页）不同，这里是「真正进包」：
  · 注入后源码/词记主程序.html 即变为「带开屏的正式版」，_sync_assets.py 同步、_repack.py 签名。
  · 去掉 demo 的 home-mock（假首页，App 自己有）、tapStart 轻触层、以及会破坏 App 布局的 body{} 规则。
  · 采样音效包（window.SFX_DEMO，你挑的真实录音 #1163/#200/#2709）内联进主程序，保证离线可用。
  · 整套注入 JS 包进 IIFE，杜绝和主程序全局名冲突（qs/ac/play/show/MASTER/SAMP 等）。
  · 首启才播（localStorage 标记），自动播放 + 轻触跳过；非首启瞬间隐藏防闪。

用法：
  python 改进/_build_splash_app.py                 # 用自带干净备份 _app_clean.html 作基底
  python 改进/_build_splash_app.py --base <干净html> # 指定干净基底（改了 demo 后重注入用）
  --check   只校验当前源码是否已注入、能否抽出干净基底，不写文件
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEMO = os.path.join(HERE, '开屏动画demo.html')
PACK = os.path.join(HERE, '音效素材', 'demo_pack.js')
CLEAN_DEFAULT = os.path.join(HERE, '_app_clean.html')
APP  = os.path.join(ROOT, '下方中文释义版', '源码', '词记主程序.html')
OUT  = APP

MARK = 'WN_SPLASH_INTEGRATED'   # 注入标记：防止重复注入


def cut(src, a, b):
    i = src.index(a) + len(a)
    j = src.index(b, i)
    return src[i:j]


def build(base_path):
    demo = io.open(DEMO, encoding='utf-8').read()
    base = io.open(base_path, encoding='utf-8').read()

    # ---- 三段抽取（与 _build_splash.py 同口径） ----
    css = cut(demo, '/*#A#*/', '/*#MOCK_START#*/') + cut(demo, '/*#MOCK_END#*/', '/*#B#*/')
    html = cut(demo, '<!--#H#-->', '<!--#/H#-->')
    js = cut(demo, '//#J#', '//#/J#')

    # ---- HTML：去掉 home-mock 假首页 + tapStart 轻触层，id 改名 ----
    _i = html.index('<!--#MH#-->'); _j = html.index('<!--#/MH#-->') + len('<!--#/MH#-->')
    html = html[:_i] + html[_j:]
    # tapStart 轻触层是三层嵌套的 div。原来用非贪婪的 [\s\S]*?</div> 删，只会删到
    # 第一个 </div>（.ring 那个），把后面两行
    #     <b>轻 触 屏 幕</b><small>开启声音 · 播放开屏动画</small>
    # 留在 body 上成了裸文本 —— 手机上每次打开首页，最顶上多一行黑字，还把整页下推 21px
    # （2026-10-29 用户两次截图指出）。改成按 <div>/</div> 括号配对，删完整块。
    _k = html.find('<div class="tapstart"')
    if _k < 0:
        raise SystemExit('demo HTML 里找不到 tapstart 层，分区可能变了')
    _d, _p, _guard = 1, _k + 4, 0
    while _d:
        _guard += 1
        if _guard > 200:
            raise SystemExit('tapstart 层括号配对失败（超过 200 轮）')
        _open = html.find('<div', _p)
        _close = html.find('</div>', _p)
        if _close < 0:
            raise SystemExit('tapstart 层结构异常：找不到闭合 </div>')
        if _open != -1 and _open < _close:
            _d += 1
            _p = _open + 4
        else:
            _d -= 1
            _p = _close + 6
    html = html[:_k] + html[_p:]
    html = html.replace('id="stage"', 'id="wnSplash"')
    # demo 的竹门是 `<section class="screen ink on">` —— 那个 on 是演示页「默认显示竹门」用的。
    # 进 App 后会出大问题：这层 HTML 紧跟 <body> 就解析出来了（实测 21ms），
    # 而主脚本要跑到 336ms 才执行完 applyTheme()，GLUE 更晚。
    # 于是 21~336ms 之间屏幕上摊着**静止的米色竹门首帧**，深色主题用户看到的就是
    # 「先明亮版、过一会儿才变机甲版、中间卡住」（2026-10-29 用户报）。
    # 去掉 on：首帧只露 #wnSplash 的底色（下一段解析期脚本按主题选深/浅）。
    if 'class="screen ink on"' not in html:
        raise SystemExit('demo HTML 里 scrInk 不再带 on，分区可能变了')
    html = html.replace('class="screen ink on"', 'class="screen ink"', 1)

    # ---- CSS：id 改名；删掉会覆盖 App body 布局的规则 ----
    css = css.replace('#stage', '#wnSplash')
    css = re.sub(
        r'html,body\{height:100%;\}\s*body\{[^}]*\}\s*'
        r'/\* 桌面端留白，手机端铺满 \*/\s*'
        r'@media \(max-width:520px\)\{\s*body\{[^}]*\}\s*\}\s*', '', css, flags=re.S)

    # ---- JS：id 改名（其余全局名靠 IIFE 隔离，不改） ----
    js = js.replace("qs('#stage')", "qs('#wnSplash')")
    # show() 内部有 `setTimeout(() => play(which), 60)`，是给 demo 按钮切门用的。
    # GLUE 里再手动 play() 一次就会「播 → 60ms 后被 clearTimers + remove('play') 重放」，
    # 动画从头闪一下（用户说的「中间卡顿」有一半是这个）。加个开关由 GLUE 接管。
    if 'setTimeout(() => play(which), 60);' not in js:
        raise SystemExit('demo JS 里 show() 的自动 play 语句变了，需要同步改这里')
    js = js.replace('setTimeout(() => play(which), 60);',
                    'if(!window.__wnSplashManual) setTimeout(() => play(which), 60);')

    # ---- 采样包内联（window.SFX_DEMO，你挑的真实录音） ----
    pack = io.open(PACK, encoding='utf-8').read().strip()
    if 'window.SFX_DEMO' not in pack:
        raise SystemExit('demo_pack.js 内容异常：找不到 window.SFX_DEMO')

    # ---- 覆盖层样式：#wnSplash 固定全屏、不透明深色底（首启瞬间盖住首页防闪）、z-index 9000 ----
    OVERRIDE = r'''
/* ================================================================
   开屏层（正式接入 App）：固定全屏覆盖，盖住首页，播放完淡出移除
   ================================================================ */
#wnSplash{
  position:fixed;left:0;top:0;right:0;bottom:0;width:100%;height:100%;
  border-radius:0;box-shadow:none;background:#14161A;
  z-index:9000;overflow:hidden;pointer-events:none;
  /* ★ 2026-10-29 渲染隔离（用户报「开屏后半程卡顿」）
     contain:strict = layout/paint/style/size 全部隔离：
       开屏内部再怎么动，都不会触发主页面（1MB HTML、几千个节点）的样式重算和重排，
       也不会把主页面的绘制结果带着一起重画。
     will-change:opacity 让它自成一个合成层，淡出只改 alpha，不重绘内容。 */
  contain:strict;
  will-change:opacity;
  -webkit-contain:strict;
}
/* 别给 .screen 透明底：挡住 App 的是 .screen 各自底色（竹纸 / 机甲深空）。
   #wnSplash 底色只在「.screen 还没 .on」那一帧兜底，避免透出首页。 */
'''

    # ---- 注入的 GLUE（首启逻辑，在 IIFE 内，可调用 show/play） ----
    GLUE = r'''
    /* ============================================================
       开屏逻辑（正式接入）
       ============================================================ */
    /* 播放时机由这里接管：show() 内部那句 setTimeout(play,60) 是给 demo 按钮用的，
       不关掉就会「立刻 play → 60ms 后 clearTimers + 重放」，动画从头闪一下。 */
    window.__wnSplashManual = true;

    var SPLASH = document.getElementById('wnSplash');
    var THEME_KEY = 'wordnote_state_v1';   /* = 主程序的 LS_STATE */

    /* 主题判定**不读 body.classList**：
       applyTheme() 在主脚本 init() 里（第 11014 行），要等 8000 行脚本跑完；
       而开屏 HTML 在 21ms 就解析出来了。两者间隔实测 ~300ms，
       等 class 就得多等 300ms 白屏，不等就会「深色主题却先放竹门」（2026-10-29 用户报）。
       settings 就存在 localStorage 里，解析期就能读，默认值本来就是 dark。 */
    function themeMode(){
      try{
        var raw = localStorage.getItem(THEME_KEY) || '';
        var m = raw.match(/"theme"\s*:\s*"([a-z]+)"/);
        if(m && m[1]) return m[1];
      }catch(e){}
      return 'dark';
    }
    function variant(){
      var t = themeMode();
      return (t === 'dark' || t === 'navy') ? 'tech' : 'ink';
    }
    function done(){
      if(!SPLASH || SPLASH.__wnDone) return;
      SPLASH.__wnDone = true;
      SPLASH.style.pointerEvents = 'none';
      SPLASH.style.transition = 'opacity .25s linear';
      SPLASH.style.opacity = '0';
      setTimeout(function(){
        SPLASH.style.display = 'none';
        /* ★ 2026-10-29：display:none 之后必须把 .play / .faded 摘掉。
           不摘的话，那几十条 infinite 动画（灯带、雷达、指示灯、呼吸）在逻辑上还在跑，
           只要哪天又 display 回来就会一起复活；而且部分浏览器在 display:none 期间
           仍保留合成层状态，白占显存。摘掉 class 是「真正停机」。 */
        try{
          var i, ss = SPLASH.querySelectorAll('.play,.faded');
          for(i = 0; i < ss.length; i++){
            ss[i].classList.remove('play');
            ss[i].classList.remove('faded');
          }
          SPLASH.classList.remove('play');
          SPLASH.classList.remove('faded');
        }catch(e){}
      }, 280);
    }
    window.__wnSplashDone = done;
    /* 提前解码采样：别等时间轴跑到 1.2s 才解，否则回退合成音 */
    try { loadSamples(); } catch(e){}

    function start(){
      if(!SPLASH) return;
      var v = variant();
      SPLASH.style.background = (v === 'tech' ? '#14161A' : '#F3EADA');
      SPLASH.style.display = '';
      SPLASH.style.pointerEvents = 'auto';
      try { show(v); play(v); } catch(e){ done(); }
    }

    /* 立刻起播，**不等 DOMContentLoaded**：
       本脚本在 </body> 前，跑到这里 body 里的开屏元素已全部解析完，主脚本也已执行完
       （含 applyTheme）。而 DOMContentLoaded 还要再等一轮，实测晚 300ms 以上 ——
       以前就是这 300ms 里摊着静止的竹门首帧（现在已去掉那个 on 类）。
       每次冷启动都播：WebView 只在冷启动时重新加载页面，切后台回前台不重载，
       所以「无条件播」天然等于「每次冷启动播一次、同一次会话内不重播」。
       旧版存 localStorage.wn_splash_v 做永久标记，装上只播第一次，已被用户否掉。 */
    start();

    /* 轻触跳过：也给 Web Audio 一个 resume 手势（极端情况下自动播放被拦） */
    if(SPLASH){
      SPLASH.addEventListener('pointerdown', function once(){
        SPLASH.removeEventListener('pointerdown', once);
        done();
      });
    }
'''

    # ---- 组装：整段注入 JS 包进 IIFE（demo JS + 采样 + GLUE） ----
    injected_js = (
        '(function(){\n'
        '/* 采样音效包（内联，离线可用，来源 Mixkit Free License） */\n'
        + pack + '\n'
        + js + '\n'
        + GLUE + '\n'
        '})();\n'
    )

    # ---- 注入到 App 源码 ----
    if '</head>' not in base:
        raise SystemExit('找不到 </head>')
    head = '<style id="wnSplashCSS">\n' + css + OVERRIDE + '</style>\n</head>'
    app = base.replace('</head>', head, 1)

    m = re.search(r'<body[^>]*>', app)
    if not m:
        raise SystemExit('找不到 <body>')
    # 开屏 HTML 一解析出来（~21ms）到主脚本跑完（~336ms）之间，屏幕上只有 #wnSplash 的底色。
    # 底下默认写死 #14161A，浅色主题用户会先黑 300ms 再变米色 —— 用这段解析期内联脚本
    # 当场按 localStorage 里的主题把底色定好，是浅色就先米色。
    theme_inline = (
        '<script>try{'
        'var _m=(localStorage.getItem("wordnote_state_v1")||"").match(/"theme"\\s*:\\s*"([a-z]+)"/);'
        'var _t=_m&&_m[1];'
        'var _s=document.getElementById("wnSplash");'
        'if(_s)_s.style.background=(_t==="light"||_t==="ice")?"#F3EADA":"#14161A";'
        '}catch(e){}</script>\n'
    )
    # 不再注入「非首启瞬间隐藏」那段内联脚本：现在每次冷启动都要播，
    # 而且老用户机器上 localStorage 里还留着 wn_splash_v=1，那段脚本会直接把开屏藏掉。
    #
    # ⚠ 注入位置：紧跟开屏 HTML（body 最前），**不是 </body> 前**。
    # 开屏元素一解析完就能起播（实测 18ms），而主脚本要 340ms 才跑完 ——
    # 放在末尾的话这 340ms 屏幕上只有一块纯底色，用户感知是「点了图标半天没反应」。
    # 代价是主内容晚 300ms 出现，但那时已经被开屏整屏盖住，看不见。
    app = (app[:m.end()] + '\n<!-- 开屏动画层（自动注入，' + MARK + '） -->\n'
           + html + theme_inline
           + '<script>\n/* ' + MARK + ' */\n' + injected_js + '</script>\n'
           + app[m.end():])

    if MARK not in app:
        raise SystemExit('注入标记丢失')
    return app


def main():
    args = sys.argv[1:]
    check = '--check' in args
    base = CLEAN_DEFAULT
    if '--base' in args:
        i = args.index('--base')
        base = args[i + 1]
    if not os.path.exists(base):
        raise SystemExit('干净基底不存在：' + base)

    if check:
        cur = io.open(APP, encoding='utf-8').read() if os.path.exists(APP) else ''
        print('当前源码是否已注入：', MARK in cur)
        print('干净基底可读：', os.path.exists(base), os.path.getsize(base), '字节')
        return

    # 检查的必须是「基底」，不是输出文件。原来这里查 APP，导致源码一旦注入过，
    # 哪怕显式给了 --base 干净基底也会被拒（2026-10-29 踩到，白跑两次）。
    if MARK in io.open(base, encoding='utf-8').read():
        raise SystemExit('基底 ' + base + ' 已经注入过（含 ' + MARK + '），'
                         '请换一份干净基底再跑。')

    app = build(base)
    # newline='' 必须写：读进来时 universal newline 已把 \r\n 归一成 \n，
    # 写出若用默认模式，Windows 会把每个 \n 再转回 \r\n，源码体积凭空多出「行数」个字节，
    # 跟 assets 里的 LF 版对不上（校验能过，但会让人每次 diff 都以为整文件改了）。
    io.open(OUT, 'w', encoding='utf-8', newline='').write(app)
    print('built:', OUT)
    print('total %.1f KB (原干净 %.1f KB)' % (
        len(app.encode('utf-8')) / 1024, os.path.getsize(base) / 1024))
    print('采样包内联：', 'window.SFX_DEMO' in app)
    print('已加注入标记：', MARK)


if __name__ == '__main__':
    main()
