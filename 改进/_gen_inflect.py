# -*- coding: utf-8 -*-
"""
生成「屈折变化」md 数据（第一部分）。
解析 拓展/00_基础词条/00_基础词条_全量.md，
对动词输出三态（过去式/过去分词/现在分词/三单），对名词输出复数。
不规则用内嵌表，规则用启发式引擎；规则变化弱标记为「规则」，不规则标记「不规则」。
输出到 拓展/05_屈折变化/<分片>.md。

用法：python _gen_inflect.py
"""
import re, os, json

BASE = r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md"
OUTDIR = r"D:/软件实现/单词记忆软件/拓展/05_屈折变化"

# ---------- 不规则动词表：base -> (past, past_part) ----------
# 两可形式（英式/美式、-t/-ed 并存）用 "a/b" 写法，前端照原样显示，不判错。
# 校对依据：englisch-hilfen 完整不规则表 + OALD（2026-10-25 复核）
IRREG_VERBS = {
    "be": ("was/were", "been"), "bear": ("bore", "borne"), "beat": ("beat", "beaten"),
    "become": ("became", "become"), "begin": ("began", "begun"), "bend": ("bent", "bent"),
    "bet": ("bet", "bet"), "bid": ("bid", "bid"), "bite": ("bit", "bitten"),
    "blow": ("blew", "blown"), "break": ("broke", "broken"), "bring": ("brought", "brought"),
    "build": ("built", "built"), "burn": ("burnt/burned", "burnt/burned"), "buy": ("bought", "bought"),
    "catch": ("caught", "caught"), "choose": ("chose", "chosen"), "come": ("came", "come"),
    "cost": ("cost", "cost"), "cut": ("cut", "cut"), "deal": ("dealt", "dealt"),
    "do": ("did", "done"), "draw": ("drew", "drawn"), "dream": ("dreamt/dreamed", "dreamt/dreamed"),
    "drink": ("drank", "drunk"), "drive": ("drove", "driven"), "eat": ("ate", "eaten"),
    "fall": ("fell", "fallen"), "feed": ("fed", "fed"), "feel": ("felt", "felt"),
    "fight": ("fought", "fought"), "find": ("found", "found"), "fly": ("flew", "flown"),
    "forbid": ("forbade", "forbidden"), "forget": ("forgot", "forgotten"),
    "forgive": ("forgave", "forgiven"), "freeze": ("froze", "frozen"),
    "get": ("got", "got/gotten"),
    "give": ("gave", "given"), "go": ("went", "gone"), "grow": ("grew", "grown"),
    "hang": ("hung/hanged", "hung/hanged"), "have": ("had", "had"), "hear": ("heard", "heard"),
    "hide": ("hid", "hidden"), "hit": ("hit", "hit"), "hold": ("held", "held"),
    "hurt": ("hurt", "hurt"), "keep": ("kept", "kept"), "know": ("knew", "known"),
    "lay": ("laid", "laid"), "lead": ("led", "led"), "lean": ("leant/leaned", "leant/leaned"),
    "learn": ("learnt/learned", "learnt/learned"), "leave": ("left", "left"), "lend": ("lent", "lent"),
    "let": ("let", "let"), "lie": ("lay/lied", "lain/lied"), "light": ("lit/lighted", "lit/lighted"),
    "lose": ("lost", "lost"), "make": ("made", "made"), "mean": ("meant", "meant"),
    "meet": ("met", "met"), "pay": ("paid", "paid"), "put": ("put", "put"),
    "read": ("read", "read"), "ride": ("rode", "ridden"), "ring": ("rang", "rung"),
    "rise": ("rose", "risen"), "run": ("ran", "run"), "say": ("said", "said"),
    "see": ("saw", "seen"), "seek": ("sought", "sought"), "sell": ("sold", "sold"),
    "send": ("sent", "sent"), "set": ("set", "set"), "shake": ("shook", "shaken"),
    "shoot": ("shot", "shot"), "show": ("showed", "shown"), "shut": ("shut", "shut"),
    "sing": ("sang", "sung"), "sink": ("sank", "sunk"), "sit": ("sat", "sat"),
    "sleep": ("slept", "slept"), "speak": ("spoke", "spoken"), "spend": ("spent", "spent"),
    "stand": ("stood", "stood"), "steal": ("stole", "stolen"), "stick": ("stuck", "stuck"),
    "swim": ("swam", "swum"), "take": ("took", "taken"), "teach": ("taught", "taught"),
    "tear": ("tore", "torn"), "tell": ("told", "told"), "think": ("thought", "thought"),
    "throw": ("threw", "thrown"), "understand": ("understood", "understood"),
    "wake": ("woke", "woken"), "wear": ("wore", "worn"), "win": ("won", "won"),
    "write": ("wrote", "written"),
    # 六级 / 考研 常见
    "arise": ("arose", "arisen"), "awake": ("awoke", "awoken"),
    "bind": ("bound", "bound"), "breed": ("bred", "bred"), "cast": ("cast", "cast"),
    "cling": ("clung", "clung"), "creep": ("crept", "crept"), "dig": ("dug", "dug"),
    "flee": ("fled", "fled"), "fling": ("flung", "flung"), "forecast": ("forecast", "forecast"),
    "grind": ("ground", "ground"), "kneel": ("knelt/kneeled", "knelt/kneeled"),
    "leap": ("leapt/leaped", "leapt/leaped"),
    "mistake": ("mistook", "mistaken"), "mow": ("mowed", "mown/mowed"), "overcome": ("overcame", "overcome"),
    "overtake": ("overtook", "overtaken"), "prove": ("proved", "proven/proved"), "rid": ("rid", "rid"),
    "saw": ("sawed", "sawn/sawed"), "sew": ("sewed", "sewn/sewed"), "shake": ("shook", "shaken"),
    "shine": ("shone/shined", "shone/shined"), "shrink": ("shrank/shrunk", "shrunk"), "slay": ("slew", "slain"),
    "slide": ("slid", "slid"), "sling": ("slung", "slung"), "slink": ("slunk", "slunk"),
    "smell": ("smelt/smelled", "smelt/smelled"), "sow": ("sowed", "sown/sowed"),
    "spell": ("spelt/spelled", "spelt/spelled"),
    "spill": ("spilt/spilled", "spilt/spilled"), "spin": ("spun", "spun"), "spit": ("spat", "spat"),
    "split": ("split", "split"), "spoil": ("spoilt/spoiled", "spoilt/spoiled"), "spring": ("sprang", "sprung"),
    "stride": ("strode", "stridden"), "strike": ("struck", "struck"), "string": ("strung", "strung"),
    "strive": ("strove", "striven"), "swear": ("swore", "sworn"), "sweep": ("swept", "swept"),
    "swell": ("swelled", "swollen"), "swing": ("swung", "swung"), "tear": ("tore", "torn"),
    "tread": ("trod", "trodden"), "undertake": ("undertook", "undertaken"), "weave": ("wove", "woven"),
    "weep": ("wept", "wept"), "wind": ("wound", "wound"), "wring": ("wrung", "wrung"),
    "withdraw": ("withdrew", "withdrawn"), "withhold": ("withheld", "withheld"),
    "undo": ("undid", "undone"), "upset": ("upset", "upset"),
    # 2026-10-25 复核补漏：以下 15 个词原先被规则引擎误算成 bleeded / spreaded /
    # shedded / stinged / upholded / withholded… 全部按权威表改正
    "bleed": ("bled", "bled"), "broadcast": ("broadcast", "broadcast"),
    "burst": ("burst", "burst"), "forsake": ("forsook", "forsaken"),
    "quit": ("quit", "quit"), "shed": ("shed", "shed"),
    "shear": ("sheared", "shorn/sheared"), "slit": ("slit", "slit"),
    "speed": ("sped/speeded", "sped/speeded"), "spread": ("spread", "spread"),
    "sting": ("stung", "stung"), "thrust": ("thrust", "thrust"),
    "uphold": ("upheld", "upheld"), "wet": ("wet/wetted", "wet/wetted"),
    "withstand": ("withstood", "withstood"),
    # ⚠ 2026-10-25 复核（按用户教材 4/8~7/8 页）补：复合词不会自动继承根词的不规则，
    #   原先全部走 -ed 规则，产出 undergood / rebuilded / misleaded / repayed /
    #   retelled / foreseed / overthrowed / rewrited / inputed / offseted。
    "undergo": ("underwent", "undergone"), "oversee": ("oversaw", "overseen"),
    "overtake": ("overtook", "overtaken"), "overthrow": ("overthrew", "overthrown"),
    "undertake": ("undertook", "undertaken"), "undo": ("undid", "undone"),
    "rebuild": ("rebuilt", "rebuilt"), "mislead": ("misled", "misled"),
    "repay": ("repaid", "repaid"), "retell": ("retold", "retold"),
    "foretell": ("foretold", "foretold"), "foresee": ("foresaw", "foreseen"),
    "rewrite": ("rewrote", "rewritten"), "misread": ("misread", "misread"),
    "misspell": ("misspelled/misspelt", "misspelled/misspelt"),
    "outgrow": ("outgrew", "outgrown"), "overgrow": ("overgrew", "overgrown"),
    "overdo": ("overdid", "overdone"), "overeat": ("overate", "overeaten"),
    "abide": ("abided/abode", "abided/abode"), "babysit": ("babysat", "babysat"),
    "bust": ("bust", "bust"), "recast": ("recast", "recast"),
    "rerun": ("reran", "rerun"), "reset": ("reset", "reset"),
    "sublet": ("sublet", "sublet"), "stink": ("stank", "stunk"),
    "sculpt": ("sculpted", "sculpted"), "wring": ("wrung", "wrung"),
    # 过去式=原形（教材标「不变」）
    "input": ("input/inputted", "input/inputted"), "offset": ("offset", "offset"),
    "preset": ("preset", "preset"),
}

# 第三人称单数不规则
IRREG_3RD = {"be": "is", "have": "has", "do": "does", "go": "goes"}

# 现在分词特殊（去 ie->y 等由规则处理；be 的 ing 为 being）
IRREG_ING = {"be": "being"}

# ---------- 不规则复数表：singular -> plural ----------
IRREG_PLURALS = {
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "ox": "oxen", "foot": "feet", "tooth": "teeth", "goose": "geese",
    "mouse": "mice", "louse": "lice",
    "analysis": "analyses", "basis": "bases", "crisis": "crises", "thesis": "theses",
    "hypothesis": "hypotheses", "oasis": "oases", "parenthesis": "parentheses",
    "synopsis": "synopses", "diagnosis": "diagnoses",
    "phenomenon": "phenomena", "criterion": "criteria", "datum": "data",
    "medium": "media", "bacterium": "bacteria", "curriculum": "curricula",
    "stratum": "strata", "stimulus": "stimuli", "focus": "foci", "radius": "radii",
    "index": "indices", "appendix": "appendices", "matrix": "matrices",
    "leaf": "leaves", "loaf": "loaves", "wife": "wives", "knife": "knives",
    "life": "lives", "wolf": "wolves", "shelf": "shelves", "half": "halves",
    "calf": "calves", "self": "selves", "thief": "thieves", "sheaf": "sheaves",
    "wharf": "wharves", "scarf": "scarves", "elf": "elves", "dwarf": "dwarves",
    "potato": "potatoes", "tomato": "tomatoes", "hero": "heroes", "echo": "echoes",
    "torpedo": "torpedoes", "veto": "vetoes", "volcano": "volcanoes",
    "cactus": "cacti", "fungus": "fungi", "nucleus": "nuclei", "syllabus": "syllabi",
    "deer": "deer", "sheep": "sheep", "fish": "fish", "series": "series",
    "species": "species", "aircraft": "aircraft", "offspring": "offspring",
    "means": "means", "crossroads": "crossroads",
    # 2026-10-25 复核补漏：axis 原先走规则得 axises（硬错）；motto/bureau/plateau/
    # formula 的拉丁/法语复数更常见，一并显式列出
    "axis": "axes", "motto": "mottoes", "bureau": "bureaus/bureaux",
    "plateau": "plateaus/plateaux", "formula": "formulas/formulae",
    # 希腊/拉丁 -is → -es（原先走规则得 emphasises / synthesises，全是错的）
    "emphasis": "emphases", "synthesis": "syntheses", "paralysis": "paralyses",
    "ellipsis": "ellipses",
    # 单复同形
    "bourgeois": "bourgeois",
    # 2026-10-25 AGID 核对补漏：grandchild 走规则得 grandchilds（应为 grandchildren，
    # 复合词要继承 child 的不规则复数）；passerby 得 passerbies（应为 passersby）。
    "grandchild": "grandchildren", "passerby": "passersby",
}

# -man 结尾的复合词变 -men（policeman→policemen），但这几个是规则 +s：
# human / German / Roman 不是「某国/某职业的人」构词；walkman 是商标，习惯写 walkmans
MAN_KEEP = {"human", "german", "roman", "walkman", "shaman", "caiman", "talisman"}

# 不可数名词（mass noun）：不生成复数，只出「不可数」说明。
# 只收「任何场合都不加 -s」的硬不可数；像 water/coffee/glass 这类可转义的
# （waters 水域 / two coffees / glasses 眼镜）仍按可数处理，避免把对的判成错。
UNCOUNT_NOUN = set("""advice furniture information equipment homework housework knowledge
baggage luggage clothing machinery poetry jewelry jewellery software hardware feedback
news music weather progress traffic rubbish garbage trash
happiness sadness anger courage patience honesty wealth health strength
bread rice money sugar salt wool cotton scenery transport electricity
tobacco evidence research tuberculosis tennis inertia propaganda pneumonia saliva
algebra anemia anaemia hysteria cocoa behalf mischief strife wildlife
momentum petroleum calcium sodium uranium radium opium aluminium aluminum
media
water juice lemonade meat pork snow smoke hair beef ice air milk flour tea
blood energy gold wind fog cheese oil butter coffee chocolate yoghurt
beddings
""".split())
# ⚠ 2026-10-25 按教材「常见不可数名词」清单补了 27 个（见 改进/权威核对表/fix_nouns.tsv D 段）。
#   教材也列了但**故意不收**的 5 个：paper（论文/报纸/证件）、work（作品/工程）、
#   exercise（练习/作业）、wood（树林）、sand（沙滩）—— 这几个在大纲释义里本身带可数义项，
#   强标不可数反而会把对的判成错。这条取舍写进了交接文档。

# 学科名：以 -ics / -s 结尾，本身就是不可数单数概念，加 -es 是硬错（physicses）
SUBJECT_UNCOUNT = set("""athletics economics electronics ethics genetics gymnastics
logistics mathematics maths mechanics optics physics politics statistics tactics
linguistics""".split())

# 只有复数形式、没有单数用法的名词（clothes / goods / jeans…）：
# 输出「—（仅用复数）」，绝不加 -es。
PLURAL_ONLY_NOUN = set("""scissors trousers amends bedclothes chopsticks clothes chips customs
credentials earnings goods grants grandparents jeans odds pants pyjamas remains
regards repairs refreshments souvenirs scores shorts sunglasses surroundings
outskirts police elect""".split())

# 单复数同形（works 工厂／corps 军团／headquarters 司令部）：单数=复数
SAME_FORM_NOUN = {"works", "corps", "headquarters"}

# 词性其实是副词（downstairs / outdoors / upstairs），名词复数表整块不出
ADV_NO_NOUN = {"downstairs", "outdoors", "upstairs"}

# ⚠ 2026-10-25：00_基础词条 里有个词头本身就是复数形（beddings，音标是 bedding 的），
#   原样过引擎会产出 beddingsed / beddingsing / beddingses 三个不存在的词。
#   这类词头不给动词三态（它是名词，不是动词），复数按不可数处理。
#   lightning 同理：词库标了 vi.「打闪」，但真实英语里几乎不作动词，
#   规则会产出 lightninging，AGID 明确给 lightning（不变）。整块不出更稳妥。
NOT_A_LEMMA = {"beddings", "lightning"}

# -ch 但读 /k/ 的名词，复数加 -s 不加 -es（stomachs / epochs / monarchs / biotechs）
CH_K = set("""stomach epoch monarch biotech tech eunuch oligarch patriarch matriarch
hierarch""".split())

# o 结尾 +es 的（其余 o 结尾 +s）
# ⚠ 2026-10-25 补 negro / go：negro 指人有生命，教材按「有生命 +es」；
#   go 作名词（轮到的机会）复数固定 goes，不是 gos。
O_ES = {"potato","tomato","hero","echo","torpedo","veto","volcano","mosquito","tornado","embargo","domino","cargo","mango","buffalo","zero","negro","go"}
# f/fe 结尾变 ves 的（f 结尾部分；bookshelf 这类复合词也要单列）
F_VES = {"leaf","loaf","wharf","scarf","dwarf","elf","bookshelf","self","half","calf","shelf","wolf","thief","sheaf"}
FE_VES = {"knife","wife","life","half","calf","self","shelf","wolf","thief","sheaf","housewife"}

# 双写结尾的多音节动词（重音在末音节才会双写）
# ⚠ 2026-10-25 复核剔除 limit / target —— 重音在首音节（LIM-it / TAR-get），
#   不该双写；原先误入此表，产出 limitted / targetted，是公认拼写错误。
#   仍留在表里的 cancel / travel / label / model / total / focus 属英式双写惯例
#   （cancelled / travelled），美式单写也可，两可均不算错。
POLY_DOUBLE = {
    "occur","prefer","refer","defer","infer","transfer","confer","recur","deter",
    "admit","permit","commit","omit","submit","transmit","remit","emit",
    "control","patrol","cancel","marvel","equal","quarrel","signal","model","parcel",
    "dial","fuel","kidnap","program","worship","handicap","focus",
    "travel","label","total",
    # ⚠ 2026-10-25 复核（教材 4/8~7/8 页）：重音在末音节的双/多音节词必须双写，
    #   原先不在表里 → 产出 upseted / forbid（ing 得 forbid ing→forbiding）/
    #   begining / forgoting / equiped / regreted / panicced / picniccing /
    #   compeled / expeled / repelled 之类的错拼。
    #   单音节的 upset / begin / forget 走 count_syllables==1 分支本来就会双写，
    #   列进来是为了防止音节计数器把它们算成 2 音节。
    "upset","forbid","begin","forget","equip","regret","panic","picnic",
    "compel","expel","repel","propel","rebel","excel","incur","embed",
    "format","outfit","overlap","preset","appal","distil","fulfil",
    # input / offset 的前两字母是 in-/of-，CVC 判定过不了，得显式列出
    "input","offset",
    # unfit = un+fit，重音在 fit 上，得双写（unfited 是错拼）
    "unfit",
}

VOWELS = set("aeiou")

# 全库词表（parse_base 时填充）：比较级闸门③ 要判断 -er 形式是不是独立名词
BASE_WORDS = set()

# 单音节但末三字母第三位是元音、仍需双写的（拼写上 ui/ua 像双元音，读音是单元音）
DOUBLE_SINGLE = {"quit", "quiz", "squat"}

def is_vowel(c):
    return c.lower() in VOWELS

def count_syllables(w):
    """音节数：只数元音组，词尾 y 单独成音节（happy=2）。
    不能用 [aeiouy]+ 一把梭 —— 那样 crayon 的 "ayo" 会算成 1 组，
    于是被判成单音节去双写，产出 crayonned；layer 同理得 layerred。"""
    low = w.lower()
    n = len(re.findall(r"[aeiou]+", low))
    if low.endswith("y") and len(low) > 2 and low[-2] not in "aeiou":
        n += 1
    return max(1, n)

def needs_double(w):
    """词尾 CVC 且需双写（单元音词 或 在 POLY_DOUBLE 表中）。"""
    low = w.lower()
    if len(low) < 3:
        return False
    if low[-1] in "wxy":
        return False
    if low in DOUBLE_SINGLE:
        return True
    # 表里显式列出的先认（equip 的 -uip 前两位都是元音，会过不了下面的 CVC 判定）
    if low in POLY_DOUBLE:
        return True
    # 有效 CVC 模式：倒数第2是元音、倒数第1是辅音、倒数第3是辅音（若倒数第3是元音则非简单CVC，如 learn）
    if not is_vowel(low[-2]) or is_vowel(low[-1]) or is_vowel(low[-3]):
        return False
    if count_syllables(low) == 1:
        return True
    return False

def regular_past(w):
    low = w.lower()
    # -ic 结尾一律写成 -icked（panic→panicked、picnic→picnicked、mosaic→mosaicked）。
    # 这类词最后两位是元音+辅音，过不了 CVC 判定，靠 needs_double 永远补不上 k。
    if low.endswith("ic"):
        return w + "ked"
    if low.endswith("e"):
        return w + "d"
    if low.endswith("y") and not is_vowel(low[-2]):
        return w[:-1] + "ied"
    if needs_double(w):
        # -c 结尾双写要写成 -ck-（panic→panicked，不是 panicced）
        if low.endswith("c"):
            return w + "ked"
        return w + w[-1] + "ed"
    return w + "ed"

def regular_ing(w):
    low = w.lower()
    if low.endswith("ic"):
        return w + "king"
    if low.endswith("ie"):
        return w[:-2] + "ying"
    # -ee / -oe / -ye 结尾保留 e：see→seeing、hoe→hoeing、toe→toeing、
    # dye→dyeing、shoe→shoeing。原先只排除了 ee，导致 hoe 得到 hoing、
    # dye 得到 dying（那是 die 的现在分词，撞车了）。
    if low.endswith("e") and not low.endswith(("ee", "oe", "ye")):
        return w[:-1] + "ing"
    if needs_double(w):
        if low.endswith("c"):
            return w + "king"
        return w + w[-1] + "ing"
    return w + "ing"

# -o 结尾还加 -es 的动词（其余一律 -s）。go/do 是最核心的两个，别漏。
O_ES_VERB = {
    "go", "do", "echo", "veto", "torpedo", "embargo", "ditto",
    "undo", "outdo", "redo", "overdo", "forgo", "undergo", "misdo",
}

def regular_3rd(w):
    low = w.lower()
    if w in IRREG_3RD:
        return IRREG_3RD[w]
    # quiz -> quizzes：单 z 结尾且需双写（quizes 是错的）
    if low in DOUBLE_SINGLE and low.endswith("z"):
        return w + "zes"
    # -ch 读 /k/ 的只加 -s：stomach→stomachs（stomaches 是错拼）
    if low.endswith("ch") and low in CH_K:
        return w + "s"
    if low.endswith(("s", "x", "z", "ch", "sh")):
        return w + "es"
    if low.endswith("o"):
        # -o 结尾的动词**多数只加 -s**：radio→radios、solo→solos、
        # shampoo→shampoos、taboo→taboos、woo→woos、tattoo→tattoos。
        # 只有 go/do/echo/veto 这一小批加 -es。原先一律 -es，错了六个词。
        if low in O_ES_VERB:
            return w + "es"
        return w + "s"
    if low.endswith("y") and not is_vowel(low[-2]):
        return w[:-1] + "ies"
    return w + "s"

# 复合词继承根词的不规则变化。
#
# ⚠ 为什么用显式表而不是「剥前缀找根词」的通用算法：
#   re- 前缀会撞上大量非复合词 —— relay 剥出 lay 会得到 relaid（那是「重新铺设」，
#   而 relay 更常用的是「接力/转播」义 relayed）；resent 剥出 sent、record 剥出 cord
#   同理。通用剥离会一批批改坏原本正确的词。所以只收「语义透明、根词变化必须继承」
#   的这一批，宁少不多。
COMPOUND_IRREG = {
    "misunderstand": "understand",
    "overhang": "hang",
    "overhear": "hear",
    "underlie": "lie",
    "rewind": "wind",
    "overtake": "take",
    "overtook": "take",
    "outdo": "do",
    "outrun": "run",
    "outgrow": "grow",
    "outbid": "bid",
    "outlive": "live",
    "foresee": "see",
    "foretell": "tell",
    "withdraw": "draw",
    "withhold": "hold",
    "mislead": "lead",
    "mistake": "take",
    "befall": "fall",
    "beset": "set",
    "undertake": "take",
    "oversee": "see",
    "overdo": "do",
    "overeat": "eat",
    "repay": "pay",
    "redo": "do",
    "remake": "make",
    "rebuild": "build",
    "retell": "tell",
    "resell": "sell",
    "rewrite": "write",
    "rethink": "think",
    "rebind": "bind",
    "relearn": "learn",
    "reshoot": "shoot",
    "upset": "set",
}
# 只保留根词确实在 IRREG_VERBS 里的条目，防止表里打字错误把规则动词带偏
COMPOUND_IRREG = {k: v for k, v in COMPOUND_IRREG.items() if v in IRREG_VERBS}


def verb_forms(w):
    low = w.lower()
    if low in IRREG_VERBS:
        past, pp = IRREG_VERBS[low]
        ing = IRREG_ING.get(w, regular_ing(w))
        third = IRREG_3RD.get(w, regular_3rd(w))
        return past, pp, ing, third, "不规则"
    if low in COMPOUND_IRREG:
        root = COMPOUND_IRREG[low]
        past, pp = IRREG_VERBS[root]
        # 只取根词的第一个变体：lie 是 ('lay/lied','lain/lied')，
        # underlie 对应「躺」这个义，不能把 underlied 带出来。
        past, pp = past.split("/")[0], pp.split("/")[0]
        pre = low[:len(low) - len(root)]
        ing = pre + IRREG_ING.get(root, regular_ing(root))
        return pre + past, pre + pp, ing, regular_3rd(w), "不规则"
    past = regular_past(w)
    pp = past  # 规则动词过去分词同过去式
    ing = regular_ing(w)
    third = regular_3rd(w)
    return past, pp, ing, third, "规则"

# 专有名词：国名 / 月份 / 星期，日常没有复数形式。
# ⚠ 2026-10-25 补：原先 Italy 走 -y→-ies 得到 "Italies"、Germany 得到 "Germanies"，
#   都是错拼。专有名词若要复数是直接加 -s（the two Germanys），而这些词根本不用复数。
PROPER_NO_PLURAL = set("""italy germany france spain china japan britain england scotland wales
ireland iceland belgium switzerland tibet greece rome london paris tokyo moscow beijing
shanghai ottawa russia america canada australia india brazil mexico egypt
africa asia europe antarctica oceania
jupiter mars venus saturn mercury uranus neptune pluto
buddhism islam marxism christianity judaism hinduism catholicism communism socialism capitalism
january february march april may june july august september october november december
monday tuesday wednesday thursday friday saturday sunday
""".split())

# 单复数同形的民族/国籍词：Chinese / Japanese / Swiss / Portuguese / British …
# （-ese / -ss / -ish / -ch 结尾的国籍词一律不变形，加 -s 都是错拼）
INVARIANT_DEMONYM = {"chinese", "japanese", "portuguese", "swiss", "british",
                     "english", "french", "irish", "spanish", "dutch", "polish",
                     "scottish", "welsh", "vietnamese", "burmese", "lebanese"}


# 词头本身已经是复数形，单数另有其词 —— 这类「名词复数」表里该给的是单数，
# 而不是把词头再变一次（bacteria→bacterias 是错的）。
# ⚠ agenda 不在此列：现代英语已把它当单数用、复数是 agendas，不是 agendum。
LATIN_PLURAL = {
    "bacteria": "bacterium", "criteria": "criterion", "data": "datum",
    "hypotheses": "hypothesis", "phenomena": "phenomenon", "media": None,
    "analyses": "analysis", "crises": "crisis", "theses": "thesis",
}


def noun_plural(w):
    low = w.lower()
    # 词性其实是副词（downstairs / outdoors / upstairs）：不出名词复数表
    if low in ADV_NO_NOUN:
        return None, "无复数"
    if low in SUBJECT_UNCOUNT:
        return "—", "不可数"
    if low in UNCOUNT_NOUN:
        return "—", "不可数"
    if low in PLURAL_ONLY_NOUN:
        return "—", "无复数"
    if low in LATIN_PLURAL and LATIN_PLURAL[low]:
        return LATIN_PLURAL[low], "复数形"
    if low in SAME_FORM_NOUN:
        return w, "不规则"
    if low in INVARIANT_DEMONYM:
        # 国籍词单复同形（Chinese / Swiss），直接给原形，比「—」更清楚
        return w, "专有"
    if low in PROPER_NO_PLURAL:
        return "—", "专有"
    # Mr. / Ms. / Mrs. 这类带点的缩写，加 -s 会拼成 "Mr.s"，直接不给复数表
    if low.endswith("."):
        return "—", "专有"
    if low in IRREG_PLURALS:
        return IRREG_PLURALS[low], "不规则"
    # -man 复合词 → -men（policeman→policemen，原先得 policemans）
    if low.endswith("man") and low not in MAN_KEEP:
        return w[:-3] + "men", "不规则"
    # -ch 要先分会话音 /tʃ/ 和 /k/：stomach→stomachs，church→churches
    if low.endswith("ch"):
        if low in CH_K:
            return w + "s", "规则"
        return w + "es", "规则"
    if low.endswith(("s", "x", "z", "sh")):
        return w + "es", "规则"
    if low.endswith("o"):
        if low in O_ES:
            return w + "es", "规则"
        return w + "s", "规则"
    if low.endswith("y") and not is_vowel(low[-2]):
        # 专有名词（American 之外的大写词）复数直接加 -s，不用 -ies
        if w[:1].isupper():
            return w + "s", "规则"
        return w[:-1] + "ies", "规则"
    if low.endswith("fe"):
        if low[:-2] + "ves" and low in FE_VES:
            return w[:-2] + "ves", "规则"
        return w + "s", "规则"
    if low.endswith("f"):
        if low in F_VES:
            return w[:-1] + "ves", "规则"
        return w + "s", "规则"
    return w + "s", "规则"

# ---------- 不规则比较级 / 最高级 ----------
IRREG_COMP = {
    "good": ("better", "best"), "well": ("better", "best"),
    "bad": ("worse", "worst"), "ill": ("worse", "worst"),
    "many": ("more", "most"), "much": ("more", "most"),
    "little": ("less", "least"), "few": ("fewer", "fewest"),
    "far": ("farther/further", "farthest/furthest"),
    "old": ("older/elder", "oldest/eldest"),
    "late": ("later/latter", "latest/last"),
    "near": ("nearer", "nearest/next"),
    "fore": ("former", "foremost"), "hind": ("hinder", "hindmost"),
    # ⚠ 2026-10-25 补：教材 2/5 页把 bad / badly / ill 一起归到 worse-worst
    "badly": ("worse", "worst"),
}

# 双音节也走 -er/-est 的结尾（其余双音节及更长用 more/most）
# ⚠ 2026-10-25 恢复 "er"：教材 1/5 页明确举例 clever → cleverer → cleverest。
#   之前删掉 "er" 是为了躲 daughterer / bannerer 这种胡说，现在由 first_pos 闸门
#   （首义不是形/副就不生成）兜住了；-erer 形式的残留由 ABSOLUTE_ADJ 逐个人工收。
COMP_ER_TAIL = ("y", "le", "ow", "some", "ure", "er")
# 这些后缀派生出来的形容词一律用 more/most
COMP_MORE_SUF = ("ful", "less", "ous", "ive", "able", "ible", "ic", "ical", "al",
                 "ant", "ent", "ing", "ed", "ish", "ary", "ory", "ist", "ian")


def syl_of(w):
    """音节数（去掉不发音的词尾 e，le 结尾保留）"""
    low = w.lower()
    if low.endswith("e") and not low.endswith(("le", "ee", "ye", "oe")):
        low = low[:-1]
    return count_syllables(low)


# ---------------- 比较级门槛 ----------------
# 这本词典把「女儿的 / 水的 / 时间的」这类只能作定语的形容词也标了 a.，
# 它们语言学上叫 denominal adjective，**绝对不能**变比较级（daughterer 是错的）。
# 三道闸门：
#   ① ABSOLUTE_ADJ / PROPER_ADJ / SUPERLATIVE_HEADS 直接排除
#   ② 首义词性不是形/副、又是多音节 → 不生成（daughter / chamber / weather / banner）
#   ③ -er 形式与库里现有词撞车、但 -est 不成对 → 说明那个 -er 是独立名词
#      （archer / hammer / owner / reader / runner / header / poster / timer），改用 more/most
# ⚠ 2026-10-25 复核收窄：原先这张表塞了 aware / afraid / alive / alone / asleep /
#   alike / complete / full / empty / central / negative / neutral / unique / perfect，
#   这些都能接 more/most（more aware、more afraid、more complete、more unique），
#   被误判成「绝对形容词」后连 more 形式都不生成 —— 审计报的「629 词缺比较级」
#   有一大半是这个原因。现在只保留真正没有比较级的：关系形容词、序数、限定词、
#   绝对形容词、以及本来就不是形容词的误入项。
ABSOLUTE_ADJ = set("""only dead main chief whole entire total final first last next prior
plus else hence thus twice maybe none worth sheer utter very own same
daily weekly monthly yearly quarterly eastern western northern southern
minor mere multiple minute opposite
bound back born due forth fro like numb single vice crank nearby left
absolute alone empty equal eternal primary pregnant round square straight
supreme unique other golden premier
foster hinder super silver worn live
dying bent fried missing married unmarried so-called situated furnished
preceding corresponding underlying founding infrared everlasting
""".split())

# 时间 / 频度副词：语法上没有比较级，不能生成 more lately / more finally
ADV_NO_COMP = set("""lately newly finally eventually initially firstly lastly recently
shortly presently currently previously formerly ultimately already still yet nowadays
meanwhile otherwise instead indeed perhaps maybe nevertheless nonetheless therefore
thus hence moreover furthermore however whatever whenever wherever
altogether ever forever together thereafter later lower
""".split())

# ⚠ 2026-10-25 用户报「actually 的比较级写了 more actually / most actually」。
#   根因：副词分支原先只要以 -ly 结尾就无脑 more/most。
#   但 -ly 副词分两类，只有第一类能比较：
#     ① 方式副词 manner（quickly / carefully / slowly / clearly）→ more/most 合法
#     ② 句子副词 stance（actually / probably / certainly）、连接副词 conjunct
#        （similarly / respectively / consequently）、程度·限定副词 degree
#        （completely / slightly / mainly / nearly）、时间副词（见上表）
#        → 它们修饰的不是「动作怎么做」，本身没有程度可言，不能加 more/most
#          「more actually」「more slightly」「more respectively」都不是英语。
#   所以这里补一张「不许比较的 -ly 副词」表，命中直接整块不出。
ADV_NO_COMP_LY = set("""actually absolutely accordingly admittedly apparently approximately
basically barely certainly comparatively completely consequently conversely definitely
especially exactly eventually exceedingly excessively extremely fairly finally fortunately
greatly hardly ideally immediately increasingly inevitably initially
instantly invariably ironically largely lately literally mainly merely mostly namely nearly
newly normally occasionally ordinarily particularly partially partly personally
possibly practically predominantly presumably primarily principally probably purely rarely
recently relatively respectively roughly scarcely secondly seemingly shortly similarly
simultaneously slightly solely subsequently surely surprisingly thankfully totally
ultimately undoubtedly unfortunately universally usually utterly virtually wholly
indefinitely secondarily thirdly
""".split())

# 本身已经是比较级/最高级形式，不能再加 -er
SUPERLATIVE_HEADS = set("""better best worse worst more most less least further farther
furthermost elder eldest former latter inner outer upper utter nether next prior
lower later
adult""".split())

# 国籍 / 专有形容词：无比较级
PROPER_ADJ = set("""french greek swiss english chinese japanese german roman american
british european asian african indian italian spanish russian korean australian canadian
dutch polish irish scottish welsh swedish norwegian danish finnish turkish arab jewish
christian catholic muslim""".split())

# 首义虽然标成 n./v.，但形容词义是核心义、且比较级就是 -er/-est 的词。
# 不在这个表里的「首义非形副」词一律不给比较级 —— 宁可少给，不给
# arch→archer / ham→hammer / read→reader 这种把名词当比较级的错。
# 单音节走 -er/-est；多音节（basic/essential 这类）自动落回 more/most。
FORCE_ER = set("""light right wrong free clean dry wet open close deep wide thick thin
safe sure true false fair cool warm cold hot fast slow hard soft high low long short
full empty bright dark clear near early late big small large great
black blue brown white green grey gray pink red orange violet scarlet golden silver
base brief blank chill cross dear fine fit fat faint firm hollow kind lean limp quiet
ready round sick sound straight sweet spare shy stale stern squat subtle tan trim void
vast bold crisp damp dense dull flat fond frank fresh glad grim gross keen lame loud mad
mild mute neat nice odd pale plain plump poor proud pure rare raw rich ripe rough rude
sad sane sharp sheer slim smart smooth sore sour square steep stiff strict strong swift
tall tame taut tense tired tough vague weak weird whole wild wise young
basic essential external equivalent elastic eccentric proficient progressive resolute
resistant substantial superficial uniform welcome variable characteristic alternative
average modern objective outgoing opaque ornamental prompt
""".split())


def regular_comp(w, pos="adj", first_pos=None, mean=""):
    """返回 (比较级, 最高级, 标记)；不该有比较级时返回 None。

    pos       adj / adv（有哪个就用哪个的规则）
    first_pos 释义里第一个词性标记；多音节且首义不是形/副的词一律不生成
              —— 它们是 denominal adjective（女儿的/水的/时间的）或干脆是名词
    mean      完整释义；含「更 / 最」的说明本身已是比较级/最高级形式
    """
    low = w.lower()
    if low in IRREG_COMP:
        return IRREG_COMP[low][0], IRREG_COMP[low][1], "不规则"
    # 闸门①：绝对形容词 / 已是比较级 / 国籍形容词
    if low in ABSOLUTE_ADJ or low in SUPERLATIVE_HEADS or low in PROPER_ADJ:
        return None
    # 释义本身就是比较级/最高级的词条（farther「far的比较级」）不再生成。
    # ⚠ 原先用 `[更最]` 判，结果把「最后的」「最近的」「最重要的」这类普通释义
    #   也拦下了 —— conclusive / grand / new / original / ideal / marginal / first-rate
    #   都没生成比较级。改成只认显式的「比较级 / 最高级」字样。
    if "比较级" in (mean or "") or "最高级" in (mean or ""):
        return None
    syl = syl_of(low)
    # 闸门②：首义非形/副 → 这是名词或「名词+的」定语形容词，不给比较级。
    # 只有 FORCE_ER 白名单放行；放行后按音节规则走（单音节 -er/-est，
    # 多音节 basic/essential 自然落回 more/most）。
    if first_pos and first_pos not in ("adj", "adv") and low not in FORCE_ER:
        return None
    if pos == "adv":
        # 时间/频度副词没有比较级（more lately / more finally 都不是英语）
        if low in ADV_NO_COMP:
            return None
        # 句子副词 / 连接副词 / 程度限定副词同样没有比较级
        # （actually / probably / similarly / completely / slightly —— 见 ADV_NO_COMP_LY 注释）
        if low in ADV_NO_COMP_LY:
            return None
        # 副词：以 -ly 结尾的一律 more/most（early 除外，走不规则表已处理）
        if low.endswith("ly"):
            return "more " + w, "most " + w, "规则"
        if syl > 1:
            return "more " + w, "most " + w, "规则"
        use_er = True
    else:
        use_er = syl <= 1 or (syl == 2 and low.endswith(COMP_ER_TAIL))
        # ⚠ 后缀表只在双音节以上才判：单音节形容词一律 -er/-est，
        #   否则 red（以 "ed" 结尾）会落进 -ed 那一档变成 more red、
        #   moist（以 "ist" 结尾）变成 more moist —— 都是硬错。
        if syl >= 2 and low.endswith(COMP_MORE_SUF):
            use_er = False
    if not use_er:
        return "more " + w, "most " + w, "规则"
    # 屈折拼写
    if low.endswith("e"):
        base = w[:-1]
    elif low.endswith("y") and not is_vowel(low[-2]):
        base = w[:-1] + "i"
    elif needs_double(w):
        base = w + w[-1]
    else:
        base = w
    # 闸门③：-er 形式撞上库里已有的独立名词、而 -est 不撞，说明那个 -er 不是比较级
    #   live→liver（肝）/ chill→chiller（冷却器）/ base→baser 都属于这种，改用 more/most。
    #   ⚠ 只对双音节以上生效：单音节形容词一律 -er/-est，查库会误伤 ——
    #   cleaner（清洁剂）/ drier（干燥机）/ flatter（奉承）/ lighter（打火机）/
    #   lower / stranger 都是库里现成的独立名词，但它们不否定比较级本身。
    if syl >= 2 and BASE_WORDS and (base + "er") in BASE_WORDS and (base + "est") not in BASE_WORDS:
        return "more " + w, "most " + w, "规则"
    return base + "er", base + "est", "规则"


# ---------- 解析基础词条 ----------
# ⚠ 2026-10-25 补 pl.：agenda / bacteria / criteria / data / hypotheses /
#   scissors / trousers 这 8 个词的释义标的是 pl.（复数形），原先不认这个标记，
#   整块名词复数表都没生成。scissors/trousers 另见 PLURAL_ONLY_NOUN。
POS_RE = re.compile(r"\b(n|v|vi|vt|a|adj|adv|prep|pron|conj|int|num|art|abbr|pl)\.", re.I)

def detect_pos(meanings):
    poss = set()
    for seg in re.split(r"[；;]", meanings):
        seg = seg.strip()
        # 处理 v./n. 这种同段多词性
        for mm in POS_RE.findall(seg):
            g = mm.lower()
            if g in ("vi", "vt"):
                g = "v"
            elif g == "a":          # 形容词简写 a. 也是形容词
                g = "adj"
            elif g == "pl":         # 复数形也是名词
                g = "n"
            poss.add(g)
    return poss

def first_pos(meanings):
    """释义里第一个出现的词性标记（用来区分核心形容词和「名词+的」定语形容词）"""
    m = POS_RE.search(meanings or "")
    if not m:
        return None
    g = m.group(1).lower()
    if g in ("vi", "vt", "aux"):
        return "v"
    if g == "a":
        return "adj"
    if g == "pl":
        return "n"
    return g


def parse_base(path):
    sections = {}
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("## "):
                m = re.match(r"##\s+(\S+)", line)
                if m:
                    cur = m.group(1)
                    sections[cur] = []
                continue
            if not cur:
                continue
            if not line.strip() or line.startswith("#") or line.startswith(">"):
                continue
            parts = line.split("|")
            if len(parts) < 5:
                continue
            word = parts[0].strip()
            phon = parts[1].strip()
            tags = parts[3].strip()
            meanings = parts[4].strip()
            if not word or not re.match(r"^[A-Za-z]", word):
                continue
            poss = detect_pos(meanings)
            BASE_WORDS.add(word.lower())
            sections[cur].append((word, phon, tags, meanings, poss))
    return sections

EXCL_PATH = r"D:/软件实现/单词记忆软件/改进/_inflect_exclude.txt"


def load_excl():
    """读屈折排除表：{词头小写: {块名, ...}}，块名 ∈ verb/pl/comp/all

    为什么要这张表：屈折 md 是本脚本生成的，直接改 md 下次重跑就白改。
    删掉的行原样抄在 拓展/_已删除/屈折_<日期>.md，判错能贴回来。
    """
    out = {}
    if not os.path.exists(EXCL_PATH):
        return out
    for line in open(EXCL_PATH, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        if len(c) >= 2:
            out.setdefault(c[0].strip().lower(), set()).add(c[1].strip().lower())
    return out


def main():
    sections = parse_base(BASE)
    # 先清空输出目录再写：分片文件名带词数，词数一变就会生成新文件名，
    # 旧分片若残留会被编译器一并编译（发现过 C_12（14词）残留，把脏词 cance
    # 带进了 form.js）。与 _gen_wordfam.py 的防残留处理保持一致。
    import shutil as _shutil
    if os.path.isdir(OUTDIR):
        for _fn in os.listdir(OUTDIR):
            _p = os.path.join(OUTDIR, _fn)
            if os.path.isfile(_p):
                os.remove(_p)
            else:
                _shutil.rmtree(_p)
    os.makedirs(OUTDIR, exist_ok=True)
    excl = load_excl()
    total = 0
    verb_n = 0
    noun_n = 0
    adj_n = 0
    for name, words in sections.items():
        lines = []
        lines.append(f"# 屈折变化 · {name}\n")
        lines.append(f"> 生成日期：2026-10-24　词数：{len(words)}　说明：动词列三态，名词列复数；不规则显式列出，规则变化弱标记\n")
        lines.append("---\n")
        cnt = 0
        for word, phon, tags, meanings, poss in words:
            is_verb = "v" in poss and word.lower() not in NOT_A_LEMMA
            is_noun = "n" in poss
            is_adj = "adj" in poss
            is_adv = "adv" in poss
            if not (is_verb or is_noun or is_adj or is_adv):
                continue
            cnt += 1
            total += 1
            head = f"## {word}　{phon}　[{tags}]\n"
            lines.append(head)
            skip = excl.get(word.lower(), set())
            if is_verb and "all" not in skip and "verb" not in skip:
                verb_n += 1
                past, pp, ing, third, kind = verb_forms(word)
                lines.append(f"**动词三态**〔{kind}〕\n")
                lines.append("| 原形 | 过去式 | 过去分词 | 现在分词 | 三单 |")
                lines.append("|---|---|---|---|---|")
                lines.append(f"| {word} | {past} | {pp} | {ing} | {third} |")
                lines.append("")
            if is_noun and "all" not in skip and "pl" not in skip:
                pl, kind = noun_plural(word)
                # pl is None = 词性其实是副词（downstairs/upstairs），整块不出
                if pl is not None:
                    noun_n += 1
                    lines.append(f"**名词复数**〔{kind}〕\n")
                    lines.append("| 单数 | 复数 |")
                    lines.append("|---|---|")
                    if kind == "不可数":
                        lines.append(f"| {word} | —（不可数，一般无复数）|")
                    elif kind == "专有":
                        if pl and pl != "—":
                            lines.append(f"| {word} | {pl}（单复同形）|")
                        else:
                            lines.append(f"| {word} | —（专有名词，无复数）|")
                    elif kind == "无复数":
                        lines.append(f"| {word} | —（仅用复数 / 无单数形式）|")
                    elif kind == "复数形":
                        lines.append(f"| {word} | —（本身是复数形，单数 {pl}）|")
                    else:
                        lines.append(f"| {word} | {pl} |")
                    lines.append("")
            if (is_adj or is_adv) and "all" not in skip and "comp" not in skip:
                r = regular_comp(word, "adj" if is_adj else "adv",
                                 first_pos(meanings), meanings)
                if r:
                    adj_n += 1
                    comp, sup, kind = r
                    lines.append(f"**比较级 · 最高级**〔{kind}〕\n")
                    lines.append("| 原级 | 比较级 | 最高级 |")
                    lines.append("|---|---|---|")
                    lines.append(f"| {word} | {comp} | {sup} |")
                    lines.append("")
        # 空分片也写出，便于对齐
        out = os.path.join(OUTDIR, name + ".md")
        with open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    print(f"分片数：{len(sections)}")
    print(f"有屈折数据的词条总数：{total}（动词 {verb_n}，名词 {noun_n}，形/副 {adj_n}，有重叠）")
    print(f"输出目录：{OUTDIR}")

if __name__ == "__main__":
    main()
