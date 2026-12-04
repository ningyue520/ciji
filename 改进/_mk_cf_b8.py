# -*- coding: utf-8 -*-
"""易混词 batch8（外部来源专项）：30 组，词对来自 GitHub ysl2/momo-markmap（墨墨背单词形近词汇总）。
中文取自词库；辨异/助记/例句为 AI 撰写，来源如实标注。只增不删双闸同 b1。
用法: python _mk_cf_b8.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

SRC = 'GitHub@ysl2/momo-markmap + AI整理'

G = [
 dict(type='形+音', src=SRC, rows=[
   ('head','头','头','n. 头/头脑；vt. 率领'),
   ('herd','兽群','兽群','n. 兽群/牧群；vt. 放牧'),
   ('herb','药草','药草','n. 药草/香草')],
   note='head 是"头/率领"，herd 是"兽群/放牧"，herb 是"药草"；三者只差一两个字母。',
   tip='h**ea**d 脑袋；h**er**d 一群；h**er**b 草字头→药草。',
   egs=['He is the **head** of the team.','A **herd** of cattle crossed the road.','This **herb** cures coughs.']),
 dict(type='形+音', src=SRC, rows=[
   ('equality','平等','平等','n. 平等/相等'),
   ('quality','品质','品质','n. 品质/质量')],
   note='equality 是"平等"（社会概念），quality 是"品质/质量"；一词之差，从平等到质量。',
   tip='e**qual**ity 平等；qu**al**ity 质→品质。',
   egs=['They fight for **equality**.','We check the **quality** of every batch.']),
 dict(type='形+音', src=SRC, rows=[
   ('tact','机智','机智','n. 机智/老练'),
   ('tack','大头钉','大头钉','n. 大头钉/行动方针；vt. 钉住')],
   note='tact 是"机智/得体"（抽象），tack 是"大头钉/方针"（具体，take a different tack 换路子）。',
   tip='ta**ct** 圆融→机智；ta**ck** 带 ck 像钉子→钉住。',
   egs=['She handled it with great **tact**.','Hammer the **tack** into the board.']),
 dict(type='形', src=SRC, rows=[
   ('prison','监狱','监狱','n. 监狱/监禁'),
   ('poisonous','有毒的','有毒','a. 有毒的/恶毒的')],
   note='prison 是"监狱"（关人的地方），poisonous 是"有毒的"（形容词）；拼写相近，词义词性都不同。',
   tip='pri**son** 关人→监狱；poi**sonous** 毒→有毒的。',
   egs=['He spent five years in **prison**.','Some **poisonous** mushrooms look edible.']),
 dict(type='形+音', src=SRC, rows=[
   ('strike','罢工','罢工','n./vt. 罢工/打击'),
   ('stroke','中风','中风','n. 中风/一笔/抚摩')],
   note='strike 是"罢工/打击"（动作猛），stroke 是"中风/一笔/轻抚"（医学或笔画）；词义词性都不同。',
   tip='str**ike** 打→罢工/打击；str**oke** 一笔→中风。',
   egs=['The workers voted to **strike**.','He suffered a **stroke** last year.']),
 dict(type='形+音', src=SRC, rows=[
   ('equal','平等的','平等','a. 平等的/相等的'),
   ('equate','使相等','使相等','vt. 使相等/视为平等')],
   note='equal 是"平等的"（形容词），equate 是"使相等"（动词，equate A with B 把 A 等同于 B）。',
   tip='eq**ual** 形容词收 l；eq**uate** 动词收 te。',
   egs=['All people are **equal**.','Do not **equate** wealth with happiness.']),
 dict(type='形+音', src=SRC, rows=[
   ('pedestrian','行人','行人','n. 行人/步行者'),
   ('heaven','天堂','天堂','n. 天堂/天空')],
   note='pedestrian 是"行人"（地上走的），heaven 是"天堂"（天上的）；词义词性都不同。',
   tip='ped**estrian** 脚走→行人；heav**en** 天上→天堂。',
   egs=['The **pedestrian** waited at the crossing.','Thank **heaven** you are safe.']),
 dict(type='形', src=SRC, rows=[
   ('incident','事件','事件','n. 事件/事变'),
   ('incidence','发生','发生','n. 发生率/影响范围')],
   note='incident 是"事件"（一件具体事），incidence 是"发生率"（统计概念，the incidence of cancer）。',
   tip='incid**ent** 一件事→事件；incid**ence** 率→发生率。',
   egs=['The **incident** was reported at once.','The **incidence** of flu rises in winter.']),
 dict(type='形+音', src=SRC, rows=[
   ('perish','毁灭','毁灭','vi./vt. 毁灭/丧生'),
   ('priest','牧师','牧师','n. 牧师/神父'),
   ('pride','骄傲','骄傲','n. 骄傲/自豪')],
   note='perish 是"毁灭/死亡"（动词），priest 是"牧师"（人），pride 是"骄傲"（情绪）；三者只差一两个字母。',
   tip='p**erish** 灭→毁灭；pr**iest** 神职人员→牧师；pr**ide** 心高→骄傲。',
   egs=['Thousands **perished** in the fire.','The **priest** led the prayer.','She takes **pride** in her work.']),
 dict(type='形+音', src=SRC, rows=[
   ('temple','庙宇','庙宇','n. 庙宇/太阳穴'),
   ('temporary','暂时的','暂时','a. 暂时的/临时的')],
   note='temple 是"庙宇/太阳穴"（名词），temporary 是"暂时的"（形容词）；词义词性都不同。',
   tip='tem**ple** 殿→庙宇；tem**porary** 有时限→暂时的。',
   egs=['We visited an old **temple**.','This is only a **temporary** solution.']),
 dict(type='形+音', src=SRC, rows=[
   ('egg','蛋','蛋','n. 蛋/卵'),
   ('ebb','退潮','退潮','n./vi. 退潮/衰退'),
   ('odd','古怪的','古怪','a. 古怪的/奇数的')],
   note='egg 是"蛋"，ebb 是"退潮/衰退"（at a low ebb 处于低谷），odd 是"古怪的/奇数的"。',
   tip='e**gg** 蛋；e**bb** 落潮→退潮；**odd** 零头→古怪的。',
   egs=['She boiled an **egg**.','His courage was at a low **ebb**.','What an **odd** thing to say.']),
 dict(type='形+音', src=SRC, rows=[
   ('violent','暴力的','暴力','a. 暴力的/猛烈的'),
   ('violet','紫罗兰','紫罗兰','n. 紫罗兰/紫色'),
   ('velvet','天鹅绒','天鹅绒','n. 天鹅绒')],
   note='violent 是"暴力的"（形容词），violet 是"紫罗兰/紫色"，velvet 是"天鹅绒"（两种物品）。',
   tip='vi**olent** 暴力；vi**olet** 花→紫罗兰；vel**vet** 绒→天鹅绒。',
   egs=['A **violent** storm hit the coast.','She picked a **violet**.','The dress was made of **velvet**.']),
 dict(type='形+音', src=SRC, rows=[
   ('suffer','遭受','遭受','vt./vi. 遭受/受苦'),
   ('sulfur','硫磺','硫磺','n. 硫/硫磺'),
   ('sulphur','硫磺','硫磺','n. 硫/硫磺（英式拼写）')],
   note='suffer 是"遭受/受苦"（动词），sulfur/sulphur 是"硫磺"（美式/英式两种拼写）。',
   tip='suf**fer** 受苦→遭受；sul**fur/phur** 元素硫。',
   egs=['Do not **suffer** in silence.','**Sulfur** smells like rotten eggs.']),
 dict(type='形+音', src=SRC, rows=[
   ('cigar','雪茄','雪茄','n. 雪茄'),
   ('vinegar','醋','醋','n. 醋'),
   ('silent','沉默的','沉默','a. 沉默的/无声的')],
   note='cigar 是"雪茄"，vinegar 是"醋"，silent 是"沉默的"；三个词外形相近，词义词性都不同。',
   tip='c**igar** 雪茄；vine**gar** 酸→醋；s**ilent** 无声→沉默的。',
   egs=['He lit a **cigar**.','Add a little **vinegar**.','The class went **silent**.']),
 dict(type='形+音', src=SRC, rows=[
   ('outcome','结果','结果','n. 结果/成果'),
   ('overcome','克服','克服','vt. 克服/战胜')],
   note='outcome 是"结果"（名词），overcome 是"克服/战胜"（动词）；over- 前缀相同，词性不同。',
   tip='out**come** 出来→结果；over**come** 越过→克服。',
   egs=['We await the **outcome**.','She **overcame** her fear.']),
 dict(type='形+音', src=SRC, rows=[
   ('rod','竿','竿','n. 竿/小枝'),
   ('rob','抢夺','抢夺','v. 抢夺/抢劫')],
   note='rod 是"竿/细棒"（名词），rob 是"抢夺"（动词）；一词之差，一物一动。',
   tip='r**od** 直棒→竿；r**ob** 劫→抢夺。',
   egs=['He bought a fishing **rod**.','They tried to **rob** the bank.']),
 dict(type='形', src=SRC, rows=[
   ('illiterate','文盲','文盲','n./a. 文盲/不识字的'),
   ('literate','学者','学者','n. 学者；a. 有读写能力的')],
   note='illiterate 是"文盲/不识字的"，literate 是"有文化的/有读写能力的"；il- 否定前缀一加，意思相反。',
   tip='**il**literate 不→文盲；literate 识字→学者。',
   egs=['Many adults remain **illiterate**.','A **literate** person reads daily.']),
 dict(type='形+音', src=SRC, rows=[
   ('praise','赞美','赞美','n./vt. 赞美/称赞'),
   ('comprise','包含','包含','vt. 包含/构成')],
   note='praise 是"赞美"（称赞），comprise 是"包含/由…组成"（组成）；词义词性都不同。',
   tip='pr**aise** 赞→赞美；com**prise** 合在一起→包含。',
   egs=['The film received high **praise**.','The team **comprises** five members.']),
 dict(type='形+音', src=SRC, rows=[
   ('equation','等式','等式','n. 等式/平衡'),
   ('equality','相等','相等','n. 平等/相等')],
   note='equation 是"等式"（数学），equality 是"平等"（社会）；词义词性都不同。',
   tip='equa**tion** 式→等式；equa**lity** 等→平等。',
   egs=['Solve the **equation** for x.','They demand **equality** before the law.']),
 dict(type='形', src=SRC, rows=[
   ('diverse','不同的','不同','a. 不同的/多种多样的'),
   ('diversion','转移','转移','n. 转移/消遣')],
   note='diverse 是"不同的/多样的"（形容词），diversion 是"转移/消遣"（名词，也指"改道"）。',
   tip='di**verse** 各异→不同的；di**version** 引开→转移。',
   egs=['The class is **diverse**.','The crash caused a traffic **diversion**.']),
 dict(type='形+音', src=SRC, rows=[
   ('deposit','存款','存款','n./vt. 存款/存放'),
   ('dispose','处理','处理','vt. 处理/布置')],
   note='deposit 是"存放/存款"（放进去），dispose 是"处理/处置"（安排掉）；词义词性都不同。',
   tip='de**posit** 往下放→存款；dis**pose** 摆开→处理。',
   egs=['I **deposited** the check.','**Dispose** of the waste properly.']),
 dict(type='形+音', src=SRC, rows=[
   ('penalty','处罚','处罚','n. 处罚/罚款'),
   ('pension','养老金','养老金','n. 养老金/退休金'),
   ('prisoner','囚犯','囚犯','n. 囚犯/犯人')],
   note='penalty 是"处罚"，pension 是"养老金"，prisoner 是"囚犯"；三个 -en- 词形近而义无关。',
   tip='pen**alty** 罚→处罚；pen**sion** 年金→养老金；pri**soner** 监→囚犯。',
   egs=['The **penalty** for speeding is steep.','He lives on a small **pension**.','The **prisoner** escaped twice.']),
 dict(type='形+音', src=SRC, rows=[
   ('skip','跳读','跳读','vi. 跳读/跳过'),
   ('skim','略读','略读','vt. 略读/撇去')],
   note='skip 是"跳过/略过"（不读），skim 是"略读/浏览"（快速读）；都表"不细读"，方式不同。',
   tip='sk**ip** 蹦过去→跳过；sk**im** 漂一层→略读。',
   egs=['**Skip** the boring parts.','**Skim** the text before class.']),
 dict(type='形+音', src=SRC, rows=[
   ('fixture','设备','设备','n. 固定物/设备'),
   ('texture','纹理','纹理','n. 纹理/质地')],
   note='fixture 是"固定装置/设备"（如 light fixture 灯具），texture 是"纹理/质地"（材料表面）。',
   tip='fix**ture** 固定→设备；tex**ture** 编织→纹理。',
   egs=['The light **fixture** flickered.','I love the **texture** of this fabric.']),
 dict(type='形+音', src=SRC, rows=[
   ('patent','专利权','专利权','n. 专利权/专利品'),
   ('parade','游行','游行','n./v. 游行/炫耀')],
   note='patent 是"专利/专利权"，parade 是"游行/列队"；词义词性都不同。',
   tip='pat**ent** 公开→专利；pa**rade** 展示→游行。',
   egs=['He holds a **patent** on the design.','The band led the **parade**.']),
 dict(type='形', src=SRC, rows=[
   ('determination','决心','决心','n. 决心/果断'),
   ('salute','致意','致意','vi./vt. 行礼/致意')],
   note='determination 是"决心"（名词，心理），salute 是"致意/敬礼"（动词，动作）；词义词性都不同。',
   tip='deter**mination** 定→决心；sa**lute** 举→致意。',
   egs=['Her **determination** paid off.','Soldiers **salute** the flag.']),
 dict(type='形+音', src=SRC, rows=[
   ('petty','琐碎的','琐碎','a. 琐碎的/小气的'),
   ('pity','遗憾','遗憾','n. 遗憾/怜悯')],
   note='petty 是"琐碎的/小气的"（形容词），pity 是"遗憾/怜悯"（名词）；一词之差。',
   tip='p**etty** 小→琐碎的；p**ity** 怜→遗憾。',
   egs=['Stop these **petty** arguments.','What a **pity** you cannot come.']),
 dict(type='形+音', src=SRC, rows=[
   ('marble','大理石','大理石','n. 大理石'),
   ('pebble','小圆石','小圆石','n. 小圆石/鹅卵石')],
   note='marble 是"大理石"（建筑材料），pebble 是"小圆石"（沙滩石头）；词义词性都不同。',
   tip='mar**ble** 大理石；peb**ble** 卵石。',
   egs=['The floor is **marble**.','The child threw a **pebble**.']),
 dict(type='形+音', src=SRC, rows=[
   ('explicit','清楚的','清楚','a. 清楚直言的'),
   ('exquisite','精致的','精致','a. 精致的/细腻的')],
   note='explicit 是"清楚直言的"（说得明白），exquisite 是"精致的/极美的"（做工细腻）。',
   tip='expl**icit** 说明白→清楚的；exqu**isite** 精→精致的。',
   egs=['Give **explicit** instructions.','An **exquisite** piece of jewelry.']),
 dict(type='形+音', src=SRC, rows=[
   ('siege','包围','包围','n./vt. 包围/围攻'),
   ('seize','抓住','抓住','vt. 抓住/扣押')],
   note='siege 是"包围/围攻"（军事围困，under siege 被围攻），seize 是"抓住/夺取"（一下拿住）。',
   tip='s**iege** 围→包围；s**eize** 抓→抓住。',
   egs=['The city was under **siege**.','Police **seized** the drugs.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
