# -*- coding: utf-8 -*-
"""用权威不规则表反查：数据里被当成「规则」处理的错词。"""
import re, glob

# 权威不规则动词（对照 englisch-hilfen 完整表 + OALD）
def alts(x):
    """`got/gotten` → {got, gotten}"""
    return {t.strip().lower() for t in str(x).replace(" ", "").split("/") if t.strip()}


IRR = {
    "be": ("was/were", "been"), "bear": ("bore", "borne"), "beat": ("beat", "beaten"),
    "become": ("became", "become"), "begin": ("began", "begun"), "bend": ("bent", "bent"),
    "bet": ("bet", "bet"), "bid": ("bid", "bid"), "bind": ("bound", "bound"),
    "bite": ("bit", "bitten"), "bleed": ("bled", "bled"), "blow": ("blew", "blown"),
    "break": ("broke", "broken"), "breed": ("bred", "bred"), "bring": ("brought", "brought"),
    "broadcast": ("broadcast", "broadcast"), "build": ("built", "built"),
    "burn": ("burnt/burned", "burnt/burned"), "burst": ("burst", "burst"),
    "buy": ("bought", "bought"), "cast": ("cast", "cast"), "catch": ("caught", "caught"),
    "choose": ("chose", "chosen"), "cling": ("clung", "clung"), "come": ("came", "come"),
    "cost": ("cost", "cost"), "creep": ("crept", "crept"), "cut": ("cut", "cut"),
    "deal": ("dealt", "dealt"), "dig": ("dug", "dug"), "dive": ("dived", "dived"),
    "do": ("did", "done"), "draw": ("drew", "drawn"),
    "dream": ("dreamt/dreamed", "dreamt/dreamed"), "drink": ("drank", "drunk"),
    "drive": ("drove", "driven"), "eat": ("ate", "eaten"), "fall": ("fell", "fallen"),
    "feed": ("fed", "fed"), "feel": ("felt", "felt"), "fight": ("fought", "fought"),
    "find": ("found", "found"), "flee": ("fled", "fled"), "fling": ("flung", "flung"),
    "fly": ("flew", "flown"), "forbid": ("forbade", "forbidden"),
    "forecast": ("forecast", "forecast"), "forget": ("forgot", "forgotten"),
    "forgive": ("forgave", "forgiven"), "forsake": ("forsook", "forsaken"),
    "freeze": ("froze", "frozen"), "get": ("got", "got/gotten"), "give": ("gave", "given"),
    "grind": ("ground", "ground"), "go": ("went", "gone"), "grow": ("grew", "grown"),
    "hang": ("hung/hanged", "hung/hanged"), "have": ("had", "had"),
    "hear": ("heard", "heard"), "hide": ("hid", "hidden"), "hit": ("hit", "hit"),
    "hold": ("held", "held"), "hurt": ("hurt", "hurt"), "keep": ("kept", "kept"),
    "kneel": ("knelt/kneeled", "knelt/kneeled"), "know": ("knew", "known"),
    "lay": ("laid", "laid"), "lead": ("led", "led"), "lean": ("leant/leaned", "leant/leaned"),
    "leap": ("leapt/leaped", "leapt/leaped"), "learn": ("learnt/learned", "learnt/learned"),
    "leave": ("left", "left"), "lend": ("lent", "lent"), "let": ("let", "let"),
    "lie": ("lay/lied", "lain/lied"), "light": ("lit/lighted", "lit/lighted"),
    "lose": ("lost", "lost"), "make": ("made", "made"), "mean": ("meant", "meant"),
    "meet": ("met", "met"), "mistake": ("mistook", "mistaken"),
    "mow": ("mowed", "mown/mowed"), "overcome": ("overcame", "overcome"),
    "overtake": ("overtook", "overtaken"), "pay": ("paid", "paid"),
    "prove": ("proved", "proven/proved"), "put": ("put", "put"), "quit": ("quit", "quit"),
    "read": ("read", "read"), "rid": ("rid", "rid"), "ride": ("rode", "ridden"),
    "ring": ("rang", "rung"), "rise": ("rose", "risen"), "run": ("ran", "run"),
    "saw": ("sawed", "sawn/sawed"), "say": ("said", "said"), "see": ("saw", "seen"),
    "seek": ("sought", "sought"), "sell": ("sold", "sold"), "send": ("sent", "sent"),
    "set": ("set", "set"), "sew": ("sewed", "sewn/sewed"), "shake": ("shook", "shaken"),
    "shear": ("sheared", "shorn/sheared"), "shed": ("shed", "shed"),
    "shine": ("shone/shined", "shone/shined"), "shoot": ("shot", "shot"),
    "show": ("showed", "shown/showed"), "shrink": ("shrank/shrunk", "shrunk"),
    "shut": ("shut", "shut"), "sing": ("sang", "sung"), "sink": ("sank", "sunk"),
    "sit": ("sat", "sat"), "slay": ("slew", "slain"), "sleep": ("slept", "slept"),
    "slide": ("slid", "slid"), "sling": ("slung", "slung"), "slink": ("slunk", "slunk"),
    "slit": ("slit", "slit"), "smell": ("smelt/smelled", "smelt/smelled"),
    "sneak": ("sneaked/snuck", "sneaked/snuck"), "sow": ("sowed", "sown/sowed"),
    "speak": ("spoke", "spoken"), "speed": ("sped/speeded", "sped/speeded"),
    "spell": ("spelt/spelled", "spelt/spelled"), "spend": ("spent", "spent"),
    "spill": ("spilt/spilled", "spilt/spilled"), "spin": ("spun", "spun"),
    "spit": ("spat", "spat"), "split": ("split", "split"),
    "spoil": ("spoilt/spoiled", "spoilt/spoiled"), "spread": ("spread", "spread"),
    "spring": ("sprang", "sprung"), "stand": ("stood", "stood"),
    "steal": ("stole", "stolen"), "stick": ("stuck", "stuck"), "sting": ("stung", "stung"),
    "stink": ("stank/stunk", "stunk"), "stride": ("strode", "stridden"),
    "strike": ("struck", "struck"), "string": ("strung", "strung"),
    "strive": ("strove", "striven"), "swear": ("swore", "sworn"),
    "sweep": ("swept", "swept"), "swell": ("swelled", "swollen/swelled"),
    "swim": ("swam", "swum"), "swing": ("swung", "swung"), "take": ("took", "taken"),
    "teach": ("taught", "taught"), "tear": ("tore", "torn"), "tell": ("told", "told"),
    "think": ("thought", "thought"), "thrive": ("throve/thrived", "thrived"),
    "throw": ("threw", "thrown"), "thrust": ("thrust", "thrust"),
    "tread": ("trod", "trodden/trod"), "understand": ("understood", "understood"),
    "undertake": ("undertook", "undertaken"), "uphold": ("upheld", "upheld"),
    "upset": ("upset", "upset"), "wake": ("woke", "woken"), "wear": ("wore", "worn"),
    "weave": ("wove", "woven"), "weep": ("wept", "wept"), "wet": ("wet/wetted", "wet/wetted"),
    "win": ("won", "won"), "wind": ("wound", "wound"), "withdraw": ("withdrew", "withdrawn"),
    "withhold": ("withheld", "withheld"), "withstand": ("withstood", "withstood"),
    "wring": ("wrung", "wrung"), "write": ("wrote", "written"),
    # ---- 2026-10-25 复核补：复合词与漏项（原先表里没有，导致【B】段一片假报）----
    "undergo": ("underwent", "undergone"), "oversee": ("oversaw", "overseen"),
    "overthrow": ("overthrew", "overthrown"), "undertake": ("undertook", "undertaken"),
    "undo": ("undid", "undone"), "awake": ("awoke", "awoken"),
    "arise": ("arose", "arisen"), "abide": ("abided/abode", "abided/abode"),
    "foresee": ("foresaw", "foreseen"), "foretell": ("foretold", "foretold"),
    "mislead": ("misled", "misled"), "misread": ("misread", "misread"),
    "misspell": ("misspelled/misspelt", "misspelled/misspelt"),
    "rebuild": ("rebuilt", "rebuilt"), "repay": ("repaid", "repaid"),
    "retell": ("retold", "retold"), "rewrite": ("rewrote", "rewritten"),
    "recast": ("recast", "recast"), "rerun": ("reran", "rerun"),
    "input": ("input/inputted", "input/inputted"), "offset": ("offset", "offset"),
    "preset": ("preset", "preset"), "sublet": ("sublet", "sublet"),
    "upset": ("upset", "upset"), "shed": ("shed", "shed"),
    "slit": ("slit", "slit"), "spread": ("spread", "spread"),
    "sting": ("stung", "stung"), "stink": ("stank", "stunk"),
    "thrust": ("thrust", "thrust"), "uphold": ("upheld", "upheld"),
    "withstand": ("withstood", "withstood"), "wring": ("wrung", "wrung"),
    "babysit": ("babysat", "babysat"), "bust": ("bust", "bust"),
    "outgrow": ("outgrew", "outgrown"), "overdo": ("overdid", "overdone"),
    "overeat": ("overate", "overeaten"), "overgrow": ("overgrew", "overgrown"),
    "sneak": ("sneaked/snuck", "sneaked/snuck"),
    "thrive": ("thrived/throve", "thrived/thriven"),
}

base = {}
for line in open(r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md", encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) >= 5:
        base.setdefault(p[0].strip().lower(), p[4].strip())

rows = []
for path in sorted(glob.glob(r"D:/软件实现/单词记忆软件/拓展/05_屈折变化/*.md")):
    txt = open(path, encoding="utf-8").read()
    for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
        lines = blk.split("\n")
        head = lines[0].split("　")[0].strip()
        kind = flag = None
        for ln in lines[1:]:
            m = re.match(r"^\*\*(.+?)\*\*〔(.+?)〕", ln)
            if m:
                kind, flag = m.group(1).strip(), m.group(2).strip(); continue
            if ln.startswith("|") and kind == "动词三态":
                c = [x.strip() for x in ln.strip("|").split("|")]
                if len(c) == 5 and c[0] not in ("原形",) and not set("".join(c)) <= set("-: "):
                    rows.append((head, flag, c)); kind = None

print("动词三态行 %d" % len(rows))
wrong_rule = []
for w, flag, c in rows:
    lw = w.lower()
    if lw in IRR and flag == "规则":
        # ⚠ 原先只要「在表里 + 数据标规则」就报 —— dive 的权威形式本来就是 dived，
        #   照样被报成错。必须比对形式，对得上就是对的（规则/不规则只是标签）。
        if not (alts(c[1]) & alts(IRR[lw][0])) or not (alts(c[2]) & alts(IRR[lw][1])):
            wrong_rule.append((w, c[1], c[2], IRR[lw]))
    elif lw in IRR and flag == "不规则":
        # 已在表里的，核对值
        pass
print("\n【A】被当作『规则』但实际是不规则动词：%d 条" % len(wrong_rule))
for w, past, pp, ref in wrong_rule:
    print("   %-12s 数据 %-12s/%-12s 应为 %s/%s" % (w, past, pp, ref[0], ref[1]))

print("\n【B】标了『不规则』但表里没有（会走规则分支却标不规则）")
print("    ", [w for w, f, c in rows if f == "不规则" and w.lower() not in IRR][:20])

# 规则动词里，过去式拼写可疑（词尾变化不是 +ed/+d/+ied）
print("\n【C】规则动词里过去式不像规则变化的")
odd = [(w, c[1], c[2], c[3]) for w, f, c in rows if f == "规则" and w.lower() not in IRR
       and not (c[1].endswith("ed"))]
print("   ", len(odd), odd[:25])
