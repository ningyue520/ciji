# -*- coding: utf-8 -*-
"""发布前校验：把 APK 里的实际内容跟 源码/ 逐文件比对，判断这个包到底是不是「当前源码」打的。

用法：
    python 改进/_verify_apk.py <apk路径>

输出每个 asset 的 一致/不一致，最后给结论；不一致则退出码 2。
允许的差异只有两类（都是打包环节的正常产物）：
  1) CRLF -> LF：_repack.py 用文本模式读入，换行被统一
  2) window.__WN_DEBUG = /*__WN_DEBUG__*/false  ->  false（release 去调试标记）
除此之外任何差异都算「这个包不是当前源码」。

为什么需要它：2026-10-27 曾把「构建序号更高的 v8.18」误当最新，实际它缺当天的
装饰修复与数据重生成。序号是文件名，不代表内容新旧；只有比对内容才作数。
"""
import sys, os, zipfile, hashlib, difflib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 单词记忆软件/
SRC_DIR = os.path.join(ROOT, '下方中文释义版', '源码')

# APK 内路径  ->  源码目录下文件名
MAP = [
    ('assets/wordnote.html',     '词记主程序.html'),
    ('assets/wordnote_syn.js',   'wordnote_syn.js'),
    ('assets/wordnote_eg.js',    'wordnote_eg.js'),
    ('assets/wordnote_ph.js',    'wordnote_ph.js'),
    ('assets/wordnote_cf.js',    'wordnote_cf.js'),
    ('assets/wordnote_form.js',  'wordnote_form.js'),
    ('assets/wordnote_books.js', 'wordnote_books.js'),
    # 2026-10-31 补齐：这三个是新加的 assets，以前不在清单里 = 校验通过也不代表它们对。
    # _sense_ext.js 漏了 → 冷启动卡面退回词库那半套意思（mall 只显示「林荫路」）。
    # _ph_order.js / _ph_index.js 漏了 → 短语模块停在「正在准备短语…」。
    ('assets/_sense_ext.js',     '_sense_ext.js'),
    ('assets/_ph_order.js',      '_ph_order.js'),
    ('assets/_ph_index.js',      '_ph_index.js'),
]


def norm(b):
    """统一换行 + 去掉 release 调试标记，剩下才是真正的「内容」。"""
    if isinstance(b, (bytes, bytearray)):
        b = b.decode('utf-8-sig', errors='replace')
    b = b.replace('\r\n', '\n').replace('\r', '\n')
    b = b.replace('/*__WN_DEBUG__*/false', 'false')
    return b


def git_head():
    try:
        return subprocess.check_output(
            ['git', '-C', os.path.join(ROOT, '下方中文释义版'),
             'log', '-1', '--format=%h %ai %s'],
            stderr=subprocess.DEVNULL).decode('utf-8', 'replace').strip()
    except Exception:
        return '(取不到 git HEAD)'


def main():
    if len(sys.argv) < 2:
        print('用法: python 改进/_verify_apk.py <apk路径>'); return 1
    apk = sys.argv[1]
    if not os.path.exists(apk):
        print('找不到文件:', apk); return 1

    print('校验对象:', apk)
    print('源码 HEAD:', git_head())
    print('-' * 72)

    z = zipfile.ZipFile(apk)
    names = set(z.namelist())
    ok = True
    checked = 0

    for asset, srcname in MAP:
        srcpath = os.path.join(SRC_DIR, srcname)
        if not os.path.exists(srcpath):
            print('  [跳过]  源码缺 %s' % srcname); continue
        if asset not in names:
            print('  [缺失]  APK 内无 %s' % asset); ok = False; continue
        checked += 1
        apk_txt = norm(z.read(asset))
        src_txt = norm(open(srcpath, 'rb').read())
        if apk_txt == src_txt:
            print('  ✓ %-22s 一致' % srcname)
        else:
            # 数据 js 常是几乎无换行的超长行，全量 diff 会爆内存/输出。
            # 只定位第一处差异，截断展示，够定位问题即可。
            i = 0
            n = min(len(apk_txt), len(src_txt))
            while i < n and apk_txt[i] == src_txt[i]:
                i += 1
            print('  ✗ %-22s 不一致（首个差异在第 %d 字节附近）' % (srcname, i))
            print('        源码: ...%s...' % src_txt[max(0, i - 40):i + 80].replace('\n', '\\n'))
            print('        APK : ...%s...' % apk_txt[max(0, i - 40):i + 80].replace('\n', '\\n'))
            ok = False

    print('-' * 72)
    for dex in ('classes.dex', 'classes2.dex'):
        if dex in names:
            print('  · %-13s md5=%s' % (dex, hashlib.md5(z.read(dex)).hexdigest()))

    if checked == 0:
        print('结论: 没有可比对的文件（检查路径）'); return 1
    print('结论:', '✅ 与当前源码一致（仅允许换行/调试标记差异）' if ok
          else '❌ 与当前源码不一致 —— 这个包不是用当前源码打的')
    return 0 if ok else 2


if __name__ == '__main__':
    sys.exit(main())
