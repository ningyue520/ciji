# -*- coding: utf-8 -*-
"""易混词 batch19（lev1 形近池 4）：30 组经典形近对（首字母增删/替换）。
来源：_why41b.py lev==1 挖掘（词库内）+ AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b19.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=FP, src=SRC, rows=[
   ('fame','名声','名声','n. 名望/名声'),
   ('flame','火焰','火焰','n. 火焰/火舌; v. 燃烧')],
   note='fame 是"名声"（出名），flame 是"火焰"（火苗；-l- 是火的舌头）；一名一火。',
   tip='f**a**me 名→名声；fl**a**me 火→火焰。',
   egs=['His **fame** spread quickly.','The candle **flame** flickered.']),
 dict(type=FP, src=SRC, rows=[
   ('fare','费用','费用','n. 费用/车费'),
   ('flare','闪光','闪光','n. 闪光/闪耀; v. 闪耀')],
   note='fare 是"车费"（付的钱），flare 是"闪光"（突然一亮）；一费一光。',
   tip='f**a**re 费→费用；fl**a**re 光→闪光。',
   egs=['The bus **fare** has risen.','A match **flared** in the dark.']),
 dict(type=FP, src=SRC, rows=[
   ('fast','快速的','快速的','a. 快速的/紧的'),
   ('feast','宴会','宴会','n. 宴会/酒席; v. 款待')],
   note='fast 是"快的"（速度快），feast 是"宴会"（大吃一顿）；一快一宴。',
   tip='f**a**st 快→快速的；fe**a**st 宴→宴会。',
   egs=['A **fast** train saved hours.','The wedding **feast** lasted all night.']),
 dict(type=FP, src=SRC, rows=[
   ('father','父亲','父亲','n. 父亲/祖先'),
   ('feather','羽毛','羽毛','n. 羽毛; v. 长羽毛')],
   note='father 是"父亲"（一家人），feather 是"羽毛"（鸟身上的；-ther 轻飘飘）；一父一羽。',
   tip='f**a**ther 父→父亲；fe**a**ther 羽→羽毛。',
   egs=['My **father** taught me to swim.','A **feather** fell from the bird.']),
 dict(type=F, src=SRC, rows=[
   ('form','形式,形状','形式','n. 形式/形状/表格; v. 形成'),
   ('forum','论坛','论坛','n. 论坛/讨论会')],
   note='form 是"形式、形状"（长什么样），forum 是"论坛"（大家讨论的地方）；一形一坛。',
   tip='f**o**rm 形→形式；for**u**m 坛→论坛。',
   egs=["They discussed it on the public **forum**.", "Ice is a **form** of water."]),
 dict(type=F, src=SRC, rows=[
   ('gasp','喘气','喘气','n. 喘气; v. 喘息'),
   ('grasp','把握,抓住','抓住','v. 抓住/领会; n. 把握')],
   note='gasp 是"喘气"（倒着吸气），grasp 是"抓住"（握在手里）；一气一握。',
   tip='g**a**sp 气→喘气；gr**a**sp 握→抓住。',
   egs=["He could not **grasp** the rope.", "She **gasped** for air."]),
 dict(type=FP, src=SRC, rows=[
   ('hare','野兔','野兔','n. 野兔; v. 飞跑'),
   ('share','部分,分享','分享','n. 一份/份额; v. 分享')],
   note='hare 是"野兔"（长腿快跑），share 是"分享"（分一份给别人）；一兔一分。',
   tip='h**a**re 兔→野兔；sh**a**re 分→分享。',
   egs=["A **hare** dashed across the field.", "**Share** the cake with your brother."]),
 dict(type=FP, src=SRC, rows=[
   ('harp','竖琴','竖琴','n. 竖琴; v. 弹奏竖琴'),
   ('sharp','锋利的','锋利的','a. 锋利的/敏锐的')],
   note='harp 是"竖琴"（拨弦的乐器），sharp 是"锋利的"（刀快）；一琴一刀。',
   tip='h**a**rp 琴→竖琴；sh**a**rp 利→锋利的。',
   egs=["This knife is very **sharp**.", "She played a tune on the **harp**."]),
 dict(type=FP, src=SRC, rows=[
   ('hear','听到','听到','v. 听到/听说'),
   ('heart','心','心','n. 心/心脏/中心')],
   note='hear 是"听见"（耳朵的事），heart 是"心"（心里的事）；一耳一心。',
   tip='h**e**ar 耳→听到；he**a**rt 心→心。',
   egs=["I can **hear** music next door.", "His **heart** beat fast."]),
 dict(type=FP, src=SRC, rows=[
   ('heave','举','举','v. 用力举起/起伏'),
   ('heaven','天堂','天堂','n. 天堂/天空')],
   note='heave 是"举起"（使劲往上抬），heaven 是"天堂"（天上去的地方）；一举一天。',
   tip='he**a**ve 举→举起；heav**e**n 天→天堂。',
   egs=["They **heaved** the box onto the truck.", "She believes in **heaven**."]),
 dict(type=FP, src=SRC, rows=[
   ('hell','地狱','地狱','n. 地狱/苦境'),
   ('shell','贝壳,壳','壳','n. 贝壳/壳; v. 去壳')],
   note='hell 是"地狱"（最坏的地方），shell 是"壳"（硬硬的外皮；-s- 像贝壳）；一地一壳。',
   tip='h**e**ll 狱→地狱；sh**e**ll 壳→贝壳。',
   egs=["The beach was full of **shells**.", "The doctor said it was **hell**."]),
 dict(type=FP, src=SRC, rows=[
   ('high','高的','高的','a. 高的/高级的'),
   ('thigh','大腿','大腿','n. 大腿/股')],
   note='high 是"高的"（位置在上），thigh 是"大腿"（腿的上半截）；一高一腿。',
   tip='h**i**gh 高→高的；th**i**gh 腿→大腿。',
   egs=["The plane flew **high** above us.", "He broke his **thigh** skiing."]),
 dict(type=FP, src=SRC, rows=[
   ('horn','角','角','n. 角/喇叭'),
   ('thorn','刺,棘','刺','n. 刺/荆棘')],
   note='horn 是"角"（牛头上长的），thorn 是"刺"（玫瑰枝上的；-t- 是刺）；一角一刺。',
   tip='h**o**rn 角→角；th**o**rn 刺→刺。',
   egs=["The bull lowered its **horns**.", "A **thorn** pricked her finger."]),
 dict(type=FP, src=SRC, rows=[
   ('hose','水管','水管','n. 水管/软管; v. 浇'),
   ('house','房子','房子','n. 房子/住宅')],
   note='hose 是"水管"（引水的管子），house 是"房子"（住的地方；-u- 像屋子）；一管一屋。',
   tip='h**o**se 管→水管；ho**u**se 屋→房子。',
   egs=["Water sprayed from the **hose**.", "Their new **house** has a garden."]),
 dict(type=F, src=SRC, rows=[
   ('insect','昆虫','昆虫','n. 昆虫'),
   ('inspect','检查','检查','vt. 检查/检阅')],
   note='insect 是"昆虫"（小虫子），inspect 是"检查"（进去看（in- 向里 + spect 看））；一虫一看。',
   tip='ins**e**ct 虫→昆虫；insp**e**ct 看→检查。',
   egs=["An **insect** landed on the leaf.", "Experts came to **inspect** the bridge."]),
 dict(type=FP, src=SRC, rows=[
   ('kill','杀','杀','v. 杀/消灭'),
   ('skill','技术,技能','技术','n. 技术/技能')],
   note='kill 是"杀"（要命），skill 是"技术"（本事；-s- 是会）；一杀一艺。',
   tip='k**i**ll 杀→杀；sk**i**ll 技→技术。',
   egs=["The frost did not **kill** the plants.", "Driving is a useful **skill**."]),
 dict(type=FP, src=SRC, rows=[
   ('lack','缺乏','缺乏','n./v. 缺乏/不足'),
   ('slack','松弛的','松弛的','a. 松弛的/疏忽的; n. 淡季')],
   note='lack 是"缺乏"（没有），slack 是"松弛的"（不紧、懈怠）；一无一松。',
   tip='l**a**ck 无→缺乏；sl**a**ck 松→松弛的。',
   egs=["A **lack** of sleep hurts health.", "The rope went **slack**."]),
 dict(type=FP, src=SRC, rows=[
   ('lane','小路,巷','小巷','n. 小巷/单行道'),
   ('plane','平面,飞机','飞机','n. 飞机/平面')],
   note='lane 是"小巷"（窄路），plane 是"飞机"（-p- 像翅膀飞上天）；一巷一飞。',
   tip='l**a**ne 巷→小巷；pl**a**ne 飞→飞机。',
   egs=["Cars blocked the narrow **lane**.", "The **plane** took off on time."]),
 dict(type=FP, src=SRC, rows=[
   ('late','迟的','迟的','a. 迟的/晚的'),
   ('plate','碟,盘子','盘子','n. 盘子/金属板')],
   note='late 是"迟的"（时间晚），plate 是"盘子"（盛菜的；-p- 是餐具）；一晚一菜。',
   tip='l**a**te 晚→迟的；pl**a**te 盘→盘子。',
   egs=["We arrived **late** for dinner.", "He washed his **plate**."]),
 dict(type=FP, src=SRC, rows=[
   ('lean','倾斜','倾斜','v. 倾斜/倚靠; a. 瘦的'),
   ('learn','学习','学习','v. 学习/得知')],
   note='lean 是"倾斜、瘦的"（靠着或没肉），learn 是"学习"（学进来（-r- 是收获））；一斜一学。',
   tip='le**a**n 斜→倾斜；le**a**rn 学→学习。',
   egs=["Do not **lean** on the glass door.", "Children **learn** by playing."]),
 dict(type=FP, src=SRC, rows=[
   ('light','光','光','n. 光/灯; a. 轻的'),
   ('plight','困境','困境','n. 困境/窘境')],
   note='light 是"光"（亮的），plight 是"困境"（难办的处境；-p- 是压力）；一亮一困。',
   tip='l**i**ght 光→光；pl**i**ght 困→困境。',
   egs=["Turn on the **light**, please.", "Nobody noticed the poor man's **plight**."]),
 dict(type=FP, src=SRC, rows=[
   ('mall','林荫路','林荫路','n. 林荫路/商场'),
   ('small','小的','小的','a. 小的/少的')],
   note='mall 是"林荫路、商场"（逛街的地方），small 是"小的"（不大；-s- 是缩）；一逛一小。',
   tip='m**a**ll 街→林荫路；sm**a**ll 小→小的。',
   egs=["We met at the shopping **mall**.", "The **small** dog barked loudly."]),
 dict(type=FP, src=SRC, rows=[
   ('meal','一餐','一餐','n. 一餐/膳食'),
   ('metal','金属','金属','n. 金属/合金')],
   note='meal 是"一餐"（吃的饭），metal 是"金属"（硬材料；-t- 是硬）；一饭一硬。',
   tip='m**e**al 饭→一餐；met**a**l 金→金属。',
   egs=["A hot **meal** awaited them.", "Steel is a strong **metal**."]),
 dict(type=FP, src=SRC, rows=[
   ('money','金钱','金钱','n. 金钱/货币'),
   ('monkey','猴子','猴子','n. 猴子; v. 胡闹')],
   note='money 是"钱"（买东西的），monkey 是"猴子"（-k- 是动物）；一钱一猴。',
   tip='mon**e**y 钱→金钱；monk**e**y 猴→猴子。',
   egs=["She saves her **money**.", "The **monkey** climbed the tree."]),
 dict(type=FP, src=SRC, rows=[
   ('ouch','哎唷','哎唷','int. 哎唷(表剧痛)'),
   ('touch','触摸','触摸','v. 触摸/触及; n. 触觉')],
   note='ouch 是"哎哟"（疼得叫），touch 是"触摸"（用手碰）；一叫一碰。',
   tip='**ou**ch 叫→哎唷；t**ou**ch 碰→触摸。',
   egs=["**Ouch**, that hurts!", "Do not **touch** the paint."]),
 dict(type=FP, src=SRC, rows=[
   ('pain','痛苦','痛苦','n. 痛苦/疼痛'),
   ('paint','油漆','油漆','n. 油漆/颜料; v. 涂漆')],
   note='pain 是"疼痛"（身上疼），paint 是"油漆"（刷墙的；-t- 是桶）；一疼一漆。',
   tip='p**ai**n 疼→痛苦；pa**i**nt 漆→油漆。',
   egs=["The **pain** kept him awake.", "They will **paint** the fence blue."]),
 dict(type=FP, src=SRC, rows=[
   ('park','公园','公园','n. 公园; v. 停车'),
   ('spark','火花','火花','n. 火花/火星; v. 发火花')],
   note='park 是"公园"（遛弯的地方），spark 是"火花"（-s- 一闪）；一园一闪。',
   tip='p**a**rk 园→公园；sp**a**rk 火→火花。',
   egs=["We walked in the **park**.", "One **spark** started the fire."]),
 dict(type=FP, src=SRC, rows=[
   ('pear','梨子','梨子','n. 梨子'),
   ('spear','矛','矛','n. 矛/枪; v. 用矛刺')],
   note='pear 是"梨"（水果），spear 是"矛"（刺人的兵器；-s- 是武器）；一果一兵。',
   tip='pe**a**r 果→梨子；spe**a**r 兵→矛。',
   egs=["She ate a ripe **pear**.", "The hunter carried a **spear**."]),
 dict(type=FP, src=SRC, rows=[
   ('pick','精选,挑选','挑选','v. 挑选/摘; n. 精选'),
   ('prick','刺','刺','n. 刺/刺痛; v. 扎')],
   note='pick 是"挑选、摘"（用手选），prick 是"刺"（扎一下；-r- 是尖）；一选一扎。',
   tip='p**i**ck 选→挑选；pr**i**ck 尖→刺。',
   egs=["**Pick** the best apple for me.", "The needle gave a slight **prick**."]),
 dict(type=FP, src=SRC, rows=[
   ('pill','药丸','药丸','n. 药丸/弹丸'),
   ('spill','溢出','溢出','v. 溢出/洒出; n. 溢出量')],
   note='pill 是"药丸"（吞的小圆粒），spill 是"溢出"（洒出来；-s- 是流）；一丸一流。',
   tip='p**i**ll 丸→药丸；sp**i**ll 洒→溢出。',
   egs=["Take one **pill** after meals.", "Do not **spill** the milk."]),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
