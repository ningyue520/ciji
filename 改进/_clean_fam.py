# -*- coding: utf-8 -*-
"""
清理「词族源数据」里不合规的派生关系。

用户要求：派生词必须是「同根家族 + 能说清构词」，且要合规。
但源数据里 `同根` / `词根` 有 593 条**与词头毫无词干重合**，
其中大部分不是构词派生，而是：
  ① 专名联想        italy>rome / moscow>kremlin / ottawa>canada / jupiter>jovian(留)
  ② 同类并列        oyster>clam / ox>bull / mutton>venison / quart>gallon
  ③ 称谓缩写        mr.>mrs / ms.>miss / mm>metric / no.>numeral
  ④ 纯同义异源      oven>bake / gaol>imprison / invalid>disabled / seek>sought
  ⑤ 屈折形式混入    teach>taught / tell>told / seek>sought / sit>seated
     （这些已由「屈折变化」表覆盖，放在派生表里是重复且标签错误）
  ⑥ 拼写巧合/伪词源  owe>debt / harness>hare / january>janitor / nothing>nought

保留的是**真同源异形**（词根相同、只是词形不同）：
  doubt>dubious(dub-) / dissolve>solution(solv-) / eat>edible(ed-)
  / enemy>inimical(am-) / noun>nominal(nom-) / naked>nudity(nud-)
  / jupiter>jovian(Jove) / island>insular(insul-) / use>utility(ut-)

用法：
  python _clean_fam.py --dry    只报告，不改文件
  python _clean_fam.py          执行清理（自动备份到 _bak_fam/）
"""
import re, os, sys, glob, shutil, datetime

ROOT = r"D:/软件实现/单词记忆软件"
FAMDIR = os.path.join(ROOT, "改进/词族源数据")
BAKDIR = os.path.join(ROOT, "改进/_bak_fam")

SHORT2POS = {"n", "v", "a", "adj", "adv"}

# ---- 判定要剔除的 (词头, 派生词) ----
DROP = set("""
cow>cattle cold>chill critic>crisis cafe>coffee doze>drowsy era>epoch
eve>eyes eloquent>inept former>first f>eff flight>flying fabric>textile
fried>fry furnace>kiln follower>leadership fireplace>hearth
fahrenheit>thermometer golden>gilded greece>hellenic goodness>god
gasoline>gaseous gaol>imprison home>house hot>host ha>ha-ha
island>peninsula inn>keeping inn>keeper include>exclusion ill>ailing
italy>rome italy>roman interior>external irish>gaelic inevitable>evade
imply>explicit isle>peninsula iceland>nordic invalid>disabled
intercourse>commerce intercourse>commercial installment>pay icy>glacial
impetus>impulse inference>deduction infer>deduce innumerable>countless
immerse>emerge inasmuch>as intricacy>complication january>janitor
jesus>christ jesus>christian jail>imprison jean>denim jewellery>bijou
king>royal kitchen>cook kidney>renal kernel>nucleus kangaroo>wallaby
kangaroo>joey kidnap>hostage kinetic>dynamo kilometre>mileage
kilometer>metric lightning>thunder leave>leftover london>cockney
lawyer>jurisprudence lawyer>litigator latin>romance legacy>heritage
likewise>liking liar>perjurer lipstick>lip-read linen>flax
latitude>equator listener>eavesdropper lemonade>limeade major>mainly
murder>mortal money>mint money>penniless maybe>be movement>moving
moscow>muscovite moscow>kremlin moscow>russia makeup>up majesty>majority
mercury>thermometer mosque>imam mosque>minaret mankind>humanity
murderer>assassin modify>modulating magistrate>master madam>mistress
monstrous>enormity melon>gourd mammal>viviparous moustache>beard
moustache>whiskers mutton>venison moslem>islamic mitten>gauntlet
miniskirt>hip-hugger nod>unnoted nothing>no november>nonagenarian
november>autumn nobody>no none>no none>nowhere nowhere>no nickel>metal
negro>colored ninety>nonagenarian novelty>innovation nylon>polyester
nave>aisle nought>nothing owe>debt overhead>ceiling onion>shallot
outward>external outside>outward outside>outdoor october>octagon
october>autumn oil>petroleum otherwise>elsewhere opera>libretto
opponent>antagonist oak>acorn occasional>periodic oven>bake
orchestra>philharmonic ottawa>canada ounce>drachm owing>owed
outdoors>outside obese>corpulent oxide>rust obsolete>antiquated
optics>photonics oyster>clam ox>bull ox>cattle opium>heroin ozone>smog
opaque>translucent ohm>volt oceania>australasia oceania>island
oar>rowlock omelette>egg outermost>furthest overhear>listen oxidize>rust
peninsula>island quality>quantify quartz>crystal questionnaire>quiz
quart>gallon quart>pint repeat>reiterate renaissance>native
retention>retained self>ego self>egoist self>egotism seek>sought
say>said saying>said sell>sold sit>seated solar>sun striking>struck
sneak>snuck trial>trying today>tonight today>tomorrow tell>told
try>tried teacher>taught teaching>taught teach>taught worst>bad worse>bad
worn>wear mr.>mrs mr.>ms mr.>messrs mr.>master
ms.>mrs ms.>miss ms.>mr ms.>mister ms.>madam
mm>measurement mm>metric no.>numeral no.>numeric no.>numeration
no.>numberless no.>numerous monthly>quarterly monthly>weekly
so-called>so
""".split())


# ---- 2026-10-25 复核：挂错族的派生（见 改进/权威核对表/fix_deriv_wrongfam.tsv）----
# 判据：派生词去掉后缀得到的真实词干在 7181 库内、与词头公共前缀=0、且无 3 字重叠
#       → 必属另一个词族。典型是反义词被兄弟传播拉进来（close 族里出现 opener/opening）。
DROP_WRONGFAM = set("""
alive>lifeless broad>narrowing broad>narrowness broad>narrowly continual>intermittently
close>opener close>opening close>openness close>openly collective>individualism
collective>individualist collective>individuality collective>individualize collective>individually compulsory>optionality
compulsory>optional compulsory>optionally day>nightly daily>everydayness empire>imperialism
empirical>imperialism former>latterly forget>remembered friendly>companionship friendship>companionship
fellowship>companionship gentleman>ladyship gaol>jailer health>illness handful>mouthful
individual>collective impossible>potent inner>outwardly instrumental>vocalist installment>payment
incidentally>occasionally insulator>conductor instrumentalist>vocalist jail>gaoler king>queendom
king>queenly latter>former lazy>hardworkingness lazy>working liberate>oppressor
liberate>oppressed liberate>oppressing liberate>oppressive mouthful>cupful mouthful>handful
mouthful>spoonful moslem>islamism moslem>islamize moslem>islamic nun>monkhood
old>newness old>elderly old>newly outer>inner outer>innerly
outer>inwardly outlaw>legalize outlaw>legal outspoken>speaker outspoken>speaking
outermost>inner poor>impoverishment payment>installment rejoice>joyful spoonful>mouthful
southeast>northwester southwest>northeaster south>northerner sing>missing singer>missing
singular>pluralism singular>plurality singular>pluralize tighten>loosener tighten>loosening
tighten>loosened unpleasant>niceness unpleasant>nicely unpaid>payer unpaid>payment
unpaid>payable vertical>horizontality vertical>horizontalness vertical>horizonless vertical>horizontally
major>minority minority>majority majority>minority minor>majority hoist>hoeing
salary>seller steel>stainless law>legal lawyer>legal diary>deadly
seize>seeing
""".split())
DROP |= DROP_WRONGFAM


def is_junk_seg(seg):
    """`undoes?` / `users?` 这类脏段"""
    return bool(re.search(r"\?$", seg)) or len(seg.split()) < 3


# 按「构词标签」直接剔除的：这些标签本身就不是构词关系
#   跨语言名称（Deutschland/Hellas/Zeus/Nihon）—— 同一实体的别称
#   对应（aunt/uncle、niece/nephew）—— 亲属关系对应，不是派生
#   近义（royal/king）—— 近义替换，不是派生
DROP_REL = {"希腊名", "日语名", "德语名", "拉丁名", "爱尔兰语", "西班牙语",
            "阿拉伯语", "法语", "法语复数", "英国英语", "对应", "近义",
            "过去式", "过去分词", "现在分词", "三单", "复数", "单数"}

# 中文列就是屈折标签的行 —— 这些是「屈折变化」的内容，不该出现在派生表里。
# 更严重的是它们会随兄弟传播跑错人家：
#   admission 的族里有 mission，于是 admission 下面长出「missions 复数」；
#   abnormal 的族里有 norm，于是长出「norms 复数」。这是明确的错行。
INFLECT_ZH = {"复数", "单数", "过去式", "过去分词", "现在分词", "三单",
              "比较级", "最高级", "过去式/过去分词", "原形"}

# 比较级 / 最高级形式混进派生表：中文列以「更 / 最」开头且构词是 -er/-est 一类。
# 典型错行：new → newer「更新的」、broad → narrower「更窄的」（narrow 是 wide 那族的兄弟，
# 通过兄弟传播跑到 broad 名下）。这些已由「比较级 · 最高级」表覆盖，派生表里不该有。
COMP_REL = {"-er", "-est", "-ier", "-iest", "不规则", "同根"}


# 中文是「被…的」直译、构词又是过去分词一类的行 —— 这些就是词头自己的过去分词，
# 「屈折变化」表已经给了（abandon → abandoned），放在派生表里是重复；
# 更麻烦的是会顺着兄弟传播跑到别的词头下面去。
# 只留 accused（the accused「被告」是独立名词，不是被动直译）。
PASSIVE_KEEP = {"accused"}
PASSIVE_REL = {"-ed", "-ied", "-d", "-en", "不规则", "同根"}


def is_passive_gloss(head, dw, cn, rel):
    if not (cn.startswith("被") and cn.endswith("的")):
        return False
    if dw in PASSIVE_KEEP:
        return False
    return rel in PASSIVE_REL


def main():
    dry = "--dry" in sys.argv
    if not dry:
        os.makedirs(BAKDIR, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    n_drop = n_junk = n_line_del = n_rel = n_inf = n_cmp = n_pas = 0
    touched = []
    for path in sorted(glob.glob(os.path.join(FAMDIR, "*.md"))):
        name = os.path.basename(path)
        raw = open(path, encoding="utf-8").read().split("\n")
        out, changed = [], False
        for line in raw:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith(">") or ":" not in s:
                out.append(line)
                continue
            head, rest = s.split(":", 1)
            h = head.strip().lower()
            keep = []
            for seg in rest.split(";"):
                seg2 = seg.strip()
                if not seg2:
                    continue
                if is_junk_seg(seg2):
                    n_junk += 1
                    changed = True
                    continue
                dw = seg2.split()[0].strip().lower()
                if f"{h}>{dw}" in DROP:
                    n_drop += 1
                    changed = True
                    continue
                parts = seg2.split()
                rel = parts[3].strip() if len(parts) > 3 else ""
                if rel in DROP_REL:
                    n_rel += 1
                    changed = True
                    continue
                if parts[2].strip() in INFLECT_ZH:
                    n_inf += 1
                    changed = True
                    continue
                if parts[2].strip().startswith(("更", "最")) and rel in COMP_REL:
                    n_cmp += 1
                    changed = True
                    continue
                if is_passive_gloss(h, dw, parts[2].strip(), rel):
                    n_pas += 1
                    changed = True
                    continue
                keep.append(seg2)
            if not keep:
                n_line_del += 1
                changed = True
                continue          # 整行没有成员了，删掉该词头
            out.append(f"{head.strip()}:{';'.join(keep)}")
        if changed:
            touched.append(name)
            if not dry:
                shutil.copy2(path, os.path.join(BAKDIR, f"{name}.{stamp}.bak"))
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(out))

    print(f"{'[DRY] ' if dry else ''}剔除派生关系 {n_drop} 条｜按标签剔除 {n_rel} 条｜"
          f"屈折标签剔除 {n_inf} 条｜比较级形式剔除 {n_cmp} 条｜被动直译剔除 {n_pas} 条｜"
          f"清理脏段 {n_junk} 条｜整行清空删除 {n_line_del} 行｜改动文件 {len(touched)} 个")
    if not dry:
        print(f"备份目录：{BAKDIR}")
    # 校验 DROP 是否全部命中
    remain = set(DROP)
    for path in glob.glob(os.path.join(FAMDIR, "*.md")):
        for line in open(path, encoding="utf-8"):
            s = line.strip()
            if ":" not in s or s.startswith("#") or s.startswith(">"):
                continue
            head, rest = s.split(":", 1)
            h = head.strip().lower()
            for seg in rest.split(";"):
                seg = seg.strip()
                if not seg:
                    continue
                dw = seg.split()[0].strip().lower()
                remain.discard(f"{h}>{dw}")
    if remain:
        print(f"⚠ 未命中 {len(remain)} 条：{sorted(remain)[:20]}")


if __name__ == "__main__":
    main()
