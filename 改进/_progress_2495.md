# 例句「重要义真实化」进度单（2026-10-25）

## 做法
- 目标：给 2495 个"重要义（义1/high）只有 AI 例句"的词，**增加真实词典例句**（只增不删，AI整理保留）。
- 来源：`_supp_candidates.json`（Wiktionary 真实词典例句，100% 词典源，无 AI 仿写）。
- 中文：逐条由我翻译 + 双加粗（英文加粗词头、中文加粗对应义），候选原本不含中文。
- 插入：ADDITIVE 插到义1块末（`_ins_v2.py`），保留原有 AI 例句；再 `_gen_ext_js.py` 重生成 `wordnote_eg.js`。

## 进度（实时）
- ✅ 已入库真实词典例句：**183 条**（分批 15 + 57 + 54 + 57）
- 例句册总句数：18135 → **18303**
- 已处理词：191（183 入库 + 8 错义剔除）
- 剩余 OK 可插：≈ **495 条**（继续按 ~55/批推进）

## 错义剔除（词性匹配但义项不匹配，不能进义1，共 8 个）
crust / commute / dumpling / fuse / goods / giraffe / inflation / love

## 证据（information 义1，改动后原文）
```
**义 1**　n. 信息〔high〕
- EN: The website offers useful **information** about trains...   - 源: AI整理
- EN: For further **information**, please call our office...       - 源: AI整理
- EN: I need some more **information** about this issue.          - 源: 词典   ← 新增
- ZH: 我需要关于这个问题的更多**信息**。                        - 源: 词典
```
→ 原有 2 句 AI 原样保留，末尾新增 1 句真实词典例句（双加粗、源=词典）。

## 未动的部分（后续）
- 180 个 `need_review`（词性与义1不完全匹配）：逐条判断可否用，部分可加。
- 1706 个 `skip`（Wiktionary 真无例句）：客观升不了，维持 AI 标注。

## 说明
- 改动只在 `拓展/02_例句/*.md`（md 是唯一真相源，外层 git 跟踪）；`源码/wordnote_eg.js` 由脚本重生成。
- 尚未打包 APK（用户未要求）；需出包时 repack prod 基底 + 同步 assets。
