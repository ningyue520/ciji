# 38 开屏动画正式接入 App — 交接文档

> 交付物：`下方中文释义版/最新APK/词记_v8.22_20261029-1101_34d891d.apk`（168,117,685 字节，md5 `169e95123be79a8686c1e0473107bd5f`）
> 源码 HEAD：`34d891d`（内层仓库）

## 一句话

迭代了 8 版、一直躺在 `改进/开屏动画demo.html` 里的开屏动画，现在**真的进了 App**——首启自动播，浅色看竹门、深色看机甲门，声音是真实录音（不是合成兜底），非首启不播、不闪、可轻触跳过。

## 为什么这次能纯 assets 改动（不重跑 gradle）

关键前提早就满足了：`MainActivity.java:675` 已有

```java
s.setMediaPlaybackRequiresUserGesture(false);
```

没有这行，WebView 在无用户手势时会静默丢弃 `AudioContext.resume()`，开屏会「有画面没声音」。既然它在，本轮 **Java / res 一行没动**，只换 assets，所以直接拿 10-27 23:48 编的 `app-prod-release-unsigned.apk` 当基底 repack，省掉一次全量 gradle（那也是 10 分钟起）。

**判断口径**（以后照抄）：只改 assets → repack 旧 unsigned 包；碰 `.java` 或 `res/`（含图标）→ 必须当场 `gradle assembleProdRelease` 出新 unsigned 再当基底。

## 和试验页的三个实质差别

### 1. 采样包必须内联，不能 `<script src>`
试验页里是 `<script src="音效素材/demo_pack.js">`。这在本地双击打开时能跑，但**打包后这个文件不在 assets 里**，于是 `window.SFX_DEMO` 是 `undefined`，音效代码走 `if (SFX_DEMO)` 的 else 分支 → **静音退化回合成音**，而且不报错，听感上「能响」，很容易误判成已经用了真实录音。

集成脚本改成把 344KB base64 直接拼进 `virtualScript`：

```python
pack = io.open(os.path.join(HERE, '音效素材', 'demo_pack.js'), encoding='utf-8').read()
# → (function(){ /*采样包*/ <pack> ; <js> ; <glue> })();
```

`file://` 下没有网络请求、没有 CORS、离线可播 #1163 / #200 / #2709。

### 2. 注入的三段都要能被识别、不能重复注入
| 段 | 位置 | 标记 |
|---|---|---|
| CSS | `<style id="wnSplashCSS">` 插在真实 `</head>` 前 | `/*#A#*/.../*#B#*/` 原始分区 |
| HTML | `<div id="wnSplash">` 紧跟 `<body>` | `<!--#H#-->...<!--#/H#-->` |
| JS | `<script>` 插在真实 `</body>` 前 | `//#J#...//#/J#` |

`_build_splash_app.py` 里 `MARK = 'WN_SPLASH_INTEGRATED'`，两头各写一次，开头检查到就 `SystemExit`，逼你用 `--base` 从干净基底重来。干净基底备份：`改进/_app_clean.html`（集成前 1,036,534 字节，唯一副本，**别删**）。

### 3. `<body>`/`</body>`/`</head>` 在主程序里各出现两次
第一次是**假**的：主程序的「导出独立 HTML」功能把整个模板当字符串存在 JS 里，所以 JS 里也有一份 `</script></head></body>`。

所以注入定位不能 `grep` 首尾就完事：
- `<style>` 用 `body.index('</head>')`（首个是真标签，因为假的那份在文件后半段的 JS 字符串里）；
- `</body>` 必须用 `rindex`；
- 或者用 `replace(x, y, 1)` 只换第一处。

实测注入后位置：style@3118、真实 `</head>`@4198、`wnSplash`@4202、真实 `</body>`@12170（总 12171 行）。

## 首启逻辑（GLUE 段）

```js
var SEEN_KEY = 'wn_splash_v', SEEN_VAL = '1';
var first = false;
try { first = localStorage.getItem(SEEN_KEY) !== SEEN_VAL; } catch(e) {}
if (!first) { el.style.display = 'none'; }          // 解析期内联执行 → 不会闪
else {
  // 等主题类名套上再选门，否则深色用户会看到竹门
  document.addEventListener('DOMContentLoaded', function(){ setTimeout(start, 30); });
  el.addEventListener('pointerdown', done);         // 轻触跳过
}
```

- **为什么要 `+30ms`**：`applyTheme()` 是在主程序启动时跑的，`DOMContentLoaded` 那一刻 `body` 上可能还没有 `theme-dark`。早 30ms 判就会选错门。这是「深色主题却放竹门」的唯一病根。
- **为什么非首启要在解析期直接 `display:none`**：如果等 DOM ready 再隐藏，用户每次冷启都会看到一帧开门画面然后消失。内联 `<script>` 在解析到它时立刻执行，此时 `<div id="wnSplash">` 已在 DOM 里（它在 `<body>` 之后第一行），所以能立刻压掉。
- `done()` 用 `opacity` 过渡 + `display:none` 收尾，不 `remove()`——`play()` 里还有 setTimeout 会碰 DOM，删掉会抛异常。
- 标记键有版本号后缀（`wn_splash_v`），以后重做开屏改 `v2` 就能让老用户再看一次。

## 隔离

注入 JS 整体包 IIFE：

```js
(function(){ /* 采样包 + demo 的 js 段 + GLUE */ })();
```

原因是 demo 里有 `MASTER` / `SAMP` / `ac` / `play` / `show` 这些极短名。虽然核对过主程序只有 `SAMPLE_WORDS` / `MASTERED_ANIM`，不撞，但主程序 1.5MB、还有动态 `eval` 拼的字符串，靠肉眼核不可靠——IIFE 是零成本的保险。

另外 demo 自带的启动逻辑（`tapStart` 点击层、`fit()` 自适应、静音按钮）在 `//#/J#` **之后**，本来就不在注入范围内，所以不用特意删。

## 时长没动

竹门 3.44s、机甲 3.4s，原样进包。用户没让压。真要压到 2.2s 需要同时改 `TL.ink` / `TL.tech` 两条时间轴 + CSS keyframe delay，改完音画会错位，属于返工，别顺手做。

## 校验做了哪些

1. `python 改进/_sync_assets.py` → 三 flavor assets 同步（main/dev/prod，dev 的 `__WN_DEBUG=true`，另两份 false）。
2. `python 改进/_repack.py <unsigned> <out> --official --release` → 复制 21930 条目、新写 9 条。
3. `python 改进/_verify_apk.py <apk>` → ✅ 7 项全一致，`classes.dex md5=4e8746f3c4adfd5ceec906055ba8e1f0`（与基底一致，证明确实没重编）。
4. `apksigner verify --print-certs` → `CN=WordNote`，与旧包同证书，**覆盖安装数据不丢**。
5. 包内 `assets/wordnote.html` 直接读出来数：`WN_SPLASH_INTEGRATED`×2、`window.SFX_DEMO`×3、`id="wnSplash"`×1、`wn_splash_v`×2、`#1163`×3、`buildBeeLights`×2，`__WN_DEBUG = false`。
6. headless 对**真实集成文件**渲染定格 900ms 截图，`techPlay:true`、`doorKids:191`、`mechKids:51`、无 JS 异常。

## 踩过的坑

**headless 校验出过一次假阳性。** 先做隔离 harness（只抽开屏那段），报 `SyntaxError: Invalid or unexpected token` 且 `doorKids:0`，看着像注入把 JS 弄坏了（`node --check` 早就过了，但没敢直接排除）。查下来是我的 Python 抽取正则太贪心——从首个 `<script>` 一直抓到 `</body>` 前最后一个，把主程序那些隐藏脚本也卷进去了，于是 harness 自己在浏览器里被 `</script>` 提前截断。

**结论：校验渲染就直接跑 `源码/词记主程序.html` 本体**，别自己抽片段。抽片段的正则一定会被「JS 字符串里含 HTML 标签」这件事坑到，跟注入代码本身无关。

## 隐患（已知，未修）

`源码/词记主程序.html` 现在是 **CRLF**（1,511,709 字节），因为 `_build_splash_app.py` 写回时用了 `io.open(OUT,'w')` 默认换行模式，Windows 下把 `\n` 全转成 `\r\n`（多出的 12,171 字节正好等于行数）。

**不影响打包**：`_sync_assets.py` 用文本模式读（universal newline 归一成 `\n`）、写时 `newline=''`，所以 assets 里是干净 LF；`_verify_apk.py` 也把换行归为允许差异。

**已修**：脚本第 187 行加了 `newline=''`，下次重注入不会再现。

## 待真机确认（交给用户）

1. 首启是否**自动播且有声音**。没声音先查 `MainActivity.java:675` 那行还在不在，而不是去查 Web Audio。
2. 3.4 秒是否嫌长。
3. 深色主题下是否放的机甲门（放成竹门＝那 30ms 不够，需要加大或改成监听 `applyTheme` 回调）。
4. 非首启是否**完全不闪**。

## 相关文件

| 文件 | 作用 |
|---|---|
| `改进/_build_splash_app.py` | 集成脚本（`--check` 看状态 / `--base <干净基底>` 重注入） |
| `改进/_app_clean.html` | 集成前干净基底，**唯一副本** |
| `改进/_shot_splash.js` | headless 定格截图（不点按钮，靠自动播放） |
| `改进/开屏动画demo.html` | 动画真源，**未改**，以后调动画改这里再重注入 |
| `改进/_build_splash.py` | 老脚本，只产 `开屏试验.html`，不进包，别混用 |
