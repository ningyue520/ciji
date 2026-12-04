#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把《拓展/02_例句》的**义项文本**抽成一个小补丁，供卡面/列表在例句库加载前使用。

为什么需要它：
  义项口径是「拓展（人工校对）优先、词库补齐」（见主程序 sensesOf），但 wordnote_eg.js
  有 2.9MB、带例句，是懒加载的。卡面在冷启动第一张就要显示释义，等不到它。
  于是只抽出 [词性, 义项文本]、去掉例句与等级，体积约 1/9，可以同步加载。

产出：下方中文释义版/源码/_sense_ext.js
  const WN_SENSE = { "mall": [["n.", "购物中心；林荫路"], …], … }

真相源仍是 拓展/02_例句/*.md → 先跑 _gen_ext_js.py，再跑本脚本。
用法： python 改进/_gen_sense_js.py [--check]
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "下方中文释义版", "源码")
EG = os.path.join(SRC, "wordnote_eg.js")
OUT = os.path.join(SRC, "_sense_ext.js")


def load_json(path):
    raw = open(path, encoding="utf-8").read()
    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


def main():
    eg = load_json(EG)
    out = {}
    n_sense = 0
    for word, groups in eg.items():
        rows = []
        for g in groups:
            if not isinstance(g, list) or len(g) < 2:
                continue
            text = str(g[1] or "").strip()
            if not text:
                continue
            rows.append([str(g[0] or "").strip(), text])
            n_sense += 1
        if rows:
            out[word.lower()] = rows

    body = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    js = ("/* 义项补丁：由 改进/_gen_sense_js.py 从 wordnote_eg.js 抽出，勿手改。\n"
          "   只含 [词性, 义项文本]；例句/等级仍在 wordnote_eg.js（详情页懒加载时用）。\n"
          "   作用：让卡面 / 全部单词列表在例句库到位前就能用上校对过的义项。 */\n"
          "const WN_SENSE = " + body + ";\n")

    if "--check" in sys.argv:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        print("一致" if old == js else "不一致，需要重跑")
        return

    open(OUT, "w", encoding="utf-8", newline="").write(js)
    print("词 %d，义项 %d，文件 %.0f KB" % (len(out), n_sense, os.path.getsize(OUT) / 1024))


if __name__ == "__main__":
    main()
