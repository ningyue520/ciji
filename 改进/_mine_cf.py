# -*- coding: utf-8 -*-
"""易混词候选机筛（采集规范 §三 机器预筛），倒排索引版，避免 O(n^2)。
从 7385 核心词按四类规则挖候选，排除已被 WN_CF_IX 覆盖的，按频率排序。
只读不写 md。规则：
  形: Levenshtein≤2 / 首字母同+长度差≤2 / 共享≥3连续字母（用 3-gram 倒排 + 首字母窗口近似）
  音: 音标骨架相同或共享≥3连续音（用音标 3-gram 倒排近似）
  义: 首个中文义逐字相同（宁缺毋滥）
"""
import re, json, os, itertools, sys, time
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
WB   = os.path.join(ROOT, '下方中文释义版', '源码', '词库数据.js')
CFJS = os.path.join(ROOT, '源码' if False else '下方中文释义版/源码', 'wordnote_cf.js')
OUT  = os.path.join(ROOT, '改进', '_cf_candidates.json')

def load():
    raw = open(WB, encoding='utf-8').read()
    books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
    info = {}
    for tag in ('gk', 'cet4', 'cet6', 'ky'):
        for e in books[tag]:
            w = e['word'].lower()
            cn = e['meanings'][0].get('text', '') if e.get('meanings') else ''
            cn = re.split(r'[,;；]', cn)[0].strip()
            ph = re.sub(r'[ˈˌː]', '', e.get('phonetic', '') or '')
            f = e.get('freq', 9999)
            if w not in info or f < info[w]['freq']:
                info[w] = {'freq': f, 'cn': cn, 'ph': ph}
    cf = open(CFJS, encoding='utf-8').read()
    s = cf.index('const WN_CF_IX=') + len('const WN_CF_IX=')
    nn = cf.find('\nconst ', s)
    covered = set(json.loads(cf[s:nn if nn != -1 else len(cf)].strip().rstrip(';')).keys())
    return info, covered

def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca != cb)))
        prev = cur
    return prev[-1]

def ngrams(x, k=3):
    return {x[i:i+k] for i in range(len(x)-k+1)}

def main():
    info, covered = load()
    _t0 = time.time()
    words = [w for w in info]  # 7385 核心（info 已按核心词书构建）
    print('核心词:', len(words), '| 已覆盖:', len(covered), '| 未覆盖:', len(set(words)-covered)); sys.stdout.flush()
    W = set(words)

    cand = {}  # (a,b) -> set(types)
    def add(a, b, t):
        if a == b: return
        k = (a, b) if a < b else (b, a)
        cand.setdefault(k, set()).add(t)

    # 形：3-gram 倒排
    idx3 = defaultdict(list)
    for w in words:
        for g in ngrams(w, 3):
            idx3[g].append(w)
    for g, ws in idx3.items():
        if len(ws) > 60:   # 跳过 ing/tion 这类超大桶，噪声多
            continue
        for a, b in itertools.combinations(sorted(ws), 2):
            add(a, b, '形')

    # 形：首字母同 + 长度差≤2
    byfirst = defaultdict(list)
    for w in words:
        byfirst[w[0]].append(w)
    for c, ws in byfirst.items():
        ws.sort(key=len)
        for i, a in enumerate(ws):
            for b in ws[i+1:]:
                if len(b) - len(a) > 2:
                    break
                add(a, b, '形')

    # 音：音标 3-gram 倒排
    idxp = defaultdict(list)
    for w in words:
        ph = info[w]['ph']
        if len(ph) >= 3:
            for g in ngrams(ph, 3):
                idxp[g].append(w)
    for g, ws in idxp.items():
        if len(ws) > 40:
            continue
        for a, b in itertools.combinations(sorted(ws), 2):
            if (a, b) in cand or (b, a) in cand:
                cand.setdefault((a, b) if a < b else (b, a), set()).add('音')
            else:
                add(a, b, '音')

    # 义：首个中文义逐字相同（仅内容义，长度≥1，且不是超短通用义）
    bycn = defaultdict(list)
    for w in words:
        cn = info[w]['cn']
        if cn and len(cn) >= 2:
            bycn[cn].append(w)
    for cn, ws in bycn.items():
        if len(ws) > 8:   # “的/工作”这类太泛，跳过
            continue
        for a, b in itertools.combinations(sorted(ws), 2):
            add(a, b, '义')

    # 过滤：至少一个未覆盖；打分
    rows = []
    for (a, b), ts in cand.items():
        if not ((a not in covered) or (b not in covered)):
            continue
        fa, fb = info[a]['freq'], info[b]['freq']
        rows.append({'a': a, 'b': b, 'type': '+'.join(sorted(ts)),
                     'both_new': (a not in covered) and (b not in covered),
                     'score': min(fa, fb),
                     'a_cn': info[a]['cn'], 'b_cn': info[b]['cn']})
    rows.sort(key=lambda r: (not r['both_new'], r['score']))
    print('  候选对=%d (%.1fs)' % (len(rows), time.time()-_t0)); sys.stdout.flush()

    # 三元组：三者两两都是候选（近似链式真三元）——加度数上限防组合爆炸
    adj = defaultdict(set)
    for (a, b) in cand:
        adj[a].add(b); adj[b].add(a)
    deg = {w: len(s) for w, s in adj.items()}
    print('  图节点=%d 边=%d 最大度=%d' % (len(adj), len(cand), max(deg.values()) if deg else 0)); sys.stdout.flush()
    trip = set()
    for b, nb in adj.items():
        if len(nb) > 60:      # 高度数节点（多为噪声枢纽）跳过，防组合爆炸
            continue
        for a, c in itertools.combinations(sorted(nb), 2):
            if c in adj.get(a, ()):
                t = tuple(sorted((a, b, c)))
                if any(w not in covered for w in t):
                    trip.add(t)
                    if len(trip) >= 2000:
                        break
        if len(trip) >= 2000:
            break
    trip = sorted(trip, key=lambda t: min(info[w]['freq'] for w in t))[:500]
    print('  三元组=%d (%.1fs)' % (len(trip), time.time()-_t0)); sys.stdout.flush()

    json.dump({'pairs': rows, 'triples': [list(t) for t in trip]},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('候选对(含未覆盖):', len(rows), '| 三元组:', len(trip))
    bn = [r for r in rows if r['both_new']]
    print('\n=== 双未覆盖·高频 前 50（形优先）===')
    shown = 0
    for r in rows:
        if not r['both_new']: continue
        if '形' not in r['type']: continue
        print('  %-13s %-13s %-7s %s | %s' % (r['a'], r['b'], r['type'], r['a_cn'][:8], r['b_cn'][:8]))
        shown += 1
        if shown >= 50: break

if __name__ == '__main__':
    main()
