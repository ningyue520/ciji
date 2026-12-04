# -*- coding: utf-8 -*-
"""扫一遍词库里最长的词（卡片框可能放不下/截断的那些）。"""
import json

src = open('下方中文释义版/源码/词库数据.js', encoding='utf-8').read()
data = json.loads(src[src.index('{'):src.rindex('}') + 1])

names = {'gk': '高考3500', 'cet4': '四级', 'cet6': '六级', 'ky': '考研', 'top2w': '全部高频词'}
# 卡片实测：宽 336dp，内边距 12*2 -> 可用约 312px；12px 粗体下每字符约 7.2px -> 约 43 字符为极限
LIMIT = 43

for k in ('gk', 'cet4', 'cet6', 'ky', 'top2w'):
    arr = data[k]
    arr = sorted(arr, key=lambda w: -len(w['word']))
    print('\n=== %s（%d 词）最长 12 个 ===' % (names[k], len(arr)))
    for w in arr[:12]:
        print('  %-32s len=%2d  phonetic=%s' % (w['word'], len(w['word']), (w['phonetic'] or '')[:26]))
    over = [w for w in arr if len(w['word']) > LIMIT]
    print('  超过 %d 字符的: %d 个 %s' % (LIMIT, len(over), [w['word'] for w in over[:10]]))

# 音标最长的（会 ellipsis，看看有没有被截掉的）
print('\n=== 全库音标最长的 10 个 ===')
allw = []
for k in ('gk', 'cet4', 'cet6', 'ky', 'top2w'):
    allw += [(k, w) for w in data[k]]
allw.sort(key=lambda t: -len(t[1].get('phonetic') or ''))
for k, w in allw[:10]:
    print('  %-22s [%s] %s' % (w['word'], names[k], w['phonetic']))
