# -*- coding: utf-8 -*-
"""核对「中文释义的颜色区分」有没有被改动。
把 v9.2 出包时的源码（_cover_before.html）与当前源码里的 CSS 全部抽出来，
逐条比较「带颜色值的规则」，并单独列出「中文释义相关规则」是否逐字一致。
跑法：python 改进/_probe_cover_colors.py
"""
import re
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
INNER = ROOT.parent / '下方中文释义版'
AFTER = INNER / '源码' / '词记主程序.html'
# 斜纹条落地**之前**的内层 HEAD（生词本 ×N / 遮盖键那一版），拿来当配色基线。
# 自动从 git 导出到系统临时目录，不在仓库里留 1.7MB 副本、也不制造未跟踪文件。
BASE_COMMIT = 'dd1922b'
BEFORE = pathlib.Path(tempfile.gettempdir()) / 'wordnote_cover_baseline.html'


def ensure_baseline():
    if BEFORE.exists() and BEFORE.stat().st_size > 100000:
        return
    r = subprocess.run(['git', '-C', str(INNER), 'show',
                        BASE_COMMIT + ':源码/词记主程序.html'],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError('导不出基线: ' + r.stderr.decode('utf-8', 'replace'))
    BEFORE.write_bytes(r.stdout)

# 用户说的「中文释义颜色区分」就是这几处：词性 / 首义项高亮 / 分隔点 / 预览框 / 全文
MEAN_KEYS = (
    '.mean-preview', '.mean-full', '.mean-item',
    '.pos', '.key', '.mp-sep', 'mp-sep', 'keyFirst',
)
COLOR = re.compile(r'#[0-9A-Fa-f]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)')


def css_lines(path):
    s = path.read_text(encoding='utf-8')
    # 只取 <style> 段
    parts = re.findall(r'<style[^>]*>([\s\S]*?)</style>', s)
    css = '\n'.join(parts)
    out = []
    for raw in css.splitlines():
        line = raw.strip()
        if not line or line.startswith('/*') or line.startswith('*'):
            continue
        out.append(line)
    return out


def norm(line):
    return re.sub(r'\s+', '', line)


def main():
    ensure_baseline()
    a, b = css_lines(BEFORE), css_lines(AFTER)
    sa, sb = set(map(norm, a)), set(map(norm, b))

    # 1) 中文释义相关规则：改前有、改后没了 / 改后内容变了 → 报警
    def is_mean(line):
        return any(k in line for k in MEAN_KEYS)

    mean_before = [x for x in a if is_mean(x) and COLOR.search(x)]
    missing = [x for x in mean_before if norm(x) not in sb]
    mean_after = [x for x in b if is_mean(x) and COLOR.search(x)]
    added = [x for x in mean_after if norm(x) not in sa]

    # 2) 全文件带色规则的差异（用于确认「只新增了遮盖条自己的颜色」）
    color_before = [x for x in a if COLOR.search(x)]
    color_after = [x for x in b if COLOR.search(x)]
    removed_colors = [x for x in color_before if norm(x) not in sb]
    added_colors = [x for x in color_after if norm(x) not in sa]

    print('=== 中文释义配色规则（改前 %d 条） ===' % len(mean_before))
    print('改后丢失/被改写的：%d 条' % len(missing))
    for x in missing:
        print('  ✗', x)
    print('新增的中文释义配色规则：%d 条' % len(added))
    for x in added:
        print('  +', x)

    print('\n=== 全文件带色规则差异 ===')
    print('被删/被改：%d 条' % len(removed_colors))
    for x in removed_colors:
        print('  -', x)
    print('新增：%d 条' % len(added_colors))
    for x in added_colors:
        print('  +', x)

    ok_mean = not missing and not added
    # 被删的只允许是「旧的 covered 空框」那几行（那正是用户要求换掉的样式）
    allowed_removed = lambda x: ('mean-cell.covered' in x) or ('covered' in x)
    bad_removed = [x for x in removed_colors if not allowed_removed(x)]
    # 新增的只允许是遮盖条自己的 --cv-* 变量
    bad_added = [x for x in added_colors if '--cv-' not in x]
    print('\n=== 结论 ===')
    print('中文释义配色逐字未动：', 'PASS' if ok_mean else 'FAIL')
    print('除旧空框外没有删改任何带色规则：', 'PASS' if not bad_removed else 'FAIL')
    for x in bad_removed:
        print('  ✗ 不该动的：', x)
    print('新增颜色只用在遮盖条 --cv-*：', 'PASS' if not bad_added else 'FAIL')
    for x in bad_added:
        print('  ✗ 越界的新增：', x)
    allpass = ok_mean and not bad_removed and not bad_added
    print('ALL_PASS:', allpass)
    return 0 if allpass else 1


if __name__ == '__main__':
    sys.exit(main())
