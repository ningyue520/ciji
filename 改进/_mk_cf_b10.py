# -*- coding: utf-8 -*-
"""易混词 batch10（外部来源专项 3）：31 组。
26 组词对来自 GitHub ysl2/momo-markmap；5 组来自 Merriam-Webbster/大学写作中心/头条经典清单。
中文取自词库；来源如实标注。只增不删双闸同 b1。
用法: python _mk_cf_b10.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

MOMO = 'GitHub@ysl2/momo-markmap + AI整理'
MW = 'Merriam-Webster 常见易混词 + AI整理'
UID = '大学写作中心常见易混词清单 + AI整理'

G = [
 dict(type='形+音', src=MOMO, rows=[
   ('allergic','对...过敏的','过敏','a. 过敏的/极反感的'),
   ('allegiance','忠贞','忠贞','n. 忠贞/效忠')],
   note='allergic 是"过敏的/反感的"（说身体或情绪），allegiance 是"忠诚/效忠"（说立场）；词义词性都不同。',
   tip='all**ergic** 反应→过敏；al**legiance** 盟→忠贞。',
   egs=['She is **allergic** to nuts.','They swore **allegiance** to the king.']),
 dict(type='形+音', src=MOMO, rows=[
   ('perfume','香水','香水','n. 香水/香气'),
   ('presume','假定','假定','vt. 假定/擅自')],
   note='perfume 是"香水"（名词，香味），presume 是"假定/擅自"（动词，presume on 滥用）；词义词性都不同。',
   tip='per**fume** 烟→香水；pre**sume** 事先→假定。',
   egs=['The room smelled of **perfume**.','I **presume** you have eaten.']),
 dict(type='形+音', src=MOMO, rows=[
   ('overlook','俯瞰','俯瞰','vt. 俯瞰/没注意到'),
   ('insight','洞察力','洞察力','n. 洞察力/见识')],
   note='overlook 是"俯瞰/忽视"（从上看或漏看），insight 是"洞察力"（看进本质）；词义词性都不同。',
   tip='over**look** 看过去→俯瞰；in**sight** 看进→洞察力。',
   egs=['Our room **overlooks** the bay.','The book offers real **insight**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('shaver','电动剃刀','剃刀','n. 电动剃刀/剃须的人'),
   ('shiver','颤抖','颤抖','vi. 颤抖/哆嗦')],
   note='shaver 是"剃刀"（名词，物件），shiver 是"颤抖"（动词，冷或怕）；词义词性都不同。',
   tip='shav**er** 刮→剃刀；shiv**er** 抖→颤抖。',
   egs=['He packed his electric **shaver**.','The child **shivered** with cold.']),
 dict(type='形+音', src=MOMO, rows=[
   ('prevention','预防','预防','n. 阻止/预防'),
   ('precaution','预防','预防','n. 预防/警戒')],
   note='prevention 是"预防"（防止发生，prevention of disease 防病），precaution 是"预防措施/戒备"（预先留神，take precautions）。',
   tip='pre**vention** 防→预防；pre**caution** 小心→戒备。',
   egs=['Fire **prevention** saves lives.','Take **precautions** against theft.']),
 dict(type='形+音', src=MOMO, rows=[
   ('buffalo','水牛','水牛','n. 水牛'),
   ('huddle','拥挤','拥挤','n./vt. 拥挤/蜷缩')],
   note='buffalo 是"水牛"（动物），huddle 是"挤成一团/蜷缩"（动作）；词义词性都不同。',
   tip='buff**alo** 牛→水牛；hud**dle** 团→拥挤。',
   egs=['A **buffalo** grazed on the plain.','They **huddled** around the fire.']),
 dict(type='形+音', src=MOMO, rows=[
   ('shrill','尖锐的','尖锐','a. 尖锐的/刺耳的'),
   ('merchant','商人','商人','n. 商人/店主')],
   note='shrill 是"尖锐刺耳的"（形容词，说声音），merchant 是"商人"（名词，说人）；词义词性都不同。',
   tip='shr**ill** 尖→尖锐的；merch**ant** 买卖→商人。',
   egs=['A **shrill** whistle blew.','The **merchant** sold spices.']),
 dict(type='形', src=MOMO, rows=[
   ('manner','样子','样子','n. 样子/礼貌'),
   ('menace','威胁','威胁','n./v. 威胁/胁迫')],
   note='manner 是"样子/礼貌"（中性），menace 是"威胁"（危险）；词义词性都不同。',
   tip='mann**er** 样→样子；men**ace** 险→威胁。',
   egs=['He has a calm **manner**.','Drunk drivers are a **menace**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('toward','向','向','prep. 向/对于'),
   ('tow','拖','拖','n./vt. 拖/牵引')],
   note='toward 是"向/朝"（介词，表方向），tow 是"拖/牵引"（名/动，tow truck 拖车）。',
   tip='to**ward** 朝→向；t**ow** 拉→拖。',
   egs=['She walked **toward** the door.','The car needed a **tow**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('brandy','白兰地酒','白兰地','n. 白兰地酒'),
   ('cripple','跛者','跛者','n. 跛者/残废；vt. 使残废')],
   note='brandy 是"白兰地"（酒），cripple 是"跛者/使残废"（人或伤害）；词义词性都不同。',
   tip='br**andy** 酒→白兰地；cri**pple** 跛→残废。',
   egs=['He sipped the **brandy**.','The accident did not **cripple** him.']),
 dict(type='形+音', src=MOMO, rows=[
   ('speculate','推测','推测','vi. 推测/投机'),
   ('spectacle','景象','景象','n. 景象/眼镜')],
   note='speculate 是"推测/投机"（动词，speculate about 猜测），spectacle 是"景象/眼镜"（名词）；词义词性都不同。',
   tip='spec**ulate** 想→推测；spec**tacle** 看→景象。',
   egs=['We can only **speculate**.','The sunset was a grand **spectacle**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('vessel','船','船','n. 船/容器/脉管'),
   ('verse','诗','诗','n. 诗/韵文')],
   note='vessel 是"船/容器/血管"（器皿或船），verse 是"诗/韵文"（文学）；词义词性都不同。',
   tip='ve**ssel** 器→船；v**erse** 韵→诗。',
   egs=['A fishing **vessel** sank.','He quoted a **verse** from the poem.']),
 dict(type='形', src=MOMO, rows=[
   ('enlighten','启发','启发','vt. 启发/教导'),
   ('negligible','可以忽略的','忽略','a. 可以忽略的')],
   note='enlighten 是"启发/开导"（给人智慧），negligible 是"可以忽略的"（小到不算）；词义词性都不同。',
   tip='en**lighten** 点亮→启发；neg**ligible** 不选→忽略。',
   egs=['The talk **enlightened** many students.','The cost is **negligible**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('cohesive','黏合在一起的','黏合','a. 有黏合力的/凝聚的'),
   ('coherent','连贯的','连贯','a. 连贯的/清晰的')],
   note='cohesive 是"有凝聚力的"（粘在一起，a cohesive team 齐心团队），coherent 是"连贯的"（说得通）。',
   tip='co**hesive** 粘→黏合；co**herent** 连→连贯。',
   egs=['The group was remarkably **cohesive**.','Give a **coherent** answer.']),
 dict(type='形+音', src=MOMO, rows=[
   ('fund','基金','基金','n. 基金/资金；vt. 资助'),
   ('refund','偿还','偿还','n. 偿还；vt. 付还')],
   note='fund 是"基金/资助"（出钱），refund 是"退款/偿还"（还钱）；re- 表"回"，方向相反。',
   tip='f**und** 底钱→基金；re**fund** 回→偿还。',
   egs=['They **fund** the research.','Ask for a **refund**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('glossary','术语集','术语集','n. 术语集/词汇表'),
   ('grocery','食品杂货店','杂货店','n. 食品杂货店')],
   note='glossary 是"术语表"（书后的词汇表），grocery 是"食品杂货店"（买东西的地方）；词义词性都不同。',
   tip='gloss**ary** 词→术语集；groc**ery** 店→杂货店。',
   egs=['Check the **glossary** at the back.','I shop at the corner **grocery**.']),
 dict(type='形+音', src=MOMO, rows=[
   ('jeopardize','危害','危害','vt. 危害/使陷危境'),
   ('juvenile','少年','少年','n./a. 少年/不成熟的')],
   note='jeopardize 是"危害"（动词，jeopardize your career 断送前程），juvenile 是"少年/ juvenile crime 少年犯罪"；词义词性都不同。',
   tip='jeo**pardize** 危→危害；ju**venile** 幼→少年。',
   egs=['Do not **jeopardize** your health.','**Juvenile** offenders need guidance.']),
 dict(type='形+音', src=MOMO, rows=[
   ('cosmos','宇宙','宇宙','n. 宇宙/秩序'),
   ('makeup','化妆品','化妆品','n. 组成/化妆品')],
   note='cosmos 是"宇宙"（大空间），makeup 是"组成/化妆品"（构成或妆容）；词义词性都不同。',
   tip='cos**mos** 序→宇宙；make**up** 凑→组成。',
   egs=['Telescopes probe the **cosmos**.','She wore light **makeup**.']),
 dict(type='形', src=MOMO, rows=[
   ('indifferent','漠不关心的','漠不关心','a. 漠不关心的/中立的'),
   ('differentiate','区分','区分','v. 区别/区分')],
   note='indifferent 是"漠不关心的"（形容词，be indifferent to 不在乎），differentiate 是"区分"（动词，找出差别）。',
   tip='in**different** 无差别→漠不关心；differ**entiate** 分→区分。',
   egs=['He seemed **indifferent** to the news.','Can you **differentiate** the two sounds?']),
 dict(type='形+音', src=MOMO, rows=[
   ('immune','免疫的','免疫','a. 免疫的/不受影响的'),
   ('immense','极广大的','极广大','a. 极大的/无边的'),
   ('immerse','沉浸','沉浸','vt. 沉浸/使陷入')],
   note='immune 是"免疫的"（医），immense 是"巨大的"（量），immerse 是"沉浸"（动作）；三个 im- 词形近而义不同。',
   tip='im**mune** 免→免疫；im**mense** 量→巨大；im**merse** 泡→沉浸。',
   egs=['He is **immune** to criticism.','The **immense** hall was packed.','**Immerse** the paper in water.']),
 dict(type='形', src=MOMO, rows=[
   ('impart','给予','给予','vt. 给予/传授'),
   ('implicit','暗示的','暗示','a. 暗示的/含蓄的')],
   note='impart 是"给予/传授"（动词，impart knowledge 传授知识），implicit 是"含蓄的/暗示的"（形容词）。',
   tip='im**part** 分→给予；im**plicit** 折进去→暗示。',
   egs=['A good teacher **imparts** wisdom.','There was an **implicit** warning.']),
 dict(type='形', src=MOMO, rows=[
   ('repel','逐退','逐退','vt. 逐退/使厌恶'),
   ('expel','驱逐','驱逐','vt. 驱逐/开除'),
   ('exile','放逐','放逐','n./vt. 放逐/流放')],
   note='repel 是"击退/使厌恶"（推开），expel 是"开除/排出"（赶出机构），exile 是"流放"（放逐他乡）；三个 -pel 词都有"赶"的意思，对象不同。',
   tip='re**pel** 回→逐退；ex**pel** 出→驱逐；ex**ile** 去→放逐。',
   egs=['The cream **repels** insects.','The school **expelled** him.','He lived in **exile** for years.']),
 dict(type='形+音', src=MOMO, rows=[
   ('wardrobe','衣橱','衣橱','n. 衣橱/全部衣服'),
   ('verbal','口头的','口头','a. 口头的/言语的')],
   note='wardrobe 是"衣橱/行头"（衣物），verbal 是"口头的/言语的"（a verbal agreement 口头协议）；词义词性都不同。',
   tip='ward**robe** 衣→衣橱；verb**al** 词→口头。',
   egs=['Hang the coat in the **wardrobe**.','We had only a **verbal** agreement.']),
 dict(type='形+音', src=MOMO, rows=[
   ('comprehend','理解','理解','vt. 理解/包括'),
   ('apprehend','忧虑','忧虑','vt. 理解/逮捕/忧虑')],
   note='comprehend 是"理解/领悟"（中性），apprehend 是"理解（正式）/逮捕（警方 apprehend 嫌犯）/忧虑"；一词多义别混。',
   tip='com**prehend** 全抓→理解；app**rehend** 抓→逮捕。',
   egs=['I cannot **comprehend** the scale.','Police **apprehended** the suspect.']),
 dict(type='形+音', src=MOMO, rows=[
   ('rim','边','边','n. 边/轮缘'),
   ('rib','肋骨','肋骨','n. 肋骨'),
   ('rip','裂痕','裂痕','n./vi. 裂开/拉裂')],
   note='rim 是"边缘/轮圈"，rib 是"肋骨"，rip 是"撕裂"；三个 -r-i- 词形近而义不同。',
   tip='r**im** 圈→边；r**ib** 骨→肋骨；r**ip** 撕→裂痕。',
   egs=['Water filled the **rim** of the glass.','He broke a **rib**.','**Rip** the envelope open.']),
 dict(type='形', src=MOMO, rows=[
   ('diverse','不同的','不同','a. 不同的/多样的'),
   ('divert','转移','转移','vt. 转移/使欢娱')],
   note='diverse 是"不同的/多样的"（形容词），divert 是"转移/消遣"（动词，divert attention 转移注意）；词义词性都不同。',
   tip='di**verse** 异→不同；di**vert** 转→转移。',
   egs=['A **diverse** crowd gathered.','They **diverted** the river.']),
 dict(type='形+音', src=MW, rows=[
   ('jealous','嫉妒的','嫉妒','a. 嫉妒的（怕失去）'),
   ('envious','嫉妒的','羡慕','a. 羡慕的（想要别人的）')],
   note='jealous 是"嫉妒的"（怕失去已有，jealous husband），envious 是"羡慕的"（想要别人有的，be envious of）；中文都译"嫉妒"，情感方向不同。',
   tip='j**ealous** 戒→怕失去；**en**vious 想要→羡慕。',
   egs=['He got **jealous** when she talked to others.','I am **envious** of your talent.']),
 dict(type='音', src=UID, rows=[
   ('hear','听见','听见','vt. 听见/听说'),
   ('here','在这里','在这里','adv. 在这里/此时')],
   note='hear 是"听见"（动词，耳朵的动作），here 是"在这里"（副词，地点）；同读 /hɪə(r)/。',
   tip='h**ear** 有 ear→听；h**ere** 指地点→在这里。',
   egs=['I can **hear** the music.','Please sit **here**.']),
 dict(type='形+音', src=UID, rows=[
   ('breath','呼吸','呼吸','n. 呼吸/气息'),
   ('breathe','呼吸','呼吸','vi./vt. 呼吸')],
   note='breath 是"呼吸"（名词，take a deep breath），breathe 是"呼吸"（动词，词尾 -the 发音 /ð/）。',
   tip='brea**th** 名词收 th；brea**the** 动词收 the。',
   egs=['Take a deep **breath**.','It is hard to **breathe** here.']),
 dict(type='形+音', src=UID, rows=[
   ('thorough','彻底的','彻底','a. 十分的/彻底的'),
   ('though','虽然','虽然','conj./adv. 虽然/不过')],
   note='thorough 是"彻底的"（形容词，a thorough check 彻底检查），though 是"虽然/不过"（连词/副词）；词义词性都不同。',
   tip='thor**ough** 透→彻底；th**ough** 让步→虽然。',
   egs=['Give the room a **thorough** cleaning.','**Though** tired, she kept working.']),
 dict(type='音', src=UID, rows=[
   ('do','做','做','v. 做/进行'),
   ('due','到期','到期','a. 到期的/由于')],
   note='do 是"做"（动词），due 是"到期的/应给的"（形容词，the report is due 报告到期）；同读 /djuː/ 附近音。',
   tip='**do** 动手→做；d**ue** 欠→到期。',
   egs=['**Do** your homework.','The assignment is **due** Friday.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
