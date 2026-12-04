# -*- coding: utf-8 -*-
"""提取 高考/四级/六级/考研 的目标词，抓取权威英文例句（词性匹配）。
包含两块：
  A块：例句册已有条目、但义1全AI（缺真实例句）→ 追加权威句
  B块：词库有、例句册根本没有条目 → 标记 need_create，抓取时一并取例句，
       插入阶段据此从词库取音标/词性/中文新建条目
输出 改进/_supp_candidates.json：
  A: {word, file, yi1_def, pos, yi1_cn, anchor, en, en_pos, src, pos_match, need_review, skip}
  B: {word, need_create, phonetic, pos, yi1_cn, tags, en, en_pos, src, pos_match, need_review, skip}
同时写 改进/_supp_status.json（供 _supp_status.py 监控读取）：
  {start_epoch, start_iso, total}
用法：python _supp_build.py [LIMIT] [OUT]
特性：单进程、顺序抓取（防限流）；每词 try/except；每50词落盘；支持续跑（重启自动跳过已抓取词）。
"""
import re, glob, json, sys, time, os, subprocess, urllib.request, urllib.parse

BASE = r"D:\软件实现\单词记忆软件\拓展\02_例句"
LIB  = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词库数据.js"
OUT  = sys.argv[2] if len(sys.argv) > 2 else r"D:\软件实现\单词记忆软件\改进\_supp_candidates.json"
STATUS = r"D:\软件实现\单词记忆软件\改进\_supp_status.json"
PIDFILE = r"D:\软件实现\单词记忆软件\改进\_supp_pid.txt"
CORE = ("高考", "四级", "六级", "考研")   # 用户范围：四级别全覆盖
CORE_BOOK = {"gk": "高考", "cet4": "四级", "cet6": "六级", "ky": "考研"}
REAL = ("词典", "真题", "朗文", "牛津", "柯林斯")

POS_MAP = {
    "n": "noun", "v": "verb", "vi": "verb", "vt": "verb",
    "adj": "adjective", "adv": "adverb", "pron": "pronoun",
    "prep": "preposition", "conj": "conjunction", "num": "numeral",
    "int": "interjection", "art": "article",
}

def is_real(s):
    return any(s.strip().startswith(p) for p in REAL)

def parse_pos(deftext):
    m = re.match(r'^\s*\**义\s*1\**\s*[　 ]*(n|v|vi|vt|adj|adv|pron|prep|conj|num|int|art)\.', deftext)
    if m:
        return m.group(1)
    return None

def fetch_json(url, tries=4):
    last = None
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code in (429, 530, 503, 502):
                time.sleep(1.5 * (t + 1))
            else:
                return None
        except Exception as e:
            last = str(e)
            time.sleep(1.2 * (t + 1))
    return None

import re as _re
def _ex_ok(ex, w):
    """例句质量过滤：必须是带句末标点的完整句子，且含词头(含常见变形)。"""
    if not ex:
        return False
    ex = ex.strip()
    if len(ex) < 12:
        return False
    if ex[-1] not in ".?!":
        return False
    wl = w.lower()
    if _re.search(r'\b' + _re.escape(wl) + r'\w*\b', ex, _re.I):
        return True
    if wl.endswith('s') and _re.search(r'\b' + _re.escape(wl[:-1]) + r'\w*\b', ex, _re.I):
        return True
    if _re.search(r'\b' + _re.escape(wl) + r'(s|es|ed|ing|d)?\b', ex, _re.I):
        return True
    return False

def get_example(word, want_pos):
    url = "https://api.dictionaryapi.dev/api/v2/entries/en/" + urllib.parse.quote(word.lower())
    data = fetch_json(url, tries=2)
    if not isinstance(data, list) or not data:
        return None, None, False
    api_pos = POS_MAP.get(want_pos)
    best = None
    first_any = None
    for entry in data:
        for m in entry.get("meanings", []):
            mp = m.get("partOfSpeech", "")
            for d in m.get("definitions", []):
                ex = d.get("example")
                if ex and _ex_ok(ex, word):
                    if first_any is None:
                        first_any = (ex, mp)
                    if api_pos and mp == api_pos and best is None:
                        best = (ex, mp)
    if best:
        return best[0], best[1], True
    if first_any:
        return first_any[0], first_any[1], False   # 没匹配到词性，需复核
    return None, None, False

def select_targets():
    """扫描 02_例句，返回 高考/六级 且 义1 全AI 的目标词列表。"""
    files = sorted(glob.glob(BASE + "/*.md"))
    targets = []
    for f in files:
        if f.endswith("说明.md"):
            continue
        lines = open(f, encoding="utf-8").read().split("\n")
        cur = None
        for i, l in enumerate(lines):
            mh = re.match(r'^##\s+(\S+)', l)
            if mh:
                if cur:
                    targets.append(cur)
                tags = []
                for br in re.findall(r'\[([^\]]+)\]', l):
                    for t in re.split(r'[·/]', br):
                        t = t.strip()
                        if t:
                            tags.append(t)
                cur = {"word": mh.group(1), "file": f, "tags": tags,
                       "yi1_def": None, "yi1_real": False, "yi1_last_src": -1, "senses": []}
                continue
            ms = re.match(r'^\*\*义\s*(\d+)\*\*', l)
            if ms and cur is not None:
                cur["senses"].append({"idx": int(ms.group(1)), "real": False, "last_src": -1})
                if int(ms.group(1)) == 1:
                    cur["yi1_def"] = l
                continue
            if l.strip().startswith("- 源:") and cur and cur["senses"]:
                s = cur["senses"][-1]
                s["last_src"] = i
                if is_real(l.strip()[4:].strip()):
                    s["real"] = True
                if s["idx"] == 1:
                    cur["yi1_real"] = cur["yi1_real"] or s["real"]
                    cur["yi1_last_src"] = i
        if cur:
            targets.append(cur)
    sel = []
    for w in targets:
        if not any(t in CORE for t in w["tags"]):
            continue
        if w["yi1_real"]:
            continue
        if w["yi1_def"] is None or w["yi1_last_src"] < 0:
            continue
        pos = parse_pos(w["yi1_def"])
        yi1_cn = re.sub(r'^\s*\**义\s*1\**\s*[　 ]*(n|v|vi|vt|adj|adv|pron|prep|conj|num|int|art)\.\s*', '', w["yi1_def"])
        yi1_cn = re.sub(r'〔[^〕]*〕', '', yi1_cn).strip()
        sel.append({"word": w["word"], "file": w["file"], "tags": w["tags"],
                    "yi1_def": w["yi1_def"].strip(), "pos": pos, "yi1_cn": yi1_cn,
                    "anchor": w["yi1_last_src"]})
    return sel

# ---------- B块：词库有、例句册缺条目的考试词（待新建） ----------
def load_lib():
    """解析 词库数据.js，返回 word(小写)->{phonetic,pos,text,tags_display}"""
    t = open(LIB, encoding="utf-8").read()
    start = t.index("{")
    depth = 0; i = start; end = len(t)
    while i < len(t):
        if t[i] == "{": depth += 1
        elif t[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1; break
        i += 1
    BOOKS = json.loads(t[start:end])
    mp = {}
    for bk, disp in CORE_BOOK.items():
        for e in BOOKS.get(bk, []):
            if not isinstance(e, dict) or not e.get("word"):
                continue
            w = e["word"].lower()
            if w in mp:
                # 多书重复：合并标签展示
                if disp not in mp[w]["tags_display"]:
                    mp[w]["tags_display"].append(disp)
                continue
            pos = ""
            text = ""
            ms = e.get("meanings") or []
            if ms and isinstance(ms[0], dict):
                pos = (ms[0].get("pos") or "").strip().rstrip(".")
                text = (ms[0].get("text") or "").strip()
            mp[w] = {"phonetic": e.get("phonetic", ""), "pos": pos,
                     "text": text, "tags_display": [disp]}
    return mp

def select_new_entries(eg_words):
    """词库四级别里、例句册没有的词 → 待新建条目。"""
    lib = load_lib()
    out = []
    for w, info in lib.items():
        if w in eg_words:
            continue
        out.append({"word": w, "need_create": True,
                    "phonetic": info["phonetic"], "pos": info["pos"],
                    "yi1_cn": info["text"], "tags": info["tags_display"]})
    return out

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    # 单实例锁：防止重复进程抢接口/写同一文件（此前因此反复变慢）
    if os.path.exists(PIDFILE):
        try:
            old = int((open(PIDFILE).read().strip() or "0"))
        except Exception:
            old = 0
        if old:
            try:
                out = subprocess.run(["tasklist", "/FI", f"PID eq {old}"],
                                    capture_output=True, text=True, timeout=10).stdout
                if str(old) in out:
                    print(f"已有实例在运行 (pid={old})，本进程退出以避免重复抓取。")
                    sys.exit(0)
            except Exception:
                pass
        try: os.remove(PIDFILE)
        except Exception: pass
    a_sel = select_targets()
    # 例句册已有词（用于 B块 排除：只在词库有、例句册没有的词里建新条目）
    eg_words = set()
    for f in glob.glob(BASE + "/*.md"):
        if f.endswith("说明.md"):
            continue
        for l in open(f, encoding="utf-8"):
            mh = re.match(r'^##\s+(\S+)', l)
            if mh:
                eg_words.add(mh.group(1).lower())
    b_sel = select_new_entries(eg_words)
    sel = a_sel + b_sel
    total = len(sel)
    print(f"目标词总数: {total}  (A块已有条目补句={len(a_sel)}, B块新建条目={len(b_sel)})")
    # 续跑：成功词直接保留；未成功的(530等)留到本轮重试，避免白等服务器过载
    cands = []
    if os.path.exists(OUT):
        try:
            ex = json.load(open(OUT, encoding="utf-8"))
            succ = [r for r in ex if r.get("en") is not None]
            skip_words = {r.get("word") for r in ex if r.get("en") is None and r.get("word")}
            cands = succ
            if succ:
                print(f"检测到已有进度：成功 {len(succ)} 个，将重试未成功的 {len(skip_words)} 个")
        except Exception:
            pass
    sel = [s for s in sel if s["word"] not in {r.get("word") for r in cands}]
    if limit:
        sel = sel[:limit]
    # 写状态文件（供监控脚本读取）
    st = {"start_epoch": time.time(),
          "start_iso": time.strftime("%Y-%m-%d %H:%M:%S"),
          "total": total, "pid": os.getpid(), "last_heartbeat": time.time(), "done": 0}
    json.dump(st, open(STATUS, "w", encoding="utf-8"), ensure_ascii=False)
    open(PIDFILE, "w").write(str(st["pid"]))
    skip = 0
    for n, s in enumerate(sel, 1):
        try:
            en, en_pos, matched = get_example(s["word"], s["pos"])
        except Exception as e:
            en, en_pos, matched = None, None, False
            print(f"  ! 异常 {s['word']}: {e}")
        rec = dict(s)
        rec["en"] = en
        rec["en_pos"] = en_pos
        rec["pos_match"] = matched
        if en is None:
            rec["skip"] = True
            rec["need_review"] = False
            rec["src"] = None
            skip += 1
        else:
            rec["skip"] = False
            rec["need_review"] = (not matched)
            rec["src"] = "词典"
        cands.append(rec)
        if n % 25 == 0 or n == len(sel):
            print(f"  {n}/{len(sel)}  done, skip={skip}")
        if n % 5 == 0:    # 心跳：每5词更新状态(供监控判断存活，不依赖 ps)
            st["last_heartbeat"] = time.time()
            st["done"] = len(cands)
            json.dump(st, open(STATUS, "w", encoding="utf-8"), ensure_ascii=False)
        if n % 50 == 0:   # 每50词落盘一次，防崩溃丢进度
            json.dump(cands, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        time.sleep(0.12)
    json.dump(cands, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    st["last_heartbeat"] = time.time()
    st["done"] = len(cands)
    st["finished"] = True
    json.dump(st, open(STATUS, "w", encoding="utf-8"), ensure_ascii=False)
    try: os.remove(PIDFILE)
    except Exception: pass
    print(f"写出 {len(cands)} 条 -> {OUT}")
    print(f"其中 skip(无例句)={skip}, need_review(词性待核)={sum(1 for c in cands if c.get('need_review'))}")

if __name__ == "__main__":
    main()
