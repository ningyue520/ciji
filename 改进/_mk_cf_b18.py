# -*- coding: utf-8 -*-
"""易混词 batch18（lev1 形近池 3）：30 组拼写仅差 1 个字母的形近词。
来源：_why41b.py lev==1 挖掘（词库内）+ AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b18.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=FP, src=SRC, rows=[
   ('mile','英里','英里','n. 英里/很大距离'),
   ('smile','微笑','微笑','n. 微笑; v. 微笑')],
   note='mile 是"英里"（路的长度），smile 是"微笑"（脸上的笑）；一里一笑。',
   tip='m**i**le 里→英里；sm**i**le 笑→微笑。',
   egs=['We walked another **mile**.','Her **smile** warmed the room.']),
 dict(type=F, src=SRC, rows=[
   ('nail','钉子,指甲','钉子','n. 钉子/指甲; vt. 钉牢'),
   ('snail','蜗牛','蜗牛','n. 蜗牛')],
   note='nail 是"钉子"（硬硬的小金属），snail 是"蜗牛"（背壳慢爬的虫）；一钉一蜗。',
   tip='n**ai**l 钉→钉子；sn**ai**l 蜗→蜗牛。',
   egs=['Hammer the **nail** into the wood.','A **snail** crawled on the leaf.']),
 dict(type=FP, src=SRC, rows=[
   ('past','过去,往事','过去','n. 过去; a. 过去的'),
   ('paste','浆糊,糊状物','浆糊','n. 浆糊/糊状物; vt. 粘贴')],
   note='past 是"过去"（已经发生的时间），paste 是"浆糊"（粘东西的糊）；一时一糊。',
   tip='p**a**st 时→过去；past**e** 糊→浆糊。',
   egs=['Forget the **past** and move on.','Use **paste** to stick the poster.']),
 dict(type=FP, src=SRC, rows=[
   ('peach','桃子','桃子','n. 桃子/桃树'),
   ('preach','传道,说教','布道','v. 传道/说教')],
   note='peach 是"桃子"（水果），preach 是"布道、说教"（讲道理给人听）；一果一讲。',
   tip='pe**a**ch 果→桃子；pre**a**ch 讲→布道。',
   egs=['The **peach** is sweet and juicy.','The priest began to **preach**.']),
 dict(type=FP, src=SRC, rows=[
   ('pear','梨子','梨子','n. 梨子/梨树'),
   ('pearl','珍珠','珍珠','n. 珍珠/杰出者')],
   note='pear 是"梨"（树上的水果），pearl 是"珍珠"（贝壳里的宝贝）；一果一珠。',
   tip='pe**a**r 果→梨子；pearl**-** 珠→珍珠。',
   egs=['She bit into a green **pear**.','A **pearl** was hidden in the shell.']),
 dict(type=F, src=SRC, rows=[
   ('pine','松树','松树','n. 松树/松木; v. 憔悴'),
   ('spine','背骨,脊柱','脊柱','n. 脊柱/尖刺')],
   note='pine 是"松树"（常青树），spine 是"脊柱"（人背上的骨头）；一树一骨。',
   tip='p**i**ne 树→松树；sp**i**ne 骨→脊柱。',
   egs=['**Pine** trees stay green all winter.','He injured his **spine** in the fall.']),
 dict(type=F, src=SRC, rows=[
   ('pose','姿势,姿态','姿势','n. 姿势; v. 摆姿势/假装'),
   ('prose','散文','散文','n. 散文; a. 平凡的')],
   note='pose 是"姿势"（摆出来的样子），prose 是"散文"（白话的文章）；一姿一文。',
   tip='p**o**se 姿→姿势；pr**o**se 文→散文。',
   egs=['The model held the **pose**.','He writes elegant **prose**.']),
 dict(type=FP, src=SRC, rows=[
   ('pray','祈祷,恳求','祈祷','v. 祈祷/恳求'),
   ('spray','喷雾,水花','喷雾','n. 喷雾/水花; v. 喷洒')],
   note='pray 是"祈祷"（向神祈求），spray 是"喷洒"（把水喷成雾）；一求一喷。',
   tip='pr**a**y 求→祈祷；spr**a**y 喷→喷雾。',
   egs=['They **pray** for peace.','She **sprayed** water on the flowers.']),
 dict(type=FP, src=SRC, rows=[
   ('price','价格','价格','n. 价格/代价'),
   ('prince','王子','王子','n. 王子/亲王')],
   note='price 是"价格"（买东西付的钱），prince 是"王子"（国王的儿子）；一钱一贵。',
   tip='pr**i**ce 价→价格；princ**e** 子→王子。',
   egs=['What is the **price** of this hat?','The young **prince** waved to the crowd.']),
 dict(type=F, src=SRC, rows=[
   ('proper','适当的,固有的','适当的','a. 适当的/专属的'),
   ('prosper','繁荣,兴隆','繁荣','v. 繁荣/成功')],
   note='proper 是"适当的"（正合适），prosper 是"繁荣"（兴旺发达）；一合适一兴旺。',
   tip='prop**e**r 适→适当的；prosp**e**r 旺→繁荣。',
   egs=['Wear **proper** clothes for the interview.','The small shop began to **prosper**.']),
 dict(type=FP, src=SRC, rows=[
   ('rage','愤怒,狂暴','愤怒','n. 愤怒/狂暴; v. 大怒'),
   ('range','范围,山脉','范围','n. 范围/山脉/排')],
   note='rage 是"暴怒"（火冒三丈），range 是"范围"（管得到的一片）；一火一片。',
   tip='r**a**ge 火→愤怒；r**a**nge 域→范围。',
   egs=['He flew into a **rage**.','The **range** of prices is wide.']),
 dict(type=FP, src=SRC, rows=[
   ('rash','轻率的,皮疹','轻率的','a. 轻率的/匆忙的; n. 皮疹'),
   ('trash','垃圾,废物','垃圾','n. 垃圾/废物; vt. 丢弃')],
   note='rash 是"轻率的"（做事太急），trash 是"垃圾"（没用的东西）；一急一废。',
   tip='r**a**sh 急→轻率的；tr**a**sh 废→垃圾。',
   egs=['It was a **rash** decision.','Take out the **trash**.']),
 dict(type=F, src=SRC, rows=[
   ('reason','理由,理智','理由','n. 理由/理智; v. 推论'),
   ('treason','叛逆,叛国罪','叛逆','n. 叛逆/叛国罪')],
   note='reason 是"理由、理智"（讲道理），treason 是"叛国"（背叛国家）；一理一叛。',
   tip='re**a**son 理→理由；tre**a**son 叛→叛逆。',
   egs=['Give me one good **reason**.','He was guilty of **treason**.']),
 dict(type=F, src=SRC, rows=[
   ('rose','玫瑰','玫瑰','n. 玫瑰/蔷薇'),
   ('rouse','觉醒,唤醒','唤醒','v. 唤醒/鼓舞')],
   note='rose 是"玫瑰"（花），rouse 是"唤醒、激起"（把人叫醒或激起情绪）；一花一醒。',
   tip='r**o**se 花→玫瑰；rous**e** 醒→唤醒。',
   egs=['He gave her a red **rose**.','A noise **roused** him from sleep.']),
 dict(type=F, src=SRC, rows=[
   ('sake','目的,缘故','缘故','n. 缘故/理由'),
   ('shake','摇动,震动','摇动','v. 摇动/发抖; n. 震动')],
   note='sake 是"缘故"（为了…的原因），shake 是"摇动"（使东西晃动）；一因一动。',
   tip='s**a**ke 因→缘故；sh**a**ke 动→摇动。',
   egs=['For safety\'s **sake**, wear a helmet.','**Shake** the bottle before use.']),
 dict(type=FP, src=SRC, rows=[
   ('seed','种子','种子','n. 种子/萌芽; v. 播种'),
   ('speed','速率,速度','速度','n. 速度/迅速; v. 加速')],
   note='seed 是"种子"（发芽的起点），speed 是"速度"（快慢的程度）；一种一速。',
   tip='s**ee**d 种→种子；sp**ee**d 速→速度。',
   egs=['Plant the **seed** in spring.','The car gained **speed**.']),
 dict(type=F, src=SRC, rows=[
   ('self','自己,自我','自己','n. 自己/自我'),
   ('shelf','架子,搁板','架子','n. 架子/搁板')],
   note='self 是"自己"（本人），shelf 是"架子"（放东西的板）；一己一板。',
   tip='s**e**lf 己→自己；sh**e**lf 板→架子。',
   egs=['She thought only of **self**.','Put the book back on the **shelf**.']),
 dict(type=FP, src=SRC, rows=[
   ('sham','假,赝品','假','n. 假货/赝品; v. 假装'),
   ('shame','羞耻,羞愧','羞耻','n. 羞耻/耻辱; vt. 使羞愧')],
   note='sham 是"假货、假装"（不是真的），shame 是"羞耻"（难为情）；一假一羞。',
   tip='sh**a**m 假→假货；shame**-** 羞→羞耻。',
   egs=['The whole thing was a **sham**.','He felt deep **shame**.']),
 dict(type=FP, src=SRC, rows=[
   ('study','学习,研究','学习','n. 学习/研究; v. 学习'),
   ('sturdy','强健的','强健的','a. 强健的/健全的')],
   note='study 是"学习"（用功读书），sturdy 是"强健的"（身体结实）；一学一壮。',
   tip='st**u**dy 学→学习；stur**d**y 壮→强健的。',
   egs=['She **studies** every evening.','The child has **sturdy** legs.']),
 dict(type=F, src=SRC, rows=[
   ('tend','照料,倾向','照料','v. 照料/易于/走向'),
   ('trend','趋势,倾向','趋势','n. 趋势/走向')],
   note='tend 是"照料、倾向于"（动词， tending to），trend 是"趋势"（名词，潮流走向）；一动一名。',
   tip='t**e**nd 顾→照料；tr**e**nd 势→趋势。',
   egs=['Nurses **tend** the sick.','Prices follow the **trend**.']),
 dict(type=F, src=SRC, rows=[
   ('topic','主题,话题','话题','n. 主题/话题'),
   ('tropic','回归线','回归线','n. 回归线/热带')],
   note='topic 是"话题"（谈论的题目），tropic 是"回归线"（地球上的热带界线）；一题一线。',
   tip='top**i**c 题→话题；trop**i**c 带→回归线。',
   egs=['What is the **topic** today?','The **tropic** of Cancer lies in the north.']),
 dict(type=F, src=SRC, rows=[
   ('tram','电车轨道','电车轨道','n. 电车轨道/煤车'),
   ('tramp','流浪者','流浪者','n. 流浪者; v. 重步行走')],
   note='tram 是"电车"（轨道上跑的车），tramp 是"流浪者、重步走"（走路沉重的人）；一车一徒。',
   tip='tr**a**m 车→电车轨道；tram**p** 走→流浪者。',
   egs=['The **tram** runs on rails.','We heard the **tramp** of boots.']),
 dict(type=FP, src=SRC, rows=[
   ('mist','雾,迷蒙','雾','n. 雾; v. 使模糊'),
   ('moist','潮湿的','潮湿的','a. 潮湿的/含泪的')],
   note='mist 是"雾"（看不清的水汽），moist 是"潮湿的"（有点湿）；一雾一湿。',
   tip='m**i**st 汽→雾；m**oi**st 湿→潮湿的。',
   egs=['The mountain was hidden in **mist**.','Keep the soil **moist**.']),
 dict(type=F, src=SRC, rows=[
   ('mars','火星','火星','n. 火星/战神'),
   ('marsh','沼泽,湿地','沼泽','n. 沼泽/湿地')],
   note='mars 是"火星"（天上的行星），marsh 是"沼泽"（地上的湿地）；一天一地。',
   tip='m**a**rs 星→火星；m**a**rsh 沼→沼泽。',
   egs=['**Mars** is the fourth planet.','Birds nest in the **marsh**.']),
 dict(type=F, src=SRC, rows=[
   ('liter','公升','公升','n. 公升'),
   ('litter','垃圾,杂乱','垃圾','n. 垃圾; v. 乱丢')],
   note='liter 是"公升"（容量单位），litter 是"垃圾"（乱扔的东西）；一升一垃圾。',
   tip='l**i**ter 升→公升；litt**e**r 杂→垃圾。',
   egs=['Add one **liter** of water.','Do not **litter** in the park.']),
 dict(type=F, src=SRC, rows=[
   ('luck','运气,幸运','运气','n. 运气/好运'),
   ('pluck','勇气,猛拉','勇气','n. 勇气; v. 猛拉/采摘')],
   note='luck 是"运气"（天给的运气），pluck 是"勇气"（心里的胆，也指猛拉）；一运一勇。',
   tip='l**u**ck 运→运气；pl**u**ck 勇→勇气。',
   egs=['Good **luck** in the exam!','It took **pluck** to speak up.']),
 dict(type=FP, src=SRC, rows=[
   ('lump','块,肿块','块','n. 块/肿块; v. 结块'),
   ('plump','丰满的,圆胖的','丰满的','a. 丰满的/圆胖的')],
   note='lump 是"块、肿块"（一堆或鼓包），plump 是"丰满的"（饱满圆润）；一块一满。',
   tip='l**u**mp 块→块；pl**u**mp 满→丰满的。',
   egs=['A **lump** of sugar, please.','The baby has **plump** cheeks.']),
 dict(type=F, src=SRC, rows=[
   ('male','男人,雄性的','男人','n. 男人/雄性动物; a. 男性的'),
   ('maple','枫,枫木','枫','n. 枫/枫木')],
   note='male 是"男的、雄性"（性别），maple 是"枫树"（加拿大的国旗树）；一男一枫。',
   tip='m**a**le 男→男人；mapl**e** 枫→枫。',
   egs=['The **male** bird is brighter.','**Maple** leaves turn red in autumn.']),
 dict(type=F, src=SRC, rows=[
   ('laughter','笑,笑声','笑','n. 笑/笑声'),
   ('slaughter','残杀,屠杀','屠杀','n. 屠杀; v. 残杀')],
   note='laughter 是"笑声"（开心），slaughter 是"屠杀"（杀戮）；一笑一杀。',
   tip='l**augh**ter 笑→笑声；sl**augh**ter 杀→屠杀。',
   egs=['**Laughter** filled the hall.','The **slaughter** of animals must stop.']),
 dict(type=F, src=SRC, rows=[
   ('eight','八,八个','八','num. 八'),
   ('weight','重,重量','重量','n. 重量/体重/影响')],
   note='eight 是"八"（数字），weight 是"重量"（称出来的轻重）；一数一重。',
   tip='**ei**ght 数→八；we**igh**t 重→重量。',
   egs=['**Eight** students are absent.','What is your **weight**?']),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
