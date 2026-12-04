# -*- coding: utf-8 -*-
"""易混词 batch11（自挖候选 1）：30 组形近/词族对，来自 _mine_form_cf.py 候选池。
中文取自词库；来源：机筛候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b11.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'

G = [
 dict(type='形+音', src=SRC, rows=[
   ('important','重要的','重要','a. 重要的/有地位的'),
   ('importance','重要','重要','n. 重要性/重要地位')],
   note='important 是"重要的"（形容词），importance 是"重要性"（名词）；词尾 -t/-ce 决定词性。',
   tip='import**ant** 形容词收 t；import**ance** 名词收 ce。',
   egs=['This is an **important** meeting.','The **importance** of sleep is clear.']),
 dict(type='形+音', src=SRC, rows=[
   ('president','总统','总统','n. 总统/总裁/校长'),
   ('presidency','总统职权','总统职权','n. 总统职位/任期')],
   note='president 是"总统/校长"（人），presidency 是"总统职权/任期"（职位）；-t/-cy 后缀区分人与职位。',
   tip='presid**ent** 人→总统；presid**ency** 职位→职权。',
   egs=['The **president** gave a speech.','During his **presidency**, laws changed.']),
 dict(type='形+音', src=SRC, rows=[
   ('probably','大概','大概','adv. 大概/或许'),
   ('probable','很可能的','很可能','a. 很可能的')],
   note='probably 是"大概"（副词，修饰动词），probable 是"很可能的"（形容词，It is probable that…）。',
   tip='prob**ably** 副词收 ly；prob**able** 形容词收 le。',
   egs=['It will **probably** rain.','Success is highly **probable**.']),
 dict(type='形', src=SRC, rows=[
   ('usually','通常','通常','adv. 通常'),
   ('unusually','不寻常地','不寻常','adv. 不寻常地/异常地')],
   note='usually 是"通常"，unusually 是"不寻常地"；un- 否定前缀一加，意思相反。',
   tip='**usual**ly 通常；un**usual**ly 不→不寻常。',
   egs=['I **usually** walk to work.','It is **unusually** cold today.']),
 dict(type='形', src=SRC, rows=[
   ('evidence','根据','根据','n. 根据/证据'),
   ('evident','显然的','显然','a. 显然的/明显的')],
   note='evidence 是"证据"（名词），evident 是"显然的"（形容词，It is evident that…）；词尾 -ce/-t 区分。',
   tip='evid**ence** 名词收 ce；evid**ent** 形容词收 t。',
   egs=['The **evidence** is strong.','It is **evident** that he lied.']),
 dict(type='形+音', src=SRC, rows=[
   ('certainly','确定地','确定','adv. 确定地/当然'),
   ('certainty','确定','确定','n. 确定/确实的事')],
   note='certainly 是"确定地"（副词，当然），certainty 是"确定性"（名词，with certainty 有把握地）。',
   tip='certain**ly** 副词收 ly；certain**ty** 名词收 ty。',
   egs=['I will **certainly** help.','We cannot say with **certainty**.']),
 dict(type='形+音', src=SRC, rows=[
   ('consider','考虑','考虑','v. 考虑/认为'),
   ('consumer','消费者','消费者','n. 消费者/用户')],
   note='consider 是"考虑"（动词，用心思），consumer 是"消费者"（名词，人）；词义词性都不同。',
   tip='con**sider** 想→考虑；con**sumer** 消耗→消费者。',
   egs=['**Consider** all the options.','**Consumer** demand is rising.']),
 dict(type='形+音', src=SRC, rows=[
   ('independent','独立的','独立','a. 独立的/自主的'),
   ('independence','独立','独立','n. 独立/自主')],
   note='independent 是"独立的"（形容词），independence 是"独立"（名词）；词尾 -t/-ce 区分。',
   tip='independ**ent** 形容词收 t；independ**ence** 名词收 ce。',
   egs=['She is financially **independent**.','The country gained **independence**.']),
 dict(type='形+音', src=SRC, rows=[
   ('competition','竞争','竞争','n. 竞争/竞赛'),
   ('competitive','竞争的','竞争','a. 竞争的/有竞争力的')],
   note='competition 是"竞争/比赛"（名词），competitive 是"有竞争力的"（形容词）；-tion/-tive 后缀区分。',
   tip='compet**ition** 事→竞争；compet**itive** 性→竞争的。',
   egs=['The **competition** was fierce.','Our prices are **competitive**.']),
 dict(type='形+音', src=SRC, rows=[
   ('necessary','必要的','必要','a. 必要的/必需的'),
   ('necessarily','必然地','必然','adv. 必然地/不一定')],
   note='necessary 是"必要的"（形容词），necessarily 是"必然地"（副词，not necessarily 未必）。',
   tip='necess**ary** 形容词；necess**arily** 副词收 ly。',
   egs=['Sleep is **necessary**.','Expensive does not **necessarily** mean good.']),
 dict(type='形+音', src=SRC, rows=[
   ('reality','实在','实在','n. 现实/事实'),
   ('realize','实现','实现','vt. 实现/了解到')],
   note='reality 是"现实"（名词），realize 是"实现/认识到"（动词）；词尾 -ty/-ze 区分。',
   tip='real**ity** 名词收 ty；real**ize** 动词收 ze。',
   egs=['Face **reality**.','**Realize** your dreams.']),
 dict(type='形+音', src=SRC, rows=[
   ('structure','结构','结构','n. 结构/构造'),
   ('structural','结构的','结构','a. 结构的/建筑上的')],
   note='structure 是"结构"（名词），structural 是"结构的"（形容词，structural problems 结构性问题）。',
   tip='struct**ure** 名词收 e；struct**ural** 形容词收 al。',
   egs=['The **structure** is sound.','**Structural** changes are needed.']),
 dict(type='形+音', src=SRC, rows=[
   ('technical','技术上的','技术','a. 技术上的/专门的'),
   ('technician','技师','技师','n. 技师/技术员')],
   note='technical 是"技术上的"（形容词），technician 是"技师"（人）；-al/-ian 后缀区分形与人和词性。',
   tip='techn**ical** 与技术有关；techn**ician** 人→技师。',
   egs=['He solved a **technical** problem.','A **technician** fixed the machine.']),
 dict(type='形+音', src=SRC, rows=[
   ('nuclear','核子的','核','a. 核的/原子能的'),
   ('nucleus','核心','核心','n. 原子核/核心')],
   note='nuclear 是"核的/原子能的"（形容词，nuclear power 核电），nucleus 是"原子核/核心"（名词）。',
   tip='nu**clear** 形容词收 ar；nu**cleus** 名词收 us。',
   egs=['A **nuclear** plant was built.','The **nucleus** of the cell.']),
 dict(type='形+音', src=SRC, rows=[
   ('assistant','助手','助手','n. 助手/助理'),
   ('assistance','协助','协助','n. 协助/援助')],
   note='assistant 是"助手"（人），assistance 是"协助"（事）；-ant/-ance 后缀区分人与事。',
   tip='assist**ant** 人→助手；assist**ance** 事→协助。',
   egs=['She hired an **assistant**.','Thank you for your **assistance**.']),
 dict(type='形+音', src=SRC, rows=[
   ('advanced','先进的','先进','a. 高级的/先进的'),
   ('advance','前进','前进','n./v. 前进/进展')],
   note='advanced 是"先进的/高级的"（形容词，advanced course 高级课程），advance 是"前进"（名/动）。',
   tip='adv**anced** 已前行→先进；adv**ance** 行→前进。',
   egs=['An **advanced** learner.','Technology continues to **advance**.']),
 dict(type='形+音', src=SRC, rows=[
   ('mistake','错误','错误','n. 错误；vt. 弄错'),
   ('mistaken','犯错的','犯错','a. 错误的（= mistake 的分词形容词）')],
   note='mistake 是"错误"（名/动），mistaken 是"弄错的"（过去分词作形容词，be mistaken about 看错了）。',
   tip='mis**take** 名/动；mis**taken** 分词→犯错的。',
   egs=['I made a **mistake**.','You are **mistaken** about him.']),
 dict(type='形+音', src=SRC, rows=[
   ('creative','有创造力的','有创造力','a. 有创造力的'),
   ('creature','生物','生物','n. 生物/动物')],
   note='creative 是"有创造力的"（形容词），creature 是"生物/动物"（名词）；词义词性都不同。',
   tip='cre**ative** 创→有创造力；crea**ture** 物→生物。',
   egs=['A **creative** solution.','A strange **creature** appeared.']),
 dict(type='形+音', src=SRC, rows=[
   ('statistics','统计学','统计学','n. 统计学/统计资料'),
   ('statistical','统计的','统计','a. 统计的/统计上的')],
   note='statistics 是"统计学/数据"（名词），statistical 是"统计的"（形容词，statistical evidence 统计证据）。',
   tip='statist**ics** 学→统计学；statist**ical** 的→统计的。',
   egs=['**Statistics** show a rise.','The report gives **statistical** proof.']),
 dict(type='形+音', src=SRC, rows=[
   ('academic','学院的','学院','a. 学院的/学术的'),
   ('academy','学院','学院','n. 学院/学会')],
   note='academic 是"学院的/学术的"（形容词），academy 是"学院/研究院"（名词）；-ic/-y 后缀区分。',
   tip='acad**emic** 形容词收 ic；acad**emy** 名词收 y。',
   egs=['The **academic** year starts in September.','He studied at a military **academy**.']),
 dict(type='形+音', src=SRC, rows=[
   ('personally','亲自地','亲自','adv. 亲自地/就个人而言'),
   ('personality','个性','个性','n. 个性/人格')],
   note='personally 是"亲自/就本人而言"（副词），personality 是"个性"（名词）；词性不同。',
   tip='person**ally** 副词收 ly；person**ality** 名词收 ty。',
   egs=['I will deliver it **personally**.','She has a warm **personality**.']),
 dict(type='形', src=SRC, rows=[
   ('representative','代表','代表','n. 代表/典型；a. 有代表性的'),
   ('representation','表现','表现','n. 表现/陈述/代表')],
   note='representative 是"代表"（人或形容词），representation 是"表现/陈述"（抽象名词）；-ive/-ation 后缀区分。',
   tip='represent**ative** 人→代表；represent**ation** 行为→表现。',
   egs=['A student **representative** spoke.','The painting is a **representation** of spring.']),
 dict(type='形+音', src=SRC, rows=[
   ('frequently','频繁','频繁','adv. 频繁地/经常'),
   ('frequency','频率','频率','n. 频率/次数')],
   note='frequently 是"频繁地"（副词），frequency 是"频率"（名词，high frequency 高频率）；-ly/-cy 后缀区分。',
   tip='frequ**ently** 副词收 ly；frequ**ency** 名词收 cy。',
   egs=['It rains **frequently** here.','The **frequency** of errors dropped.']),
 dict(type='形+音', src=SRC, rows=[
   ('pregnant','怀孕的','怀孕','a. 怀孕的/充满的'),
   ('pregnancy','怀孕','怀孕','n. 怀孕/怀孕期')],
   note='pregnant 是"怀孕的"（形容词），pregnancy 是"怀孕"（名词）；-ant/-ancy 后缀区分。',
   tip='pregn**ant** 形容词收 t；pregn**ancy** 名词收 cy。',
   egs=['She is six months **pregnant**.','A healthy **pregnancy** takes care.']),
 dict(type='形+音', src=SRC, rows=[
   ('attractive','吸引人的','吸引人','a. 吸引人的/有魅力的'),
   ('attraction','吸引','吸引','n. 吸引/吸引力/景点')],
   note='attractive 是"吸引人的"（形容词），attraction 是"吸引力/景点"（名词，a tourist attraction 旅游景点）。',
   tip='attract**ive** 形容词收 ve；attract**ion** 名词收 tion。',
   egs=['An **attractive** offer.','The falls are a major **attraction**.']),
 dict(type='形+音', src=SRC, rows=[
   ('retirement','退休','退休','n. 退休/撤退'),
   ('requirement','需求','需求','n. 需求/必要条件')],
   note='retirement 是"退休"（退下来），requirement 是"要求/必需条件"（re-+quire 求）；词义词性都不同。',
   tip='ret**irement** 退→退休；re**quirement** 求→需求。',
   egs=['He is near **retirement**.','Meet the **requirements** first.']),
 dict(type='形+音', src=SRC, rows=[
   ('musical','音乐的','音乐','a. 音乐的/喜爱音乐的'),
   ('musician','音乐家','音乐家','n. 音乐家/乐师')],
   note='musical 是"音乐的"（形容词，也指音乐剧），musician 是"音乐家"（人）；-al/-ian 后缀区分。',
   tip='mus**ical** 与音乐有关；mus**ician** 人→音乐家。',
   egs=['She has **musical** talent.','The **musician** tuned his violin.']),
 dict(type='形+音', src=SRC, rows=[
   ('approval','赞成','赞成','n. 赞成/批准'),
   ('approve','赞同','赞同','vt. 赞同/批准')],
   note='approval 是"赞成/批准"（名词），approve 是"赞同/批准"（动词）；-al/-e 后缀区分词性。',
   tip='appr**oval** 名词收 al；appr**ove** 动词收 e。',
   egs=['The plan won **approval**.','The board **approved** the budget.']),
 dict(type='形+音', src=SRC, rows=[
   ('historic','历史上著名的','历史','a. 历史性的/著名的'),
   ('historian','历史学家','历史学家','n. 历史学家')],
   note='historic 是"历史性的/有历史意义的"（形容词，a historic moment 历史性时刻），historian 是"历史学家"（人）。',
   tip='histor**ic** 形容词；histor**ian** 人→历史学家。',
   egs=['A **historic** decision.','The **historian** studied old maps.']),
 dict(type='形+音', src=SRC, rows=[
   ('hearing','听','听','n. 听觉/听讯'),
   ('heading','标题','标题','n. 标题/方向'),
   ('heating','加热','加热','n. 加热/供暖')],
   note='三个 -ing 名词：hearing 听觉/听证会，heading 标题，heating 供暖；词义词性都不同。',
   tip='h**ear**ing 听→听觉；h**ead**ing 头→标题；h**eat**ing 热→加热。',
   egs=['His **hearing** is failing.','Write a **heading** at the top.','The **heating** broke in winter.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
