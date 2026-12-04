# -*- coding: utf-8 -*-
"""快速重打包：把新 HTML 塞进现有 APK 的 assets，zipalign + 重签名。
比 gradle 全量 rebuild 快得多（AGP 的增量构建会复用旧 assets，不可靠）。

用法： python 改进/_repack.py [源APK] [输出APK]
"""
import os, shutil, subprocess, sys, zipfile

ROOT = r'D:/软件实现/单词记忆软件/下方中文释义版'
BUILD_TOOLS = r'D:\AndroidSdk\build-tools\35.0.0'
# 签名：默认 debug keystore（设备上装的是 dev 包名，方便并排调试）。
# 加 --official 用正式 keystore（CN=WordNote），才能覆盖设备上 com.wordnote.mobile 的正式版
# ——两者签名不同，混用会 INSTALL_FAILED_UPDATE_INCOMPATIBLE。
OFFICIAL = '--official' in sys.argv
# 2026-11-07 目录整理：keystore 跟着「旧资料归档」一起搬进了 归档/03_旧资料/。
# 别再写死一条路径 —— 归档目录以后还可能挪，按候选列表找，第一个存在的就用。
_KS_CANDIDATES = [
    r'D:/软件实现/单词记忆软件/归档/03_旧资料/旧资料归档/可能有用/10-08_打印修复版_侧边/_tools/wordnote.keystore',
    r'D:/软件实现/单词记忆软件/旧资料归档/可能有用/10-08_打印修复版_侧边/_tools/wordnote.keystore',
    r'D:/软件实现/单词记忆软件/下方中文释义版/_tools/wordnote.keystore',
]
KS = (next((p for p in _KS_CANDIDATES if os.path.exists(p)), _KS_CANDIDATES[0])
      if OFFICIAL else r'C:\Users\mo\.android\debug.keystore')
KSPASS = 'wordnote123' if OFFICIAL else 'android'
KALIAS = 'wordnote' if OFFICIAL else 'androiddebugkey'
HTML = os.path.join(ROOT, '源码', '词记主程序.html')
# 基准包必须是 gradle 刚编出来的那个：它带最新 dex（JS 桥、Java 逻辑都在里面）。
# 以前默认指 wn_latest.apk，那是 2026-10-22 的老包，dex 里没有 WNBars 桥，
# 结果「状态栏不跟主题变」查了半天才发现是包不对，源码一直没问题。
SRC_APK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '壳工程/app/build/outputs/apk/dev/debug/app-dev-debug.apk')
OUT_APK = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, '壳工程/app/build/outputs/apk/dev/debug/wn_test.apk')
DEBUG = '--release' not in sys.argv

tmp = os.path.join(os.path.dirname(OUT_APK), '_tmp_repack.apk')
unsigned = os.path.join(os.path.dirname(OUT_APK), '_tmp_unsigned.apk')

html = open(HTML, encoding='utf-8').read()
marker = '/*__WN_DEBUG__*/false'
assert marker in html, '源码缺少 __WN_DEBUG__ 标记'
html = html.replace(marker, 'true' if DEBUG else 'false')

# 详情页数据（近义词 + 拓展四类素材），跟 HTML 一起塞进 assets。
# 《拓展/》四类素材由 改进/_gen_ext_js.py 从 md 编译而来，改内容请改 md 再重跑那个脚本。
JS_FILES = ['wordnote_syn.js', 'wordnote_eg.js', 'wordnote_ph.js', 'wordnote_cf.js',
            'wordnote_form.js', 'wordnote_books.js',
            # 义项补丁（2026-10-31）：拓展义项优先于词库，卡面/列表不等 2.9MB 例句库。
            # 漏了它 → 冷启动时卡面退回词库那半套意思，mall 又会只显示"林荫路"。
            '_sense_ext.js',
            # 短语模式专属（2026-10-31）：排序表 + 索引器，和主程序一起走，
            # 漏写这两个 → 手机上点「短语」tab 只会停在「正在准备短语…」
            '_ph_order.js', '_ph_index.js']
js_blobs = []
for name in JS_FILES:
    p = os.path.join(ROOT, '源码', name)
    if os.path.exists(p):
        js_blobs.append(('assets/' + name, open(p, encoding='utf-8').read()))

target = 'assets/wordnote.html'
# 首页底部装饰贴图：二进制资源，跟 HTML 一起塞（以前漏了这步，图片在设备上 404）
IMG_FILES = ['deco_ink.webp', 'deco_mecha.webp']
img_blobs = []
for name in IMG_FILES:
    p = os.path.join(ROOT, '源码', name)
    if os.path.exists(p):
        img_blobs.append(('assets/' + name, open(p, 'rb').read()))

skip = set([target]) | set(t for t, _ in js_blobs) | set(t for t, _ in img_blobs)
n_in = n_out = 0
with zipfile.ZipFile(SRC_APK) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        if it.filename in skip:
            continue
        data = zin.read(it.filename)
        zi = zipfile.ZipInfo(it.filename, date_time=it.date_time)
        zi.compress_type = it.compress_type
        zi.external_attr = it.external_attr
        zout.writestr(zi, data)
        n_in += 1
    zout.writestr(target, html.encode('utf-8'))
    n_out += 1
    for t, body in js_blobs:
        zout.writestr(t, body.encode('utf-8'))
        n_out += 1
    for t, raw in img_blobs:
        zout.writestr(t, raw)
        n_out += 1
print('复制条目 %d，新写入 %d（%s %d 字节）' % (n_in, n_out, target, len(html.encode('utf-8'))))
for t, body in js_blobs:
    print('   %s %d 字节' % (t, len(body.encode('utf-8'))))

for f in (unsigned, OUT_APK):
    if os.path.exists(f):
        os.remove(f)

r = subprocess.run([os.path.join(BUILD_TOOLS, 'zipalign.exe'), '-f', '-p', '4', tmp, unsigned],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('zipalign 失败:', r.stdout, r.stderr); sys.exit(1)

r = subprocess.run([os.path.join(BUILD_TOOLS, 'apksigner.bat'), 'sign',
                    '--ks', KS, '--ks-pass', 'pass:' + KSPASS, '--key-pass', 'pass:' + KSPASS,
                    '--ks-key-alias', KALIAS, '--out', OUT_APK, unsigned],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('apksigner 失败:', r.stdout, r.stderr); sys.exit(1)

os.remove(tmp)
os.remove(unsigned)
print('已生成:', OUT_APK, os.path.getsize(OUT_APK), '字节')
