# -*- coding: utf-8 -*-
"""把 拓展/第一批971_汇总.json 里的 10 个词转成 App 的 w.detail 结构，输出 JS 片段。

目标结构（renderDetail 已支持）：
  senses:  [{pos, def, freq, ex:[{en,zh}]}]
  phrases: [{en,cn,eg}]            ← eg 是短语自己的例句，默认收起、点击展开
  synonyms:[{word,cn,note,rank}]   ← rank = 同/高/基/反（暂缺则空，渲染时不显示标签）
  confuse: [{words,note,tip}]
高亮沿用数据里的 **词** 标记，渲染时由 dtEnHtml/dtCnHtml 转成 <b class="hl">。

级别来源优先级：
  1) 拓展/03_近义词/*.md 里的行版条目 `- 词【同|高|基】中文|辨析`（这是词库的采集规范）
  2) 找不到就留空 —— 不拿 ≈/≈?/≠ 硬映射，那两个维度不是一回事
"""
import io, json, os, re, glob, collections

ROOT = r"D:\软件实现\单词记忆软件"
SRC = os.path.join(ROOT, "拓展", "08_第一梯队_971词", "05_json", "第一批971_汇总.json")
SYN_DIR = os.path.join(ROOT, "拓展", "03_近义词")
OUT = os.path.join(ROOT, "改进", "_detail10.json")

PICK = ["state", "point", "sense", "value", "figure", "term", "course", "share", "trust", "respect"]

LV = {"high": "高频", "mid": "常用", "low": "生僻"}

RE_HEAD = re.compile(r"^##\s+([A-Za-z][A-Za-z' \-]*?)\s*(?:　|$)")
RE_ROW = re.compile(r"^-\s*([A-Za-z][A-Za-z' \-]*?)【([同高基反])】")


def load_rank():
    """从行版 md 建立 {主词: {近义词: 档次}}"""
    idx = collections.defaultdict(dict)
    n_file = 0
    for f in sorted(glob.glob(os.path.join(SYN_DIR, "*.md"))):
        cur = None
        hit = False
        for ln in io.open(f, encoding="utf-8"):
            ln = ln.rstrip("\n")
            m = RE_HEAD.match(ln)
            if m:
                cur = m.group(1).strip().lower()
                continue
            if not cur:
                continue
            m = RE_ROW.match(ln.strip())
            if m:
                idx[cur][m.group(1).strip().lower()] = m.group(2)
                hit = True
        if hit:
            n_file += 1
    return idx, n_file


RANK, nfile = load_rank()
print("行版 md（带【同/高/基】）文件数:", nfile, " 覆盖主词:", len(RANK))


def conv(x):
    w0 = x["word"].lower()
    senses = []
    for s in x.get("senses", []):
        ex = [{"en": e.get("en", ""), "zh": e.get("zh", "")}
              for e in s.get("egs", []) if e.get("en")]
        senses.append({
            "pos": s.get("pos", ""),
            "def": s.get("cn", ""),
            "freq": LV.get(s.get("level", ""), ""),
            "ex": ex,
        })
    ph = []
    for p in x.get("phrases", []):
        if not p.get("p"):
            continue
        ph.append({"en": p.get("p", ""), "cn": p.get("cn", ""), "eg": p.get("eg", "")})

    syns, seen = [], set()
    for s in x.get("senses", []):
        for y in s.get("syns", []):
            k = y.get("w", "")
            if not k or k.lower() in seen:
                continue
            seen.add(k.lower())
            syns.append({
                "word": k,
                "cn": y.get("cn", ""),
                "note": y.get("note", ""),
                "rank": RANK.get(w0, {}).get(k.lower(), ""),   # 同/高/基/反，缺则空
            })
    conf = []
    for c in x.get("confusables", []):
        conf.append({
            "words": " / ".join(c.get("words", [])),
            "note": c.get("key", ""),
            "tip": c.get("tip", ""),
        })
    return {"senses": senses, "phrases": ph, "synonyms": syns, "confuse": conf}


data = json.load(io.open(SRC, encoding="utf-8"))
byw = {x["word"].lower(): x for x in data}
out = {}
for w in PICK:
    x = byw.get(w)
    if not x:
        print("!! 缺词:", w)
        continue
    out[w] = conv(x)
    d = out[w]
    got_rank = sum(1 for s in d["synonyms"] if s["rank"])
    got_eg = sum(1 for p in d["phrases"] if p["eg"])
    print("%-8s 义项%d 例句%d | 短语%d(带例句%d) | 近义词%d(有档次%d) | 易混%d" % (
        w, len(d["senses"]), sum(len(s["ex"]) for s in d["senses"]),
        len(d["phrases"]), got_eg, len(d["synonyms"]), got_rank, len(d["confuse"])))

js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
io.open(OUT, "w", encoding="utf-8").write(js)
print("写出 %s  %.1f KB  %d 词" % (OUT, len(js.encode("utf-8")) / 1024, len(out)))
