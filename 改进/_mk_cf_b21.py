# -*- coding: utf-8 -*-
"""易混词 batch21（机筛形近池 6）：30 组形近对，来源 _mine_form_cf.py 候选池剩余部分。
中文取自词库；来源：机筛候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b21.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=FP, src=SRC, rows=[
   ('tulip','郁金香','郁金香','n. 郁金香'),
   ('turnip','芜菁','芜菁','n. 芜菁/芜菁甘蓝')],
   note='tulip 是"郁金香"（荷兰国花，-lip 像花瓣），turnip 是"芜菁"（萝卜一类的根菜；-nip 是土里的）；一花一根。',
   tip='tu**lip** 花→郁金香；tur**nip** 根→芜菁。',
   egs=['**Tulips** bloom in spring.','**Turnips** grow underground.']),
 dict(type=FP, src=SRC, rows=[
   ('ponder','沉思','沉思','v. 沉思/考虑'),
   ('plunder','抢夺','抢夺','v. 掠夺/抢夺')],
   note='ponder 是"沉思"（心里掂量），plunder 是"掠夺"（明抢；-l- 是抢）；一思一抢。',
   tip='p**o**nder 思→沉思；pl**u**nder 抢→抢夺。',
   egs=['He **pondered** the question.','Invaders **plundered** the city.']),
 dict(type=F, src=SRC, rows=[
   ('discard','丢弃','丢弃','v. 丢弃/抛弃'),
   ('discern','辨别','辨别','v. 辨别/看清楚')],
   note='discard 是"丢弃"（扔掉不要），discern 是"辨别"（看清楚分别；-cern 是分辨）；一扔一看。',
   tip='disc**a**rd 扔→丢弃；disc**e**rn 辨→辨别。',
   egs=['**Discard** the old cards.','I could **discern** a figure in the fog.']),
 dict(type=FP, src=SRC, rows=[
   ('cultivate','培养,耕作','培养','v. 培养/耕作'),
   ('culminate','到绝顶','到绝顶','v. 达到高潮/到绝顶')],
   note='cultivate 是"培养、耕作"（慢慢培育），culminate 是"达到顶点"（最后的高潮；-min 是顶峰）；一养一顶。',
   tip='cult**i**vate 培→培养；culm**i**nate 顶→到绝顶。',
   egs=['**Cultivate** good habits.','The festival **culminated** in fireworks.']),
 dict(type=FP, src=SRC, rows=[
   ('flaming','燃烧的','燃烧的','a. 燃烧的/热烈的'),
   ('fling','投掷','投掷','v. 投掷/急冲; n. 一时的放纵')],
   note='flaming 是"燃烧的"（着火），fling 是"投掷"（猛扔出去）；一烧一扔。',
   tip='fl**a**ming 烧→燃烧的；fl**i**ng 扔→投掷。',
   egs=['A **flaming** sunset filled the sky.','He **flung** the ball away.']),
 dict(type=FP, src=SRC, rows=[
   ('riddle','谜','谜','n. 谜/谜语; v. 解谜'),
   ('ripple','涟波','涟波','n. 涟波/波纹; v. 起微波')],
   note='riddle 是"谜语"（猜的），ripple 是"涟漪"（水面的波纹；-p- 是水波）；一谜一波。',
   tip='rid**d**le 谜→谜；ripp**l**e 波→涟波。',
   egs=['Solve the **riddle**.','The stone made a **ripple**.']),
 dict(type=FP, src=SRC, rows=[
   ('squat','蹲','蹲','v. 蹲下; a. 矮胖的'),
   ('squid','枪乌贼','枪乌贼','n. 枪乌贼/鱿鱼')],
   note='squat 是"蹲"（屈膝坐下），squid 是"鱿鱼"（海里的；-d 是动物）；一蹲一鱿。',
   tip='squ**a**t 蹲→蹲；squ**i**d 鱼→枪乌贼。',
   egs=['**Squat** down, please.','The **squid** changed color.']),
 dict(type=FP, src=SRC, rows=[
   ('doorway','门口','门口','n. 门口/途径'),
   ('motorway','高速公路','高速公路','n. 高速公路')],
   note='doorway 是"门口"（进门的地方），motorway 是"高速公路"（汽车跑的路；-motor 是车）；一门一跑。',
   tip='door**way** 门→门口；motor**way** 车→高速公路。',
   egs=['He stood in the **doorway**.','The **motorway** was jammed.']),
 dict(type=FP, src=SRC, rows=[
   ('robe','宽松长袍','宽松长袍','n. 宽松长袍/礼服'),
   ('bribe','贿赂','贿赂','n. 贿赂; v. 收买')],
   note='robe 是"长袍"（穿的），bribe 是"贿赂"（偷偷送的钱；-b 是不光彩）；一袍一贿。',
   tip='r**o**be 袍→宽松长袍；br**i**be 贿→贿赂。',
   egs=['The monk wore a gray **robe**.','The official took a **bribe**.']),
 dict(type=FP, src=SRC, rows=[
   ('cherish','珍爱','珍爱','v. 珍爱/怀有'),
   ('chemist','化学家','化学家','n. 化学家/药剂师')],
   note='cherish 是"珍爱"（心里宝贝），chemist 是"化学家"（搞化学的人；-ist 是人）；一爱一化。',
   tip='cher**i**sh 爱→珍爱；chem**i**st 化→化学家。',
   egs=['**Cherish** your friends.','The **chemist** mixed the drugs.']),
 dict(type=FP, src=SRC, rows=[
   ('stroll','闲逛','闲逛','v. 闲逛/漫步'),
   ('enroll','登记','登记','v. 登记/注册')],
   note='stroll 是"闲逛"（溜达），enroll 是"登记"（报名入册；en- 是入册）；一逛一名。',
   tip='st**r**oll 逛→闲逛；en**r**oll 册→登记。',
   egs=['We **stroll** after dinner.','**Enroll** before Friday.']),
 dict(type=FP, src=SRC, rows=[
   ('optimum','最适条件','最适条件','n. 最适条件/最佳效果; a. 最优的'),
   ('opium','鸦片','鸦片','n. 鸦片')],
   note='optimum 是"最适条件"（最佳点），opium 是"鸦片"（毒品；-ium 是药）；一佳一毒。',
   tip='**opt**imum 佳→最适条件；**opi**um 毒→鸦片。',
   egs=['The **optimum** temperature is 20 degrees.','**Opium** once ruined the country.']),
 dict(type=FP, src=SRC, rows=[
   ('glitter','灿烂','灿烂','v. 灿烂/闪烁'),
   ('gutter','排水沟','排水沟','n. 排水沟/槽')],
   note='glitter 是"闪闪发亮"（发光），gutter 是"排水沟"（淌水的槽；-t- 是水）；一亮一水。',
   tip='gl**i**tter 亮→灿烂；gutt**e**r 水→排水沟。',
   egs=['The diamond **glittered**.','Leaves blocked the **gutter**.']),
 dict(type=FP, src=SRC, rows=[
   ('shameful','可耻的','可耻的','a. 可耻的/丢脸的'),
   ('hateful','憎恨的','憎恨的','a. 憎恨的/可恨的')],
   note='shameful 是"可耻的"（自己丢脸），hateful 是"可恨的"（叫人恨）；一耻一恨。',
   tip='shame**ful** 耻→可耻的；hate**ful** 恨→憎恨的。',
   egs=['That was **shameful** behavior.','He gave a **hateful** look.']),
 dict(type=FP, src=SRC, rows=[
   ('hassle','争论','争论','n. 争论/烦恼; v. 争辩'),
   ('haste','匆忙','匆忙','n. 匆忙/急忙')],
   note='hassle 是"争论、麻烦"（扯不清），haste 是"匆忙"（急着走；-e 是快）；一扯一急。',
   tip='hass**l**e 扯→争论；hast**e** 急→匆忙。',
   egs=['Do not give me any **hassle**.','In her **haste** she forgot the keys.']),
 dict(type=FP, src=SRC, rows=[
   ('youthful','年轻的','年轻的','a. 年轻的/青年的'),
   ('mouthful','一口','一口','n. 一口/满口')],
   note='youthful 是"年轻的"（年纪小），mouthful 是"一口"（嘴里的量；mouth 是嘴）；一青一嘴。',
   tip='youth**ful** 青→年轻的；mouth**ful** 嘴→一口。',
   egs=['**Youthful** energy filled the team.','He ate a **mouthful** of rice.']),
 dict(type=FP, src=SRC, rows=[
   ('slender','苗条的','苗条的','a. 苗条的/微薄的'),
   ('slander','中伤','中伤','n./v. 中伤/诽谤')],
   note='slender 是"苗条的"（细细的），slander 是"诽谤"（背后说坏话；-s 是舌）；一细一舌。',
   tip='sl**e**nder 细→苗条的；sland**e**r 谤→中伤。',
   egs=['She has a **slender** figure.','**Slander** hurts reputations.']),
 dict(type=FP, src=SRC, rows=[
   ('sermon','说教','说教','n. 说教/布道'),
   ('summon','召唤','召唤','v. 召唤/召集')],
   note='sermon 是"说教"（讲道理），summon 是"召唤"（把人叫来；-mon 是提醒）；一讲一召。',
   tip='s**e**rmon 讲→说教；summ**o**n 召→召唤。',
   egs=['The priest gave a **sermon**.','The king **summoned** his knights.']),
 dict(type=FP, src=SRC, rows=[
   ('unrest','不安的状态','不安的状态','n. 不安/动荡'),
   ('unjust','不公平的','不公平的','a. 不公平的')],
   note='unrest 是"动荡"（社会不安），unjust 是"不公"（没道理；-just 是公正）；一荡一偏。',
   tip='un**r**est 荡→不安的状态；un**j**ust 偏→不公平的。',
   egs=['Social **unrest** grew.','The decision was **unjust**.']),
 dict(type=FP, src=SRC, rows=[
   ('westward','朝西的方向','朝西的','a./ad. 向西的'),
   ('eastward','朝东方向','向东的','a./ad. 向东的')],
   note='westward 是"向西"（日落的方位），eastward 是"向东"（日出的方位）；一西一东。',
   tip='west**ward** 西→向西的；east**ward** 东→向东的。',
   egs=['They traveled **westward**.','The river flows **eastward**.']),
 dict(type=FP, src=SRC, rows=[
   ('doctorate','博士头衔','博士头衔','n. 博士头衔'),
   ('decorate','装饰','装饰','v. 装饰')],
   note='doctorate 是"博士头衔"（最高学位），decorate 是"装饰"（打扮布置；-deco 是美化）；一学一美。',
   tip='doc**t**orate 学→博士头衔；de**c**orate 美→装饰。',
   egs=['She earned a **doctorate**.','**Decorate** the room with flowers.']),
 dict(type=FP, src=SRC, rows=[
   ('inverse','倒转的','倒转的','a. 倒转的/相反的'),
   ('incense','香','香','n. 香/香气; v. 焚香')],
   note='inverse 是"倒转的"（反着的），incense 是"香"（烧的香；-in 是熏）；一反一香。',
   tip='inv**e**rse 反→倒转的；inc**e**nse 熏→香。',
   egs=['Read in **inverse** order.','The temple smelled of **incense**.']),
 dict(type=FP, src=SRC, rows=[
   ('analogous','类似的','类似的','a. 类似的/相似的'),
   ('analogue','类似物','类似物','n. 类似物/相似情况')],
   note='analogous 是"类似的"（形容词，像的），analogue 是"类似物"（名词，对应的那个；-ue 是物）；一像一物。',
   tip='analog**ous** 像→类似的；analog**ue** 物→类似物。',
   egs=['The two cases are **analogous**.','It is a close **analogue**.']),
 dict(type=FP, src=SRC, rows=[
   ('rattle','使嘎嘎响','使嘎嘎响','v. 使嘎嘎响/喋喋不休'),
   ('ramble','漫步','漫步','v. 漫步/漫谈')],
   note='rattle 是"嘎嘎响"（响的），ramble 是"漫步、漫谈"（散的；-m 是漫）；一响一漫。',
   tip='ratt**l**e 响→使嘎嘎响；ramb**l**e 漫→漫步。',
   egs=['The windows **rattled** in the wind.','He **rambled** through the woods.']),
 dict(type=FP, src=SRC, rows=[
   ('radiator','暖气装置','暖气装置','n. 暖气装置/散热器'),
   ('radiate','放射','放射','v. 放射/散发')],
   note='radiator 是"暖气片"（散热的装置），radiate 是"放射"（散出来；-ate 是动作）；一器一动。',
   tip='radi**a**tor 器→暖气装置；radi**a**te 散→放射。',
   egs=['The **radiator** is hot.','The stove **radiates** heat.']),
 dict(type=FP, src=SRC, rows=[
   ('adjective','形容词','形容词','n. 形容词'),
   ('affective','情感的','情感的','a. 情感的/表达感情的')],
   note='adjective 是"形容词"（修饰名词），affective 是"情感的"（感情的；affect 是影响）；一修一情。',
   tip='ad**j**ective 修→形容词；aff**e**ctive 情→情感的。',
   egs=['An **adjective** describes a noun.','**Affective** disorders need care.']),
 dict(type=F, src=SRC, rows=[
   ('distill','蒸馏','蒸馏','v. 蒸馏/滴下'),
   ('distil','蒸馏','蒸馏','v. 蒸馏/提取精华')],
   note='distill 与 distil 是"蒸馏"的英美两种拼写（双 l 与单 l）；意思完全相同，只差一个字母。',
   tip='di**stil**l 美式双写；di**stil** 英式单写。',
   egs=['They **distill** the liquid twice.','**Distil** the essence slowly.']),
 dict(type=F, src=SRC, rows=[
   ('kilometre','公里','公里','n. 公里/千米'),
   ('kilometer','千米','千米','n. 千米/公里')],
   note='kilometre 与 kilometer 是"公里"的英美两种拼法（-re 与 -er）；意思一样，考试混写要认得出。',
   tip='kilo**metre** 英式 -re；kilo**meter** 美式 -er。',
   egs=['A **kilometre** is 1000 meters.','A **kilometer** equals 1000 meters.']),
 dict(type=FP, src=SRC, rows=[
   ('northwards','向北方','向北方','ad. 向北方'),
   ('southwards','在南方','在南方','ad. 向南方')],
   note='northwards 是"向北"（朝北走），southwards 是"向南"（朝南走；th 是南）；一北一南。',
   tip='north**wards** 北→向北方；south**wards** 南→向南方。',
   egs=['The ship sailed **northwards**.','Birds fly **southwards** in winter.']),
 dict(type=FP, src=SRC, rows=[
   ('generalize','一般化','一般化','v. 概括/推广'),
   ('centralize','集聚','集聚','v. 集中/集聚')],
   note='generalize 是"概括"（推而广之），centralize 是"集中"（聚到中心；center 是中心）；一广一中。',
   tip='gener**a**lize 广→一般化；centr**a**lize 中→集聚。',
   egs=['Do not **generalize** from one case.','Power was **centralized** quickly.']),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
