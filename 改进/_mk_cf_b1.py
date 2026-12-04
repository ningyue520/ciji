# -*- coding: utf-8 -*-
"""易混词 batch1：把人工把关的经典易混组写进 拓展/04_易混词/ 对应字母末分片。
- 中文必须取自词库（按 key 校验，token 全中才收，否则标记不插）
- 只补「≥2 在库 且 ≥1 未覆盖 且 词集非现有组子集」的组
- 组号沿用该字母末分片既有前缀，续编
- 格式与 A_1.md 完全一致；例句中的 ** 由本数据自带
用法: python _mk_cf_b1.py [--apply]
"""
import re, json, os, glob, sys

ROOT = r'D:/软件实现/单词记忆软件'
WB   = ROOT + r'/下方中文释义版/源码/词库数据.js'
CFJS = ROOT + r'/下方中文释义版/源码/wordnote_cf.js'
BASE = ROOT + r'/拓展/04_易混词'

def norm(s):
    return re.sub(r'[\s,，;；.。、/()（）·…\-]', '', s)

def load_lib():
    raw = open(WB, encoding='utf-8').read()
    books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
    info = {}
    for tag in ('gk', 'cet4', 'cet6', 'ky'):
        for e in books[tag]:
            w = e['word'].lower()
            alltext = ' '.join(m.get('text', '') for m in e.get('meanings', []))
            if w not in info:
                info[w] = norm(alltext)
    return info

def load_cf():
    raw = open(CFJS, encoding='utf-8').read()
    def grab(n):
        s = raw.index('const '+n+'=')+len('const '+n+'=')
        x = raw.find('\nconst ', s)
        return json.loads(raw[s:x if x != -1 else len(raw)].strip().rstrip(';'))
    ix = grab('WN_CF_IX'); cf = grab('WN_CF')
    covered = set(ix.keys())
    sigs = [frozenset(w.lower() for w, _, _ in v[2]) for v in cf.values()]
    return covered, sigs

# ---- 人工把关的经典易混组 ----
# 每组: type, rows[(word, cn_display, key, 关键区别)], note, tip, egs[完整句子含**], src
G = [
 dict(type='形+音', rows=[
   ('then','然后；当时','然后','副词，表时间顺序"接着/那时"'),
   ('than','比；除…外','比','连词/介词，只用于比较"比"')],
   note='than 引出比较对象（-er/more…than），then 表示时间先后顺序。',
   tip='th**a**n 的 a 联想到 compare（比）；th**e**n 的 e 联想到 time（然后）。',
   egs=['He runs faster **than** his teammate.','Finish the draft first, **then** revise it.']),
 dict(type='音', rows=[
   ('their','他们的','他们','物主代词，后面必须接名词'),
   ('there','在那里','在那里','副词，表地点或"存在有"'),
   ("they're",'他们是（= they are）',None,'= they are 的缩约，带撇号',True)],
   note='their 后接名词表"他们的"，there 表"那里/存在"，they\'re = they are。',
   tip='th**ei**r 有 i→所属；th**ere** 含 here→地点；they\'r**e** 带撇=缩约。',
   egs=['**Their** team won the game again.','Please put the box over **there**.',"**They're** ready to leave now."]),
 dict(type='义', rows=[
   ('assume','假定；承担','假定','主观设定为前提，依据可不足'),
   ('presume','假定；推测','假定','据迹象推断；或"擅自"(presume on)')],
   note='都译"假定"：assume 侧重主观设定前提，presume 侧重据一定迹象推测或"擅自"。',
   tip='pre**sume** 带 pre→事先就倾向于认定（擅自/据前推断）。',
   egs=["Let's **assume** the plan works.","I **presume** you two have met before."]),
 dict(type='音', rows=[
   ('way','路；方法','路','名词，道路/方法'),
   ('weigh','称…重量；权衡','称','动词，称重/权衡（gh 不发音）')],
   note='way 是"路/方法"（名词），weigh 是"称重/权衡"（动词）；gh 不发音，读 /weɪ/。',
   tip='w**eigh** 多一组 gh→掂"重量"；way 就是"道路"。',
   egs=['Show me the **way** to the station.','**Weigh** the flour before you bake.']),
 dict(type='形+义', rows=[
   ('persecute','迫害；困扰','迫害','因信仰等残酷迫害、刁难'),
   ('prosecute','起诉；告发','起诉','依法起诉、检举；彻底进行')],
   note='persecute 是"迫害/刁难"（不正当），prosecute 是"依法起诉"（正当法律程序）。',
   tip='prose**cute** 走法律"程序"起诉；perse**cute** 被人"迫害"。',
   egs=['They were **persecuted** for their beliefs.','The state will **prosecute** the offender.']),
 dict(type='音', rows=[
   ('cue','提示；线索','提示','提示、暗示（take one\'s cue from）'),
   ('queue','队列；一队人','队列','排队的长队；排队')],
   note='cue 是"提示/暗示"，queue 是"队列/排队"；两词同读 /kjuː/。',
   tip='qu**eue** 拖一长串 e 像排成的"长队"；cue 短促=一个"提示"。',
   egs=['He took his **cue** from the director.','We joined the **queue** for tickets.']),
 dict(type='形+义', rows=[
   ('perspective','视角；看法','视角','名词，观点/透视/远景'),
   ('prospective','预期的；将来的','预期','形容词，未来的、有希望的')],
   note='perspective 是"视角/看法"（名词），prospective 是"未来的/预期的"（形容词）。',
   tip='pro**spective** 看"前方"→将来的；per**spective** 透过→透视/视角。',
   egs=['Try to see it from a new **perspective**.','**Prospective** buyers are welcome to visit.']),
 dict(type='音', rows=[
   ('rain','雨；下雨','雨','雨水；下雨'),
   ('reign','统治；当政','统治','君主统治、当政（reign over）'),
   ('rein','缰绳；支配','缰绳','缰绳；控制（the reins）')],
   note='rain 是"雨"，reign 是"统治"，rein 是"缰绳/掌控"；三者同读 /reɪn/。',
   tip='r**ai**n 天上降"水"；r**eign** 有 g→君王"统治"；r**ein** 勒"缰绳"。',
   egs=['It began to **rain** heavily.','The queen **reigned** for fifty years.','He pulled the **reins** to stop the horse.']),
 dict(type='音', rows=[
   ('root','根；根源','根','根、根源（the root of the problem）'),
   ('route','路线；路径','路线','路线、路途（a bus route）')],
   note='root 是"根/根源"，route 是"路线/路径"；义无关，勿因形近写混。',
   tip='r**oot** 双 o 像树"根"；r**oute** 走出去→"路线"。',
   egs=['Money is the **root** of the problem.','This bus **route** goes downtown.']),
 dict(type='音', rows=[
   ('son','儿子','儿子','儿子（家庭成员）'),
   ('sun','太阳；阳光','太阳','太阳、日光')],
   note='son 是"儿子"，sun 是"太阳"；同读 /sʌn/，靠拼写和上下文区分。',
   tip='s**o**n 家里的小"儿**子**"；s**u**n 圆圆的"太阳"。',
   egs=['Their **son** just turned five.','The **sun** rises in the east.']),
 dict(type='形+义', rows=[
   ('straight','直的；直接地','直','形容词/副词，直的、直接地'),
   ('strait','海峡；困境','海峡','名词，海峡；困境（dire straits）')],
   note='straight 是"直/直接"（形/副），strait 是"海峡/困境"（名）；strait 拼写短一格。',
   tip='str**aigh**t 笔"直"；str**ai**t 短→"海峡"窄。',
   egs=['Draw a **straight** line here.','The ship crossed the narrow **strait**.']),
 dict(type='音', rows=[
   ('to','到；向','到','介词/不定式符号，"到、向"'),
   ('too','也；太','也','副词，"也/太"'),
   ('two','二','二','数词"二"')],
   note='to 表方向/不定式，too 表"也/太"，two 是数字"二"；三者也同音 /tuː/。',
   tip='t**o** 最短=介词"到"；t**oo** 双 o=还有"太/也"；t**wo** 带 w=数字"二"。',
   egs=['I am going **to** school.','This bag is **too** heavy.','I have **two** brothers.']),
 dict(type='形+音', rows=[
   ('troop','军队；一群','军队','军队、一群（人或动物）'),
   ('troupe','团；班','团','演员等的演出团、戏班')],
   note='troop 指"军队/一群"，troupe 专指"演出团/戏班"。',
   tip='trou**pe** 多一组字母、和 perform 有关→"演出团"。',
   egs=['A **troop** of children ran past.','The dance **troupe** toured Europe.']),
 dict(type='形+音', rows=[
   ('vary','改变；变化','改变','动词，变化、使多样化'),
   ('very','非常；真正的','非常','副词"非常"；形容词"恰好的"')],
   note='vary 是动词"变化"，very 是副词"非常/恰好"；只差中间 a/e。',
   tip='v**ary** 的 a 像 change（变）；v**ery** 加强语气"非常"。',
   egs=['Prices **vary** from shop to shop.','This is a **very** good book.']),
 dict(type='音', rows=[
   ('ware','货物；陶器','货物','名词，货品/器皿（earthenware 陶器）'),
   ('wear','穿着；磨损','穿','动词，穿戴/磨损；名词"服装"')],
   note='ware 是"货物/器物"（名），wear 是"穿/戴/磨损"（动）；同读 /weə(r)/。',
   tip='w**are** 和市场商品有关→"货"；w**ear** 穿在"身"上。',
   egs=['The merchant sold his **ware** cheaply.','I **wear** a warm coat in winter.']),
 dict(type='音', rows=[
   ('which','哪一个','哪','代词/定语，"哪一个"'),
   ('witch','巫婆；女巫','巫','名词，女巫、巫婆')],
   note='which 表选择"哪一个"，witch 是"女巫"；词性词义都不同，仅音同。',
   tip='whi**tch** 有 t→"巫"婆；whi**ch** 疑问"哪一个"。',
   egs=['**Which** color do you prefer?','The old **witch** cast a spell.']),
 dict(type='形+音', rows=[
   ('wood','木材；木制品','木材','名词，木头/树林'),
   ('would','将；愿意','将','情态动词，"将要/愿意"(will 的过去式)')],
   note='wood 是"木头"（名），would 是情态动词"将/愿"；拼写只差一格。',
   tip='w**ood** 双 o 像树"木"；w**ould** 是 will 的过去式。',
   egs=['The table is made of **wood**.','I **would** go if I had time.']),
]

def file_targets():
    """每字母末分片 -> (文件路径, 组号前缀, 下一序号)"""
    tgt = {}
    files = glob.glob(BASE + '/*.md')
    best = {}
    for f in files:
        b = os.path.basename(f)[:-3]
        if b in ('说明', 'README') or b.startswith('_'):
            continue
        L = b[0]
        m = re.search(r'_(\d+)$', b)
        N = int(m.group(1)) if m else 0
        if L not in best or N > best[L][0]:
            best[L] = (N, f, b)
    for L, (N, f, b) in best.items():
        gids = [re.match(r'^## 组 (\S+)', l.rstrip()).group(1)
                for l in open(f, encoding='utf-8') if l.startswith('## 组 ')]
        if not gids:
            continue
        prefix = gids[0].rsplit('-', 1)[0]
        seq = max(int(g.rsplit('-', 1)[1]) for g in gids)
        tgt[L] = {'path': f, 'prefix': prefix, 'seq': seq}
    return tgt

def render(gid, g):
    words = ' / '.join(w for w, *_ in g['rows'])
    lines = ['\n## 组 %s　%s　〔%s〕\n' % (gid, words, g['type']),
             '| 词 | 中文 | 关键区别 |', '|---|---|---|']
    for r in g['rows']:
        w, cn = r[0], r[1]
        diff = r[3]
        lines.append('| **%s** | %s | %s |' % (w, cn, diff))
    lines.append('')
    lines.append('**辨异点**：' + g['note'])
    lines.append('**助记**：' + g['tip'])
    lines.append('**最小辨析例句**：')
    for s in g['egs']:
        lines.append('- ' + s)
    lines.append('')
    lines.append('**来源**：' + g.get('src', '词典 + AI整理'))
    lines.append('')
    lines.append('---')
    return '\n'.join(lines) + '\n'

def process(G, apply=False):
    lib = load_lib()
    covered, sigs = load_cf()
    tgt = file_targets()
    seq_used = {L: tgt[L]['seq'] for L in tgt}

    kept, skipped = [], []
    for g in G:
        words = [r[0].lower() for r in g['rows']]
        inlib = [w in lib for w in words]
        # 校验中文取自词库（超纲词跳过校验）
        bad_cn = None
        for r in g['rows']:
            w, cn, key = r[0].lower(), r[1], r[2]
            if len(r) > 4 and r[4]:   # 超纲标记
                continue
            if key is None or w not in lib:
                bad_cn = '中文无法校验/不在库: ' + w; break
            toks = [t for t in re.split(r'[；;，,]', cn) if t and t != '（= they are）']
            if not all(norm(t) and norm(t) in lib[w] for t in toks):
                bad = [t for t in toks if norm(t) not in lib[w]]
                bad_cn = '中文非词库原文 %s: %s' % (w, bad); break
        if bad_cn:
            skipped.append((words, bad_cn)); continue
        n_in = sum(inlib)
        n_miss = sum(1 for w in words if w in lib and w not in covered)
        if n_in < 2:
            skipped.append((words, '在库成员<2')); continue
        if n_miss < 1:
            skipped.append((words, '全部已覆盖，无增量')); continue
        sig = frozenset(words)
        # 只增不删闸：新组是现有组子集→无增量跳过；是现有组超集→会删现有组，标记不插
        if any(sig <= s for s in sigs):
            skipped.append((words, '词集是现有组子集，去重跳过')); continue
        if any(s < sig for s in sigs):
            supers = ['/'.join(sorted(s)) for s in sigs if s < sig]
            skipped.append((words, '会吞掉更小的现有组(违反只增不删)，标记不插: ' + '; '.join(supers[:3]))); continue
        kept.append((g, words, sig))

    print('保留 %d 组，跳过 %d 组' % (len(kept), len(skipped)))
    for w, why in skipped:
        print('  [标记/跳过]', '/'.join(w), '->', why)

    if not apply:
        print('\n--- DRY RUN，预览将写入的组号 ---')
        tmp = dict(seq_used)
        for g, words, sig in kept:
            L = words[0][0].upper(); t = tgt[L]; tmp[L] += 1
            print('  %s  -> %s  组号 %s-%03d  (%s)' % (
                '/'.join(words), os.path.basename(t['path']), t['prefix'], tmp[L], g['type']))
        return kept

    new_sigs = list(sigs)
    for g, words, sig in kept:
        L = words[0][0].upper(); t = tgt[L]
        seq_used[L] += 1
        gid = '%s-%03d' % (t['prefix'], seq_used[L])
        block = render(gid, g)
        with open(t['path'], 'a', encoding='utf-8') as fh:
            fh.write(block)
        new_sigs.append(sig)
        print('  [写入]', gid, '/'.join(words), '->', os.path.basename(t['path']))
    return kept

def main():
    apply = '--apply' in sys.argv
    process(G, apply)


if __name__ == '__main__':
    main()
