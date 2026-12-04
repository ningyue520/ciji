# -*- coding: utf-8 -*-
"""词形家族的「层级判据」—— 生成器和审计共用同一份，避免两边口径漂移。

背景（用户 2026-10-25 报）：
    actually 的词形家族里列出了 act / action / activity / actor / actress。
    这些**不是 actually 的派生**：actually = actual + -ly，act 是它俩共同的词根，
    action = act + -ion。action 与 actually 是**兄弟**，不是父子。
    挂在 actually 名下、还标着「-ion」，等于说「actually 加 -ion 得到 action」，纯属误导。

为什么不能用 LCP / 编辑距离：
    LCP 在这一层完全失效 —— action→actor 公共前缀只有 act，但它们是兄弟；
    economy→economic 公共前缀 6 个字母，是父子。长短和包含关系才是信号。

核心函数只有两个：
    relation(h, d)  判 d 相对 h 是什么：derived（h 的派生）/ root（h 的词根·词基）/ sibling
    affix_of(h, d)  按实际词形差反推真实词缀，不抄《06_派生词》的「构词」列
                    （那列有 5000+ 条是硬套的：economy→economic 标「词根」其实 -ic，
                     able→ability 标「-ility」其实 -ity）

判据（全在 _child_of 里，正向/反向各试一次）：
    child 以 parent 开头，剩下的正好是一个后缀          act → action
    child 以 parent 的词干形态开头，剩下是后缀          happy → happiness（happi+ness）
    child 去掉前缀后 = parent / = parent+后缀           re+action、inter+national
    child 与 parent 命中拉丁音变对                      decide → decision
    ↑ 都不中 → 兄弟
"""

# 后缀表：既用来切词干，也用来判「剩下这段是不是词缀」。
# 只收真后缀，短的通用后缀（an / er 除外）不进，避免 art→article 这种误判。
SUFFIXES = [
    'ational', 'ization', 'isation', 'ability', 'ibility', 'ability',
    'ically', 'ically', 'ation', 'ition', 'ution', 'ivity', 'ality', 'ility',
    'ously', 'eously', 'iously', 'fully', 'lessly', 'ingly', 'edly', 'ually',
    'ness', 'ment', 'ance', 'ence', 'able', 'ible', 'ally', 'ical',
    'ious', 'eous', 'ative', 'itive', 'ivate', 'esque', 'ette', 'ual',
    'ing', 'est', 'ful', 'less', 'ous', 'ive', 'ity', 'ify', 'ize', 'ise',
    'al', 'ic', 'ly', 'er', 'or', 'ed', 'es', 'en', 'ry', 'ty', 'cy',
    'ress', 'wise', 'hood', 'ship', 'dom', 'ward', 'wards', 'like',
    'ish', 'ism', 'ist', 'ian', 'ician', 'ese', 'ling', 'ard', 'let', 'ics', 'ee',
    'ion', 'ure', 'age', 'ant', 'ent', 'ate', 'ism',
    's', 'y', 'e',
]
SUFFIXES = sorted(set(SUFFIXES), key=len, reverse=True)
SUFFIX_SET = set(SUFFIXES)

PREFIXES = [
    'counter', 'inter', 'under', 'over', 'super', 'trans', 'extra', 'hyper',
    'macro', 'micro', 'multi', 'semi', 'anti', 'auto', 'tele', 'post', 'pre',
    'dis', 'non', 'mis', 'sub', 'out', 'fore', 'self', 'cross', 'ultra',
    'co', 'de', 'en', 'em', 'ex', 're', 'un',
    'in', 'im', 'il', 'ir',
]
PREFIXES = sorted(set(PREFIXES), key=len, reverse=True)

# 否定前缀单独拿出来，构词列写成「un-否定」比光写「un-」有用
NEG_PREFIXES = {'un', 'in', 'im', 'il', 'ir', 'dis', 'non', 'mis', 'anti',
                'counter', 'de', 'mal'}

_VOWELS = set('aeiou')

# 「构词」列只写真正通用的后缀；-mission / -duct / -cession 这种音变尾巴不算。
CORE_SUFFIXES = ['ability', 'ibility', 'ation', 'ition', 'ution', 'ivity', 'ality',
                 'ility', 'ness', 'ment', 'ance', 'ence', 'able', 'ible', 'ally',
                 'ical', 'ious', 'eous', 'ative', 'itive', 'fully', 'lessly',
                 'ing', 'est', 'ful', 'less', 'ous', 'ive', 'ity', 'ify', 'ize',
                 'al', 'ic', 'ly', 'er', 'or', 'ed', 'en', 'ry', 'ty',
                 'ion', 'ure', 'age', 'ant', 'ent', 'ate', 'ish', 'ism', 'ist']
CORE_SUFFIXES = sorted(set(CORE_SUFFIXES), key=len, reverse=True)

# 拉丁词干的音变对：(动词/词根的形态, 名词/派生词的形态)。方向有意义。
MORPH = [
    ('de', 'sion'), ('de', 'sive'), ('ceed', 'cess'), ('cede', 'cession'),
    ('mit', 'mission'), ('mit', 'mittent'), ('duce', 'duct'), ('duce', 'duction'),
    ('ceive', 'cept'), ('ceive', 'ception'),
    ('scribe', 'script'), ('scribe', 'scription'),
    ('solve', 'solution'), ('spond', 'sponse'), ('tain', 'tention'),
    ('nounce', 'nunciation'), ('struct', 'struction'), ('tend', 'tension'),
    ('vert', 'version'), ('pare', 'paration'), ('pose', 'position'),
    ('vide', 'vision'), ('cide', 'cision'), ('lude', 'lusion'),
    ('sume', 'sumption'), ('here', 'hesion'), ('ble', 'bility'), ('ble', 'bly'),
    ('fy', 'fication'), ('pel', 'pulsion'), ('cur', 'cursion'),
]


def base_forms(w):
    """一个词去掉词尾屈折后可能的词干形态。

    economy → economy / econom / economi
    beauty  → beauty  / beaut  / beauti
    happy   → happy   / happ   / happi
    """
    out = {w}
    if w.endswith('e'):
        out.add(w[:-1])
    if w.endswith('y'):
        out.add(w[:-1])
        out.add(w[:-1] + 'i')
    if w.endswith('le') and len(w) > 4:
        out.add(w[:-2])
    if len(w) >= 3 and w[-1] not in _VOWELS and w[-2] in _VOWELS and w[-3] not in _VOWELS:
        out.add(w + w[-1])
    # dirt → dirti（dirtiness = dirti + ness）。英语里 -y 类形容词加 -ness 时 y 变 i，
    # 但词头本身不是 y 结尾（dirt），所以上面那条 y 规则接不住。不补这一行，
    # dirt → dirtiness 会掉进「同根词」，读者看到的是「亲戚」而不是「派生」。
    out.add(w + 'i')
    return out


def _morph_child(child, parent):
    """child 是 parent 换音变后缀的结果（decide → decision）"""
    return _morph_suffix(child, parent) is not None


def _morph_suffix(child, parent):
    """返回音变后缀（decision 得 -sion），不命中返回 None"""
    for a, b in MORPH:
        if parent.endswith(a) and child == parent[:-len(a)] + b:
            return '-' + b
    return None


def _child_of(child, parent):
    """child 是不是 parent 的词缀派生（含拼写变形）。"""
    c, p = child.lower(), parent.lower()
    if c == p or len(p) < 3:
        return False
    # ① child 以 parent 原形开头，剩下正好是后缀
    if c.startswith(p) and c[len(p):] in SUFFIX_SET:
        return True
    # ② child 以 parent 的词干变形开头（happy→happi+ness / economy→econom+ic）
    #    ⚠ 去 e 的词干要特殊放行：use 去 e 只剩 "us"（2 字母），若一律要求 ≥3，
    #      user / usage / usable / used / usual 就全被判成兄弟了（use 页面上
    #      这五个真派生全掉进「同根词」）。去 e 是硬规则，不是猜，2 字母也安全。
    for b in base_forms(p):
        if c.startswith(b) and c[len(b):] in SUFFIX_SET:
            if len(b) >= 3 or (p.endswith("e") and b == p[:-1]):
                return True
    # ③ 去前缀后正好是 parent，或 parent+后缀（re+action、inter+national）
    #    ⚠ 必须「正好等于」或「parent 后面挂真后缀」，不能用裸 startswith ——
    #      否则 interact 去 inter 得 act，而 act 是 actually 的前缀，
    #      就把 interact 误判成 actually 的派生了。
    for pre in PREFIXES:
        if not c.startswith(pre) or len(c) - len(pre) < 2:
            continue
        rest = c[len(pre):]
        if rest == p:
            return True
        if rest.startswith(p) and rest[len(p):] in SUFFIX_SET:
            return True
        for b in base_forms(p):
            if rest.startswith(b) and rest[len(b):] in SUFFIX_SET:
                return True
    # ④ 拉丁音变
    if _morph_child(c, p):
        return True
    return False


# ---------------- 手工白名单：同词不同词性的派生（2026-10-25 用户要求重点展示） ----------------
# 背景：relation() 是纯形态判定，不携带词性，会把 important→importance 这类
# 「词头带后缀、派生词换后缀、二者同根、词性不同」的词判成 sibling，藏进默认折叠的
# 同根词组，导致 important 的名词 importance 在详情页看不到。用户要求：同一个词的不同
# 词性派生必须重点展示（进名词/动词/形容词/副词组），只有真正独立的同源兄弟
# （action→actor、kind→kindle、car→carriage）才折叠。
# 此白名单逐条人工核验，只放行确凿的「同词变词性」对；误加会重新引入噪声，故宁可少放，
# 后续从 改进/_chk_fam_demote.tsv（2523 对候选）全量复核时再扩。
FORCE_DERIVED = {
    ('know', 'knowledge'),          # 动词 → 名词
    ('different', 'difference'),     # 形容词 → 名词
    ('important', 'importance'),     # 形容词 → 名词
    ('live', 'livelihood'),          # 动词 → 名词
    ('remember', 'remembrance'),     # 动词 → 名词
    ('mean', 'meaningful'),          # 动词 → 形容词
    ('friend', 'friendliness'),      # 名词 → 形容词
    ('help', 'helplessness'),        # 动词 → 名词
    ('problem', 'problematic'),      # 名词 → 形容词
    ('use', 'useful'),              # 名词/动词 → 形容词
    ('idea', 'idealism'),           # 名词 → 名词（抽象化派生）
    ('face', 'facial'),             # 名词 → 形容词
}


# ---------------- 自动批次（2026-10-26 逐项排查，口径见 _apply_force_auto.py） ----------------
# 这批是脚本按「源标派生 + 被判 sibling 折叠 + 换后缀且变词性 + 常用真词」四条口径筛出的，
# 与上面手工白名单同效：让 relation() 直接判 derived，从折叠的同根词组移到默认展开的派生组。
# ⚠ 未经逐条人工复核，若发现噪声直接删对应行即可（改完重跑 _gen_wordfam.py all + _gen_form_js.py）。
FORCE_DERIVED_AUTO = {
    ('abolish', 'abolition'),          # -ition 废除
    ('absent', 'absence'),          # -ence 缺席
    ('abundant', 'abundance'),          # -ance 丰富
    ('academic', 'academy'),          # -y 学院
    ('adolescent', 'adolescence'),          # -ence 青春期
    ('affluent', 'affluence'),          # -ence 富裕
    ('aggression', 'aggressive'),          # -ive 侵略的
    ('alternative', 'alternation'),          # -ation 交替
    ('ambient', 'ambience'),          # -ence 环境
    ('ambiguous', 'ambiguity'),          # -ity 含糊不清
    ('ambition', 'ambitious'),          # -ious 有野心的
    ('anger', 'angry'),          # -ry 生气的
    ('anonymous', 'anonymity'),          # -ity 匿名
    ('anxious', 'anxiety'),          # -ty 焦虑
    ('appreciate', 'appreciable'),          # -able 可感知的
    ('arrogant', 'arrogance'),          # -ance 傲慢
    ('automatic', 'automate'),          # -e 使自动化
    ('automatic', 'automation'),          # -ion 自动化
    ('aviation', 'aviate'),          # -ate 飞行
    ('axis', 'axial'),          # -al 轴的
    ('brilliant', 'brilliance'),          # -ance 光辉
    ('caution', 'cautiously'),          # -iously 慎重地
    ('celebrate', 'celebrant'),          # -ant 司仪
    ('celebrate', 'celebrity'),          # -ity 名人
    ('christ', 'christian'),          # -ian 基督徒
    ('coherent', 'coherence'),          # -ence 条理清晰
    ('confident', 'confidence'),          # -ence 信心
    ('contaminate', 'contaminant'),          # -ant 致污物
    ('convenient', 'convenience'),          # -ence 便利
    ('darkness', 'darken'),          # -en 使变暗
    ('darkness', 'darkly'),          # -ly 暗地
    ('deafen', 'deafness'),          # -ness 聋
    ('deceptive', 'deception'),          # -ion 欺骗
    ('decision', 'decisive'),          # -ive 决定性的
    ('decisive', 'decision'),          # -ion 决定
    ('decoration', 'decorative'),          # -ative 装饰性的
    ('decorative', 'decoration'),          # -ation 装饰
    ('deepen', 'deeply'),          # -ly 深刻地
    ('deeply', 'deepen'),          # -en 加深
    ('definitely', 'definition'),          # -ion 定义
    ('definition', 'definitive'),          # -itive 权威的
    ('deflection', 'deflected'),          # -ed 偏斜的
    ('deformation', 'deformed'),          # -ed 畸形的
    ('degradation', 'degraded'),          # -ed 堕落的
    ('degradation', 'degrading'),          # -ing 有辱人格的
    ('deliberately', 'deliberation'),          # -ion 深思
    ('delighted', 'delightful'),          # -ful 令人愉快的
    ('delighted', 'delightfully'),          # -fully 愉快地
    ('delusion', 'delusive'),          # -ive 欺骗的
    ('density', 'densely'),          # -ly 密集地
    ('dental', 'dentist'),          # -ist 牙医
    ('dental', 'denture'),          # -ure 假牙
    ('dentist', 'dental'),          # -al 牙齿的
    ('dependant', 'dependent'),          # -ent 依赖的
    ('dependent', 'dependable'),          # -able 可靠的
    ('dependent', 'dependence'),          # -ence 依赖
    ('depression', 'depressed'),          # -ed 沮丧的
    ('description', 'descriptive'),          # -ive 描写的
    ('desperately', 'desperation'),          # -ion 绝望
    ('destination', 'destined'),          # -ed 注定的
    ('destruction', 'destructive'),          # -ive 破坏性的
    ('destructive', 'destruction'),          # -ion 破坏
    ('detection', 'detectable'),          # -able 可察觉的
    ('detection', 'detective'),          # -ive 侦探
    ('detective', 'detectable'),          # -able 可察觉的
    ('detective', 'detection'),          # -ion 察觉
    ('detective', 'detector'),          # -or 探测器
    ('detector', 'detectable'),          # -able 可察觉的
    ('detector', 'detective'),          # -ive 侦探
    ('determination', 'determined'),          # -ed 坚决的
    ('development', 'developed'),          # -ed 发达的
    ('deviate', 'deviant'),          # -ant 偏差者
    ('devotion', 'devoted'),          # -ed 忠诚的
    ('difference', 'different'),          # -ent 不同的
    ('dignity', 'dignify'),          # -ify 使有尊严
    ('diligent', 'diligence'),          # -ence 勤奋
    ('directly', 'directness'),          # -ness 直接
    ('disagreement', 'disagreeable'),          # -able 令人不快的
    ('disappointment', 'disappointed'),          # -ed 失望的
    ('disappointment', 'disappointing'),          # -ing 令人失望的
    ('disapproval', 'disapproving'),          # -ing 不赞成的
    ('discrimination', 'discriminating'),          # -ing 有鉴赏力的
    ('disgusting', 'disgusted'),          # -ed 厌恶的
    ('disgusting', 'disgustful'),          # -ful 令人作呕的
    ('disillusioned', 'disillusionment'),          # -ment 幻灭
    ('disobedience', 'disobedient'),          # -ent 不服从的
    ('displacement', 'displaced'),          # -ed 流离失所的
    ('disposal', 'disposable'),          # -able 一次性的
    ('disposal', 'disposed'),          # -ed 有倾向的
    ('disruptive', 'disruption'),          # -ion 中断
    ('distance', 'distant'),          # -ant 遥远的
    ('distant', 'distance'),          # -ance 距离
    ('distill', 'distillery'),          # -ry 酿酒厂
    ('distinction', 'distinctive'),          # -ive 有特色的
    ('distinction', 'distinctly'),          # -ly 清楚地
    ('distinctly', 'distinction'),          # -ion 区别
    ('distortion', 'distorted'),          # -ed 歪曲的
    ('disturbance', 'disturbed'),          # -ed 不安的
    ('disturbance', 'disturbing'),          # -ing 令人不安的
    ('disturbing', 'disturbance'),          # -ance 扰乱
    ('disturbing', 'disturbed'),          # -ed 不安的
    ('diversify', 'diversity'),          # -ity 多样性
    ('division', 'divisive'),          # -ive 分裂的
    ('doctorate', 'doctoral'),          # -al 博士的
    ('dominant', 'dominance'),          # -ance 优势
    ('dominant', 'domination'),          # -ation 统治
    ('dominant', 'dominion'),          # -ion 统治权
    ('dominate', 'dominance'),          # -ance 优势
    ('dominate', 'dominant'),          # -ant 占优势的
    ('drainage', 'draining'),          # -ing 令人疲惫的
    ('dramatic', 'dramatize'),          # -ize 戏剧化
    ('dynamical', 'dynamics'),          # -ics 动力学
    ('eat', 'eatery'),          # -ry 餐馆
    ('economic', 'economist'),          # -ist 经济学家
    ('economical', 'economics'),          # -ics 经济学
    ('economical', 'economize'),          # -ize 节省
    ('economically', 'economic'),          # -ic 经济的
    ('economically', 'economics'),          # -ics 经济学
    ('economics', 'economic'),          # -ic 经济的
    ('educate', 'educational'),          # -ational 教育的
    ('education', 'educated'),          # -ed 受过教育的
    ('election', 'elective'),          # -ive 选举的
    ('electrical', 'electrician'),          # -ician 电工
    ('electrical', 'electricity'),          # -ity 电
    ('electrician', 'electrical'),          # -ical 电气的
    ('electricity', 'electrical'),          # -al 电气的
    ('electronics', 'electronic'),          # -ic 电子的
    ('electronics', 'electronically'),          # -ally 电子地
    ('elegant', 'elegance'),          # -ance 优雅
    ('elimination', 'eliminated'),          # -ed 淘汰的
    ('emerging', 'emergence'),          # -ence 出现
    ('emerging', 'emergent'),          # -ent 新兴的
    ('emigrate', 'emigrant'),          # -ant 移民
    ('eminent', 'eminence'),          # -ence 卓越
    ('emotional', 'emotionless'),          # -less 无情的
    ('empirical', 'empiricism'),          # -ism 经验主义
    ('employment', 'employable'),          # -able 可雇用的
    ('encouragement', 'encouraging'),          # -ing 鼓舞的
    ('ending', 'endless'),          # -less 无尽的
    ('endurance', 'enduring'),          # -ing 持久的
    ('engagement', 'engaged'),          # -ed 忙碌的
    ('engagement', 'engaging'),          # -ing 迷人的
    ('engineering', 'engineered'),          # -ed 设计的
    ('enjoyable', 'enjoyment'),          # -ment 乐趣
    ('enormous', 'enormity'),          # -ity 穷凶极恶
    ('entertainment', 'entertaining'),          # -ing 有趣的
    ('envious', 'envied'),          # -ed 令人羡慕的
    ('equality', 'equalize'),          # -ize 使平等
    ('equivalent', 'equivalence'),          # -ence 相等
    ('eradicate', 'eradicable'),          # -able 可根除的
    ('erosion', 'erosive'),          # -ive 腐蚀性的
    ('error', 'errant'),          # -ant 迷途的
    ('eruption', 'erupted'),          # -ed 喷发的
    ('eruption', 'erupting'),          # -ing 正在喷发的
    ('establishment', 'established'),          # -ed 既定的
    ('estimate', 'estimable'),          # -able 可估量的
    ('eternal', 'eternity'),          # -ity 永恒
    ('ethics', 'ethical'),          # -ical 伦理的
    ('ethics', 'ethically'),          # -ally 伦理上
    ('evacuate', 'evacuee'),          # -ee 被疏散者
    ('evaluation', 'evaluative'),          # -ative 评估的
    ('evaporation', 'evaporated'),          # -ed 脱水的
    ('evidence', 'evident'),          # -ent 明显的
    ('excellent', 'excellence'),          # -ence 优秀
    ('excitement', 'excitable'),          # -able 易激动的
    ('excitement', 'excited'),          # -ed 兴奋的
    ('excitement', 'exciting'),          # -ing 令人兴奋的
    ('exciting', 'excited'),          # -ed 兴奋的
    ('exciting', 'excitement'),          # -ment 兴奋
    ('exclusive', 'exclusion'),          # -ion 排除
    ('execution', 'executive'),          # -ive 主管
    ('executive', 'execution'),          # -ion 执行
    ('executive', 'executor'),          # -or 执行人
    ('exhaustion', 'exhausted'),          # -ed 精疲力竭的
    ('exhaustion', 'exhaustive'),          # -ive 彻底的
    ('existence', 'existent'),          # -ent 存在的
    ('expansion', 'expansive'),          # -ive 广阔的
    ('expectation', 'expectant'),          # -ant 期待的
    ('experimental', 'experimentation'),          # -ation 实验法
    ('experimentally', 'experimentation'),          # -ation 实验法
    ('experimentally', 'experimenter'),          # -er 实验者
    ('experimentation', 'experimental'),          # -al 实验的
    ('experimentation', 'experimentally'),          # -ally 实验上
    ('expertise', 'expertly'),          # -ly 熟练地
    ('explosion', 'explosive'),          # -ive 爆炸的
    ('explosive', 'explosion'),          # -ion 爆炸
    ('exposure', 'exposed'),          # -ed 暴露的
    ('expression', 'expressive'),          # -ive 有表现力的
    ('extension', 'extensive'),          # -ive 广泛的
    ('extensive', 'extension'),          # -ion 延长
    ('extravagant', 'extravagance'),          # -ance 奢侈
    ('extremely', 'extremism'),          # -ism 极端主义
    ('extremely', 'extremity'),          # -ity 极端
    ('fabrication', 'fabricated'),          # -ed 捏造的
    ('fairly', 'fairness'),          # -ness 公平
    ('fairness', 'fairly'),          # -ly 公平地
    ('faithful', 'faithless'),          # -less 无信的
    ('fascinating', 'fascinated'),          # -ed 入迷的
    ('fascinating', 'fascination'),          # -ion 魅力
    ('federal', 'federation'),          # -ation 联邦
    ('federation', 'federal'),          # -al 联邦的
    ('festival', 'festive'),          # -e 节日的
    ('finally', 'finality'),          # -ality 终结
    ('finally', 'finalize'),          # -ize 定稿
    ('financial', 'financier'),          # -er 金融家
    ('firmly', 'firmness'),          # -ness 坚定
    ('firmness', 'firmly'),          # -ly 坚定地
    ('fitting', 'fitted'),          # -ed 合身的
    ('fitting', 'fitter'),          # -er 试衣工
    ('fluctuation', 'fluctuating'),          # -ing 波动的
    ('following', 'follower'),          # -er 追随者
    ('fool', 'foolery'),          # -ry 蠢事
    ('foolish', 'foolery'),          # -ry 蠢行
    ('formulation', 'formulate'),          # -ate 配方
    ('foundation', 'founding'),          # -ing 创立
    ('founding', 'foundation'),          # -ation 基础
    ('founding', 'founder'),          # -er 创立者
    ('fragrant', 'fragrance'),          # -ance 芳香
    ('freedom', 'freely'),          # -ly 自由地
    ('freely', 'freedom'),          # -dom 自由
    ('freezing', 'freezer'),          # -er 冷冻机
    ('friendly', 'friendship'),          # -ship 友谊
    ('friendship', 'friendly'),          # -ly 友好的
    ('frighten', 'frightful'),          # -ful 可怕的
    ('frighten', 'frightfully'),          # -fully 可怕地
    ('fruitful', 'fruitless'),          # -less 无果的
    ('furnished', 'furnishing'),          # -ing 陈设
    ('generally', 'generality'),          # -ality 普遍性
    ('generally', 'generalization'),          # -ization 普遍化
    ('generally', 'generalize'),          # -ize 概括
    ('genetics', 'genetically'),          # -ally 遗传方面
    ('gently', 'gentleness'),          # -ness 温柔
    ('geographical', 'geographer'),          # -er 地理学者
    ('geographical', 'geographic'),          # -ic 地理的
    ('geometrical', 'geometric'),          # -ic 几何的
    ('geometrical', 'geometry'),          # -y 几何
    ('german', 'germanic'),          # -ic 日耳曼的
    ('glorious', 'glorify'),          # -ify 赞美
    ('goodness', 'goodly'),          # -ly 相当的
    ('greatly', 'greatness'),          # -ness 伟大
    ('green', 'greenery'),          # -ry 绿色植物
    ('happily', 'happiness'),          # -ness 幸福
    ('harassment', 'harassed'),          # -ed 疲惫的
    ('harassment', 'harassing'),          # -ing 骚扰的
    ('hardly', 'harden'),          # -en 变硬
    ('hardly', 'hardness'),          # -ness 困难
    ('heating', 'heater'),          # -er 加热器
    ('heavily', 'heaviness'),          # -ness 沉重
    ('hesitate', 'hesitant'),          # -ant 迟疑的
    ('hibernation', 'hibernate'),          # -ate 蛰伏
    ('hibernation', 'hibernating'),          # -ing 冬眠的
    ('highly', 'highness'),          # -ness 高尚
    ('historian', 'historic'),          # -ic 历史的
    ('homely', 'homey'),          # -y 像家一样的
    ('homogeneous', 'homogeneity'),          # -ity 同质性
    ('hopeful', 'hopelessly'),          # -lessly 绝望地
    ('horrible', 'horrify'),          # -ify 使恐惧
    ('horror', 'horrible'),          # -ible 可怕的
    ('horror', 'horrify'),          # -ify 使惊恐
    ('humanity', 'humanist'),          # -ist 人道主义者
    ('humiliation', 'humiliated'),          # -ed 丢脸的
    ('humiliation', 'humiliating'),          # -ing 丢脸的
    ('hunger', 'hungry'),          # -ry 饥饿的
    ('hysterical', 'hysterics'),          # -ics 歇斯底里发作
    ('iceland', 'icelandic'),          # -ic 冰岛的
    ('identity', 'identical'),          # -ical 相同的
    ('identity', 'identically'),          # -ically 相同地
    ('ignorance', 'ignorant'),          # -ant 无知的
    ('ignorant', 'ignorance'),          # -ance 无知
    ('illustration', 'illustrated'),          # -ed 有插图的
    ('illustration', 'illustrative'),          # -ative 说明性的
    ('imagination', 'imaginative'),          # -ative 有想象力的
    ('imitation', 'imitative'),          # -ative 模仿的
    ('immigrant', 'immigration'),          # -ation 移民
    ('immigrate', 'immigrant'),          # -ant 移民
    ('immigration', 'immigrant'),          # -ant 移民
    ('immunity', 'immunize'),          # -ize 使免疫
    ('impatient', 'impatience'),          # -ence 不耐烦
    ('impression', 'impressive'),          # -ive 感人的
    ('inaugurate', 'inaugural'),          # -al 就职的
    ('incandescent', 'incandescence'),          # -ence 白热
    ('incident', 'incidence'),          # -ence 发生率
    ('inclination', 'inclined'),          # -ed 倾向于的
    ('inclusive', 'inclusion'),          # -ion 包含
    ('independent', 'independence'),          # -ence 独立
    ('indication', 'indicative'),          # -ative 表示的
    ('indifferent', 'indifference'),          # -ence 冷漠
    ('indignant', 'indignation'),          # -ation 愤慨
    ('indignant', 'indignity'),          # -ity 侮辱
    ('infection', 'infected'),          # -ed 感染的
    ('infection', 'infectious'),          # -ious 传染的
    ('infectious', 'infection'),          # -ion 传染
    ('inflation', 'inflated'),          # -ed 夸张的
    ('information', 'informative'),          # -ative 提供信息的
    ('infusion', 'infused'),          # -ed 注入的
    ('initial', 'initiation'),          # -ation 开始
    ('initiative', 'initiation'),          # -ation 开始
    ('initiative', 'initiator'),          # -or 发起者
    ('injection', 'injected'),          # -ed 注入的
    ('innocent', 'innocence'),          # -ence 无罪
    ('innovation', 'innovative'),          # -ative 创新的
    ('insignificant', 'insignificance'),          # -ance 无意义
    ('insistent', 'insistence'),          # -ence 坚持
    ('instinctively', 'instinctive'),          # -e 本能的
    ('instruction', 'instructive'),          # -ive 有教育意义的
    ('instructor', 'instructive'),          # -ive 有启发的
    ('integrity', 'integral'),          # -al 完整的
    ('integrity', 'integrative'),          # -ative 综合的
    ('intelligence', 'intelligent'),          # -ent 聪明的
    ('intelligence', 'intelligible'),          # -ible 可理解的
    ('intelligent', 'intelligence'),          # -ence 智力
    ('intensity', 'intensify'),          # -ify 加强
    ('intensity', 'intensive'),          # -ive 集中的
    ('interaction', 'interactive'),          # -ive 交互的
    ('interference', 'interfering'),          # -ing 好干涉的
    ('interpretation', 'interpretive'),          # -ive 解释的
    ('intriguing', 'intrigue'),          # -e 密谋
    ('intriguing', 'intrigued'),          # -ed 感兴趣的
    ('intrusive', 'intrusion'),          # -ion 侵入
    ('intuition', 'intuitive'),          # -itive 直觉的
    ('invasion', 'invasive'),          # -ive 侵入的
    ('invention', 'inventive'),          # -ive 有创造力的
    ('inventor', 'inventive'),          # -ive 有创造力的
    ('investigation', 'investigative'),          # -ative 调查的
    ('ironically', 'ironical'),          # -ical 讽刺的
    ('irritate', 'irritable'),          # -able 易怒的
    ('irritate', 'irritant'),          # -ant 刺激物
    ('islam', 'islamic'),          # -ic 伊斯兰的
    ('japan', 'japanese'),          # -ese 日本的
    ('judicial', 'judicious'),          # -ous 明智的
    ('lamentation', 'lamentable'),          # -able 可悲的
    ('lamentation', 'lamenting'),          # -ing 悲伤的
    ('later', 'lateness'),          # -ness 迟
    ('leading', 'leader'),          # -er 领导者
    ('learned', 'learner'),          # -er 学习者
    ('learned', 'learning'),          # -ing 学问
    ('legislation', 'legislative'),          # -ative 立法的
    ('legitimate', 'legitimize'),          # -ize 使合法化
    ('liberation', 'liberated'),          # -ed 解放的
    ('lightly', 'lightness'),          # -ness 轻
    ('limited', 'limitation'),          # -ation 局限
    ('logistics', 'logistic'),          # -ic 后勤的
    ('lubricate', 'lubricant'),          # -ant 润滑剂
    ('magnetic', 'magnetism'),          # -ism 磁性
    ('magnificent', 'magnificence'),          # -ence 壮丽
    ('mathematics', 'mathematical'),          # -ical 数学的
    ('mathematics', 'mathematically'),          # -ally 数学上
    ('mechanical', 'mechanics'),          # -ics 力学
    ('medical', 'medication'),          # -ation 药物
    ('meditation', 'meditative'),          # -ative 沉思的
    ('merger', 'merged'),          # -ed 合并的
    ('mock', 'mockery'),          # -ry 嘲弄
    ('moisture', 'moisten'),          # -en 弄湿
    ('mortality', 'mortally'),          # -ally 致命地
    ('motivation', 'motivated'),          # -ed 有动力的
    ('musical', 'musician'),          # -ician 音乐家
    ('narration', 'narrative'),          # -ative 叙述
    ('narrative', 'narration'),          # -ation 讲述
    ('navigation', 'navigable'),          # -able 可航行的
    ('negotiate', 'negotiable'),          # -able 可谈判的
    ('obviously', 'obviousness'),          # -ness 明显
    ('opening', 'opener'),          # -er 开启者
    ('opening', 'openness'),          # -ness 开放
    ('operation', 'operative'),          # -ative 生效的
    ('orientation', 'oriented'),          # -ed 以…为导向的
    ('original', 'originate'),          # -ate 起源
    ('outwards', 'outward'),          # -ward 外面的
    ('overwhelming', 'overwhelmed'),          # -ed 不堪重负的
    ('pacific', 'pacifism'),          # -ism 和平主义
    ('pacific', 'pacifist'),          # -ist 和平主义者
    ('pacific', 'pacify'),          # -y 安抚
    ('paris', 'parisian'),          # -ian 巴黎人
    ('parking', 'parked'),          # -ed 停放的
    ('participate', 'participant'),          # -ant 参与者
    ('particularly', 'particularity'),          # -ity 特殊性
    ('paternal', 'paternity'),          # -ity 父系
    ('patient', 'patience'),          # -ence 耐心
    ('patriotic', 'patriotism'),          # -ism 爱国主义
    ('penalty', 'penalize'),          # -ize 处罚
    ('perception', 'perceptible'),          # -ible 可察觉的
    ('perception', 'perceptive'),          # -ive 敏锐的
    ('perception', 'perceptual'),          # -ual 知觉的
    ('perfectly', 'perfection'),          # -ion 完美
    ('permanent', 'permanence'),          # -ence 永久
    ('permission', 'permissible'),          # -ible 可允许的
    ('permission', 'permissive'),          # -ive 宽容的
    ('perpetual', 'perpetuate'),          # -ate 使永存
    ('perpetual', 'perpetuity'),          # -ity 永恒
    ('personality', 'personal'),          # -al 个人的
    ('personality', 'personally'),          # -ally 亲自
    ('personally', 'personality'),          # -ality 个性
    ('pertinent', 'pertinence'),          # -ence 中肯
    ('philosopher', 'philosophical'),          # -ical 哲学的
    ('philosopher', 'philosophically'),          # -ically 哲学上
    ('political', 'politician'),          # -ician 政治家
    ('politics', 'political'),          # -ical 政治的
    ('politics', 'politically'),          # -ally 政治上
    ('possession', 'possessive'),          # -ive 占有欲强的
    ('possibility', 'possibly'),          # -ly 可能
    ('possibly', 'possibility'),          # -ility 可能性
    ('prayer', 'praying'),          # -ing 祈祷
    ('precedent', 'precedence'),          # -ence 优先
    ('present', 'presence'),          # -ence 出席
    ('prevalent', 'prevalence'),          # -ence 普遍
    ('primary', 'primacy'),          # -cy 首位
    ('prohibition', 'prohibitive'),          # -itive 禁止的
    ('prominent', 'prominence'),          # -ence 突出
    ('prosperity', 'prosperous'),          # -ous 繁荣的
    ('protection', 'protective'),          # -ive 保护的
    ('publicize', 'publicist'),          # -ist 公关
    ('purity', 'purify'),          # -ify 净化
    ('quantity', 'quantify'),          # -ify 量化
    ('radiant', 'radiance'),          # -ance 光辉
    ('reading', 'readable'),          # -able 易读的
    ('reception', 'receptive'),          # -ive 善于接受的
    ('reciprocal', 'reciprocity'),          # -ity 互惠
    ('recognize', 'recognition'),          # -ition 认可
    ('relevant', 'relevance'),          # -ance 相关性
    ('reluctant', 'reluctance'),          # -ance 不情愿
    ('renovation', 'renovated'),          # -ed 翻新的
    ('resentment', 'resentful'),          # -ful 怨恨的
    ('resonance', 'resonant'),          # -ant 共鸣的
    ('resonance', 'resonate'),          # -ate 共振
    ('significant', 'significance'),          # -ance 重要性
    ('situation', 'situated'),          # -ed 位于…的
    ('skeptical', 'skepticism'),          # -ism 怀疑论
    ('sophisticated', 'sophistication'),          # -ion 精密
    ('specific', 'specify'),          # -y 指定
    ('statistics', 'statistical'),          # -ical 统计的
    ('stunning', 'stunner'),          # -er 绝色
    ('surgery', 'surgical'),          # -ical 外科的
    ('tactics', 'tactical'),          # -ical 战术的
    ('television', 'televise'),          # -e 电视播送
    ('terminal', 'termination'),          # -ation 结束
    ('terminate', 'terminable'),          # -able 可终止的
    ('terror', 'terrify'),          # -ify 恐吓
    ('tolerate', 'tolerance'),          # -ance 容忍
    ('typical', 'typify'),          # -ify 代表
    ('unanimous', 'unanimity'),          # -ity 一致同意
    ('utility', 'utilization'),          # -ization 利用
    ('utility', 'utilize'),          # -ize 利用
    ('various', 'variance'),          # -ance 差异
    ('various', 'variation'),          # -ation 变化
    ('various', 'variety'),          # -ty 多样
    ('vary', 'variety'),          # -ty 种类
    ('vegetation', 'vegetative'),          # -ative 植物性的
    ('vengeance', 'vengeful'),          # -ful 复仇心重的
    ('visualize', 'visually'),          # -ly 视觉上
    ('winter', 'wintry'),          # -ry 寒冬的
    ('absence', 'absent'),          # 反向补（派生词页里看不到词头）
    ('abundance', 'abundant'),          # 反向补（派生词页里看不到词头）
    ('adolescence', 'adolescent'),          # 反向补（派生词页里看不到词头）
    ('affluence', 'affluent'),          # 反向补（派生词页里看不到词头）
    ('aggressive', 'aggression'),          # 反向补（派生词页里看不到词头）
    ('ambiguity', 'ambiguous'),          # 反向补（派生词页里看不到词头）
    ('ambitious', 'ambition'),          # 反向补（派生词页里看不到词头）
    ('angry', 'anger'),          # 反向补（派生词页里看不到词头）
    ('anxiety', 'anxious'),          # 反向补（派生词页里看不到词头）
    ('appreciable', 'appreciate'),          # 反向补（派生词页里看不到词头）
    ('automation', 'automatic'),          # 反向补（派生词页里看不到词头）
    ('axial', 'axis'),          # 反向补（派生词页里看不到词头）
    ('celebrity', 'celebrate'),          # 反向补（派生词页里看不到词头）
    ('christian', 'christ'),          # 反向补（派生词页里看不到词头）
    ('confidence', 'confident'),          # 反向补（派生词页里看不到词头）
    ('convenience', 'convenient'),          # 反向补（派生词页里看不到词头）
    ('definition', 'definitely'),          # 反向补（派生词页里看不到词头）
    ('dependent', 'dependant'),          # 反向补（派生词页里看不到词头）
    ('diligence', 'diligent'),          # 反向补（派生词页里看不到词头）
    ('distinctive', 'distinction'),          # 反向补（派生词页里看不到词头）
    ('dominant', 'dominate'),          # 反向补（派生词页里看不到词头）
    ('dramatize', 'dramatic'),          # 反向补（派生词页里看不到词头）
    ('economics', 'economical'),          # 反向补（派生词页里看不到词头）
    ('economics', 'economically'),          # 反向补（派生词页里看不到词头）
    ('endless', 'ending'),          # 反向补（派生词页里看不到词头）
    ('ethical', 'ethics'),          # 反向补（派生词页里看不到词头）
    ('evident', 'evidence'),          # 反向补（派生词页里看不到词头）
    ('follower', 'following'),          # 反向补（派生词页里看不到词头）
    ('frightful', 'frighten'),          # 反向补（派生词页里看不到词头）
    ('generalization', 'generally'),          # 反向补（派生词页里看不到词头）
    ('generalize', 'generally'),          # 反向补（派生词页里看不到词头）
    ('glorify', 'glorious'),          # 反向补（派生词页里看不到词头）
    ('happiness', 'happily'),          # 反向补（派生词页里看不到词头）
    ('harden', 'hardly'),          # 反向补（派生词页里看不到词头）
    ('heater', 'heating'),          # 反向补（派生词页里看不到词头）
    ('historic', 'historian'),          # 反向补（派生词页里看不到词头）
    ('horrible', 'horror'),          # 反向补（派生词页里看不到词头）
    ('hungry', 'hunger'),          # 反向补（派生词页里看不到词头）
    ('identical', 'identity'),          # 反向补（派生词页里看不到词头）
    ('imaginative', 'imagination'),          # 反向补（派生词页里看不到词头）
    ('immigrant', 'immigrate'),          # 反向补（派生词页里看不到词头）
    ('impressive', 'impression'),          # 反向补（派生词页里看不到词头）
    ('incidence', 'incident'),          # 反向补（派生词页里看不到词头）
    ('independence', 'independent'),          # 反向补（派生词页里看不到词头）
    ('indicative', 'indication'),          # 反向补（派生词页里看不到词头）
    ('indignation', 'indignant'),          # 反向补（派生词页里看不到词头）
    ('integral', 'integrity'),          # 反向补（派生词页里看不到词头）
    ('intelligible', 'intelligence'),          # 反向补（派生词页里看不到词头）
    ('intensify', 'intensity'),          # 反向补（派生词页里看不到词头）
    ('intensive', 'intensity'),          # 反向补（派生词页里看不到词头）
    ('japanese', 'japan'),          # 反向补（派生词页里看不到词头）
    ('leader', 'leading'),          # 反向补（派生词页里看不到词头）
    ('learning', 'learned'),          # 反向补（派生词页里看不到词头）
    ('limitation', 'limited'),          # 反向补（派生词页里看不到词头）
    ('magnetism', 'magnetic'),          # 反向补（派生词页里看不到词头）
    ('mathematical', 'mathematics'),          # 反向补（派生词页里看不到词头）
    ('mechanics', 'mechanical'),          # 反向补（派生词页里看不到词头）
    ('musician', 'musical'),          # 反向补（派生词页里看不到词头）
    ('opener', 'opening'),          # 反向补（派生词页里看不到词头）
    ('originate', 'original'),          # 反向补（派生词页里看不到词头）
    ('participant', 'participate'),          # 反向补（派生词页里看不到词头）
    ('patience', 'patient'),          # 反向补（派生词页里看不到词头）
    ('perceptual', 'perception'),          # 反向补（派生词页里看不到词头）
    ('perfection', 'perfectly'),          # 反向补（派生词页里看不到词头）
    ('permissible', 'permission'),          # 反向补（派生词页里看不到词头）
    ('political', 'politics'),          # 反向补（派生词页里看不到词头）
    ('politician', 'political'),          # 反向补（派生词页里看不到词头）
    ('presence', 'present'),          # 反向补（派生词页里看不到词头）
    ('prevalence', 'prevalent'),          # 反向补（派生词页里看不到词头）
    ('prominence', 'prominent'),          # 反向补（派生词页里看不到词头）
    ('prosperous', 'prosperity'),          # 反向补（派生词页里看不到词头）
    ('protective', 'protection'),          # 反向补（派生词页里看不到词头）
    ('purify', 'purity'),          # 反向补（派生词页里看不到词头）
    ('quantify', 'quantity'),          # 反向补（派生词页里看不到词头）
    ('recognition', 'recognize'),          # 反向补（派生词页里看不到词头）
    ('significance', 'significant'),          # 反向补（派生词页里看不到词头）
    ('situated', 'situation'),          # 反向补（派生词页里看不到词头）
    ('statistical', 'statistics'),          # 反向补（派生词页里看不到词头）
    ('terrify', 'terror'),          # 反向补（派生词页里看不到词头）
    ('tolerance', 'tolerate'),          # 反向补（派生词页里看不到词头）
    ('utilization', 'utility'),          # 反向补（派生词页里看不到词头）
    ('utilize', 'utility'),          # 反向补（派生词页里看不到词头）
    ('variation', 'various'),          # 反向补（派生词页里看不到词头）
    ('variety', 'various'),          # 反向补（派生词页里看不到词头）
    ('variety', 'vary'),          # 反向补（派生词页里看不到词头）
    ('词头', '派生词'),          # 反向补（派生词页里看不到词头）
}

def relation(h, d):
    """判 d 相对 h 的关系：self / derived / root / sibling

    derived : d 由 h 派生（挂在本词名下是**对的**）
    root    : d 是 h 的词根或直接词基（act / actual ← actually，挂在这算「词根」行）
    sibling : 兄弟，跟 h 同源但不是 h 的派生 —— **不能**挂在本词名下当派生
    """
    hl, dl = h.lower(), d.lower()
    if hl == dl:
        return 'self'
    # 手工白名单：确凿的「同词变词性」派生（important→importance 之类），
    # 强制进派生组（默认展开），不被形态判据误判成同根兄弟而折叠。
    if (hl, dl) in FORCE_DERIVED or (hl, dl) in FORCE_DERIVED_AUTO:
        return 'derived'
    # 普通小写词 → 首字母大写的专有名词，不可能是派生，只是拼写巧合。
    # span→Spanish 就是这么错的：-ish 是后缀表里的合法项，但 Spanish 不是 span 造出来的。
    # 同理 franc→France（-e 也合法，但法国不是「法郎」派生的）。
    if d[:1].isupper() and h[:1].islower():
        return 'sibling'
    if _child_of(dl, hl):
        return 'derived'
    if _child_of(hl, dl):
        return 'root'
    return 'sibling'


def affix_of(h, d):
    """真实词缀：按 h→d 的实际词形差反推，不抄「构词」列。

      action   → -ion
      reaction → re-
      inactive → in-否定
      economic → -ic       （数据里写的是「词根」，错）
      ability  → -ity      （数据里写的是「-ility」，错）
      actually → 词根      （d 是 h 的词基）
    算不出来返回 ""，调用方再回落数据里的值。
    """
    hl, dl = h.lower(), d.lower()
    if hl == dl:
        return ""
    # 前缀派生：去掉前缀正好是 h（或 h 挂个后缀）
    for pre in PREFIXES:
        if not dl.startswith(pre) or len(dl) - len(pre) < 2:
            continue
        rest = dl[len(pre):]
        hit = rest == hl or any(
            rest.startswith(b) and rest[len(b):] in SUFFIX_SET
            for b in base_forms(hl) if len(b) >= 3)
        if hit:
            return (pre + '-否定') if pre in NEG_PREFIXES else (pre + '-')
    # 后缀派生：d 的后缀部分
    # -le → -ly 要先单独处理：capable→capably 是 capab+ly（不是 capabl+y=capablly），
    # 落到通用循环里会被切成 -y，显示成「capab 加 y」，是错的。
    if dl.endswith("ly") and hl.endswith("le") and dl in (hl[:-1] + "y", hl[:-2] + "ly"):
        return "-ly"
    for s in SUFFIXES:
        if not dl.endswith(s) or len(dl) - len(s) < 2:
            continue
        stem = dl[:-len(s)]
        if stem in base_forms(hl):
            return '-' + s
    # 拉丁音变（decide→decision / succeed→success），后缀按音变后的形态给
    ms = _morph_suffix(dl, hl)
    if ms:
        # 音变后的尾巴（-sion / -mission / -duct）不是通用后缀，直接写进「构词」列
        # 反而更难认。所以只挑真正通用的那截：ability 写 -ity、decision 写 -ion，
        # 认不出来的（success / product）老实写「词干音变」。
        for s in CORE_SUFFIXES:
            if dl.endswith(s) and len(dl) - len(s) >= 2:
                return '-' + s
        return '词干音变'
    # h 是 d 的派生 → d 是词根/词基
    if relation(h, d) == 'root':
        return '词根'
    return ""


def is_neg_affix(affix):
    a = (affix or "").strip()
    if a.endswith('-否定'):
        return True
    if a.endswith('-'):
        return a[:-1].lower() in NEG_PREFIXES
    return False


# ---------------- 同根词是否值得展示 ----------------
# 背景（2026-10-25 用户第三次报词形家族）：同根词组占全库七成，但质量最差。
# 根因在《改进/词族源数据》—— 那里把「复合词的构件」也写成 `词根`
# （football:foot n 脚 词根;ball n 球 词根），把拼写相似也拉成一族
# （late:lateness;latent;later;lately 出现在 relate 名下）。
# 这些挂进详情页等于告诉学生「football 由 foot + ball 组成」，纯噪音。
#
# 判据只删「能从形态上证明不是词族」的，拿不准的一律留（同根词组本来就默认收起）。

def _lcs_len(a, b):
    """最长公共子串长度。注意不是最长公共前缀 —— 前缀在这里会误判
    （relate / lateness 公共前缀 4 但没关系，press / depress 公共前缀 0 却是同根）。"""
    best = 0
    la = len(a)
    for i in range(la):
        for j in range(i + best + 1, la + 1):
            if a[i:j] in b:
                best = j - i
            else:
                break
    return best


def sibling_worth(head, sib, corpus, is_inflect=None, inflect_words=None):
    """同根词是否值得展示。返回 (保留, 原因)。原因 = 删除理由，None 表示保留。

    is_inflect(h, s) -> bool  由调用方注入（_gen_inflect 的复数/三态表）
    """
    hl, sl = head.lower(), sib.lower()
    if hl == sl:
        return False, "R 自指"
    # ① 屈折形式（plateaus / potatoes / thought）：屈折表已经列了，这里再来一遍是重复
    if is_inflect and is_inflect(hl, sl):
        return False, "INF 屈折形式"
    # ② 复合词构件：两个方向都要看
    #    a) 词头是复合词，同根词是它的构件（football ← foot / ball）
    #    b) 词头是构件，同根词是包着它的复合词（man ← layman / snowman）
    #    ad+mission / re+late 这类前缀派生要看前缀表排除，否则 admission←mission
    #    会被误判成复合词。
    if len(sl) >= 3:
        if hl.startswith(sl) and hl[len(sl):] in corpus:
            rest = hl[len(sl):]
            if rest not in _PREFIX_SET:
                return False, "CMP 复合构件"
        if hl.endswith(sl):
            rest = hl[:-len(sl)]
            if rest in corpus and rest not in _PREFIX_SET and sl not in _PREFIX_SET:
                return False, "CMP 复合构件"
    if len(hl) >= 3:
        for rest in (sl[len(hl):] if sl.startswith(hl) else None,
                     sl[:-len(hl)] if sl.endswith(hl) else None):
            if rest and rest in corpus and rest not in _SUFFIX_SET:
                return False, "CMP 复合构件"
    # ③ 拼写巧合：公共子串不到 3 个字母，是两次独立构词碰巧撞形
    #    （solution←soles、talent←tales、relate←lateness 这类）
    if _lcs_len(hl, sl) < 3:
        return False, "LCS 拼写巧合"
    # ④ 根本不成词（decem/novem/manu/mer/ful/sect/ferrum/viz）：
    #    只对 5 个字母以内的短串下手，长串多半是正确但生僻的派生词。
    if len(sl) <= 5 and sl not in corpus and (not inflect_words or sl not in inflect_words):
        return False, "NOTIN 非英语词"
    return True, None


_PREFIX_SET = set(PREFIXES)
_SUFFIX_SET = set(SUFFIXES)
