# -*- coding: utf-8 -*-
"""校验 .ans 答案文件：字符总数必须等于对应批次的条目数，且只能是 同/高/基/反"""
import glob, os, re, sys

D = r"D:/软件实现/单词记忆软件/改进/_syn_q"
ok = True
for f in sorted(glob.glob(os.path.join(D, "*.ans"))):
    base = f[:-4] + ".txt"
    n = sum(1 for _ in open(base, encoding="utf-8")) if os.path.exists(base) else -1
    txt = open(f, encoding="utf-8").read()
    body = re.sub(r"\s", "", txt)
    bad = sorted(set(body) - set("同高基反"))
    flag = "OK" if (len(body) == n and not bad) else "!! "
    if flag != "OK":
        ok = False
    print("%s %s  答案 %d 条 / 待判 %d 条 %s" % (
        flag, os.path.basename(f), len(body), n, ("非法字符: " + "".join(bad)) if bad else ""))
print("全部一致" if ok else "有不一致，先修")
