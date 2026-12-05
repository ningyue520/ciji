# -*- coding: utf-8 -*-
"""把源码 HTML、词库 JS 与装饰贴图同步到壳工程 assets 目录。

说明：
- 默认同步到 app/src/main/assets/（该目录在 .gitignore 中，不污染 git）。
- 若 app/src/prod/assets 或 app/src/dev/assets 目录已存在，也会同步对应开关的 wordnote.html，
  避免 Gradle flavor 覆盖 main 导致打进旧页面；若目录不存在则不新建。
- 正式版（默认 --mode prod）将 window.__WN_DEBUG 统一替换为 `window.__WN_DEBUG = false;`，
  兼容 _verify_apk.py 校验与生产安全要求。

用法：
    python 改进/_sync_assets.py              # 默认正式版（__WN_DEBUG = false）
    python 改进/_sync_assets.py --mode dev   # 调试版（__WN_DEBUG = true）
    python 改进/_sync_assets.py --strict     # 严格模式：缺失任一 JS/webp 直接返回非零
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, '下方中文释义版', '源码')
SRC_HTML = os.path.join(SRC_DIR, '词记主程序.html')
SHELL_SRC = os.path.join(ROOT, '下方中文释义版', '壳工程', 'app', 'src')

JS_NAMES = [
    'wordnote_syn.js',
    'wordnote_eg.js',
    'wordnote_ph.js',
    'wordnote_cf.js',
    'wordnote_form.js',
    'wordnote_books.js',
    '_sense_ext.js',
    '_ph_order.js',
    '_ph_index.js',
]

IMG_NAMES = [
    'deco_ink.webp',
    'deco_mecha.webp',
]

PAT = re.compile(r'window\.__WN_DEBUG\s*=\s*(?:\/\*__WN_DEBUG__\*\/\s*)?(?:true|false)\s*;')


def rewrite_debug_flag(html: str, flag):
    """flag=False -> 正式版 false；flag=True -> 调试版 true；flag=None -> 保持原样。"""
    if flag is None:
        return html
    replacement = 'window.__WN_DEBUG = %s;' % ('true' if flag else 'false')
    return PAT.sub(replacement, html, count=1)


def sync_assets(mode: str = 'prod', strict: bool = False) -> int:
    if not os.path.exists(SRC_HTML):
        print('✗ 找不到源码 HTML: %s' % SRC_HTML)
        return 1

    with open(SRC_HTML, 'r', encoding='utf-8') as f:
        src = f.read()

    if not PAT.search(src):
        print('✗ 源码里找不到 window.__WN_DEBUG 赋值行，放弃同步（避免打错开关）')
        return 1

    src_bytes = src.encode('utf-8')
    print('源码 %d 字节  md5=%s' % (len(src_bytes), hashlib.md5(src_bytes).hexdigest()[:12]))

    main_flag = False if mode == 'prod' else (True if mode == 'dev' else None)
    targets = [
        ('main', main_flag, True),
        ('prod', False, False),
        ('dev', True, False),
    ]

    for flavor, flag, ensure_dir in targets:
        assets_dir = os.path.join(SHELL_SRC, flavor, 'assets')
        if not os.path.isdir(assets_dir):
            if ensure_dir:
                os.makedirs(assets_dir, exist_ok=True)
            else:
                print('  · 跳过 %s/assets（目录不存在，由 main/assets 统一提供）' % flavor)
                continue
        dst = os.path.join(assets_dir, 'wordnote.html')
        out = rewrite_debug_flag(src, flag)
        with open(dst, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        m = PAT.search(out)
        got = m.group(0) if m else '(未匹配)'
        print('  ✓ %-5s wordnote.html      %d 字节  %s' % (flavor, len(out.encode('utf-8')), got))

    main_assets = os.path.join(SHELL_SRC, 'main', 'assets')
    missing = []

    for name in JS_NAMES + IMG_NAMES:
        src_path = os.path.join(SRC_DIR, name)
        if not os.path.exists(src_path):
            print('  ✗ 缺失 %s' % name)
            missing.append(name)
            continue
        with open(src_path, 'rb') as f:
            data = f.read()
        with open(os.path.join(main_assets, name), 'wb') as f:
            f.write(data)
        print('  ✓ main  %-18s %d 字节' % (name, len(data)))

    if missing and strict:
        print('✗ 严格模式下缺失必要资产: %s' % ', '.join(missing))
        return 2
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description='同步词记源码资产到 Android 壳工程')
    parser.add_argument('--mode', choices=['prod', 'dev', 'raw'], default='prod',
                        help='main/assets 中 __WN_DEBUG 开关模式（默认 prod=false）')
    parser.add_argument('--strict', action='store_true',
                        help='严格模式：缺失任一 JS 或 webp 资源则退出非零')
    args = parser.parse_args(argv)
    return sync_assets(mode=args.mode, strict=args.strict)


if __name__ == '__main__':
    sys.exit(main())

