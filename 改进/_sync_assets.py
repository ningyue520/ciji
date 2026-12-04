# -*- coding: utf-8 -*-
"""把源码 HTML 同步到壳工程的三个 assets 位置。

坑：壳工程有 main / dev / prod 三份 assets/wordnote.html，
Gradle 打包时 flavor(dev/prod) 会盖住 main，所以只改 main 是打不进去的。
dev 与 prod 的唯一差别是 __WN_DEBUG 开关（调试版 true / 正式版 false）。

用法： python 改进/_sync_assets.py
"""
import os, re, hashlib, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '下方中文释义版', '源码', '词记主程序.html')
SHELL = os.path.join(ROOT, '下方中文释义版', '壳工程', 'app', 'src')
TARGETS = {
    'main': None,      # 原样（保留 /*__WN_DEBUG__*/ 标记，作为源）
    'dev':  True,
    'prod': False,
}

PAT = re.compile(r'window\.__WN_DEBUG = (?:\/\*__WN_DEBUG__\*\/)?(?:true|false);')

def main():
    src = open(SRC, encoding='utf-8').read()
    if not PAT.search(src):
        print('✗ 源码里找不到 __WN_DEBUG 行，放弃同步（避免打错开关）')
        return 1
    print('源码 %d 字节  md5=%s' % (len(src.encode('utf-8')),
                                  hashlib.md5(src.encode('utf-8')).hexdigest()[:12]))
    for flavor, flag in TARGETS.items():
        dst = os.path.join(SHELL, flavor, 'assets', 'wordnote.html')
        if not os.path.isdir(os.path.dirname(dst)):
            if flavor == 'main':
                os.makedirs(os.path.dirname(dst), exist_ok=True)
            else:
                print('  跳过 %s（目录不存在）' % flavor)
                continue
        out = src if flag is None else PAT.sub(
            'window.__WN_DEBUG = /*__WN_DEBUG__*/%s;' % ('true' if flag else 'false'), src)
        open(dst, 'w', encoding='utf-8', newline='').write(out)
        got = PAT.search(out).group(0)
        print('  ✓ %-5s %d 字节  %s' % (flavor, len(out.encode('utf-8')), got))

    # 详情页数据文件：dev/prod 的 assets 里没有同名文件，Gradle 合并时会直接用 main 的，
    # 所以只有 main 需要放。wordnote_syn.js 由 改进/_gen_syn_js.py 生成，
    # wordnote_eg/ph/cf.js 由 改进/_gen_ext_js.py 从《拓展/》+《增加的/》md 生成。
    # 2026-11-08 补齐：这份清单原只有 5 个，漏了 _sense_ext / _ph_order / _ph_index，
    # 走 gradle 直出（不经 _repack.py）时卡面会退回旧义项、短语模块卡在「正在准备短语…」。
    # 与 改进/_repack.py 的 JS_FILES、改进/_verify_apk.py 的 MAP 三处保持一致。
    js_names = ['wordnote_syn.js', 'wordnote_eg.js', 'wordnote_ph.js', 'wordnote_cf.js',
                'wordnote_form.js', 'wordnote_books.js',
                '_sense_ext.js', '_ph_order.js', '_ph_index.js']
    src_dir = os.path.join(ROOT, '下方中文释义版', '源码')
    main_assets = os.path.join(SHELL, 'main', 'assets')
    for n in js_names:
        p = os.path.join(src_dir, n)
        if not os.path.exists(p):
            print('  · 跳过 %s（未生成）' % n)
            continue
        data = open(p, 'rb').read()
        open(os.path.join(main_assets, n), 'wb').write(data)
        print('  ✓ main  %-18s %d 字节' % (n, len(data)))

    # 首页底部装饰贴图：和 wordnote.html 同级，用相对路径引用（file:// 下直接可用）
    img_names = ['deco_ink.webp', 'deco_mecha.webp']
    for n in img_names:
        p = os.path.join(src_dir, n)
        if not os.path.exists(p):
            print('  · 跳过 %s（未生成）' % n)
            continue
        data = open(p, 'rb').read()
        open(os.path.join(main_assets, n), 'wb').write(data)
        print('  ✓ main  %-18s %d 字节' % (n, len(data)))
    return 0

if __name__ == '__main__':
    sys.exit(main())
