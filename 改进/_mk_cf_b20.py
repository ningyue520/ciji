# -*- coding: utf-8 -*-
"""易混词 batch20（lev1 形近池 5，收尾）：30 组形近对。
来源：_why41b.py lev==1 挖掘（词库内）+ AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b20.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=FP, src=SRC, rows=[
   ('gaze','注视','注视','v. 注视/凝视'),
   ('graze','吃草,放牧','吃草','v. 吃草/放牧/轻擦')],
   note='gaze 是"凝视"（盯着看），graze 是"吃草"（牛羊啃草；-r- 是草）；一看一啃。',
   tip='g**a**ze 看→注视；gr**a**ze 草→吃草。',
   egs=['She **gazed** at the stars.','Sheep **graze** on the hill.']),
 dict(type=FP, src=SRC, rows=[
   ('heater','加热器','加热器','n. 加热器/灯丝'),
   ('theater','戏院','戏院','n. 戏院/剧场')],
   note='heater 是"加热器"（发热的机器），theater 是"剧院"（看戏的房子；-t- 是台）；一热一戏。',
   tip='he**a**ter 热→加热器；the**a**ter 戏→戏院。',
   egs=['The **heater** broke in winter.','We watched a play at the **theater**.']),
 dict(type=FP, src=SRC, rows=[
   ('live','活的','活的','a. 活的/生动的; v. 居住'),
   ('olive','橄榄','橄榄','n. 橄榄/橄榄树')],
   note='live 是"活的"（有命），olive 是"橄榄"（树上的果；-o- 是果）；一活一果。',
   tip='l**i**ve 活→活的；ol**i**ve 果→橄榄。',
   egs=['The cat was still **live**.','**Olives** grow in warm lands.']),
 dict(type=FP, src=SRC, rows=[
   ('mere','仅仅的','仅仅的','a. 仅仅的/只不过的'),
   ('merge','使合并','合并','v. 合并/渐渐消失')],
   note='mere 是"仅仅的"（就那么多），merge 是"合并"（两家并一家）；一仅一并。',
   tip='m**e**re 仅→仅仅的；merg**e** 并→合并。',
   egs=['It was a **mere** accident.','The two firms will **merge**.']),
 dict(type=FP, src=SRC, rows=[
   ('mode','样式,方式','方式','n. 方式/样式/状态'),
   ('modem','调制解调器','调制解调器','n. 调制解调器')],
   note='mode 是"方式、模式"（怎么运作），modem 是"调制解调器"（上网的猫；-dem 是设备）；一式一器。',
   tip='m**o**de 式→方式；mod**e**m 器→调制解调器。',
   egs=['Change to silent **mode**.','The **modem** lost the signal.']),
 dict(type=FP, src=SRC, rows=[
   ('moor','荒野','荒野','n. 荒野/旷野; v. 停泊'),
   ('motor','马达','马达','n. 马达/发动机')],
   note='moor 是"荒野"（旷野），motor 是"马达"（发动机；-t- 是机器）；一野一机。',
   tip='m**o**or 野→荒野；mot**o**r 机→马达。',
   egs=['The wind blew across the **moor**.','The **motor** stopped running.']),
 dict(type=FP, src=SRC, rows=[
   ('morality','道德','道德','n. 道德/品行'),
   ('mortality','死亡数目,死亡率','死亡率','n. 死亡率/必死的命运')],
   note='morality 是"道德"（该不该），mortality 是"死亡率"（死多少；-tal 是终局）；一德一死。',
   tip='mor**a**lity 德→道德；mort**a**lity 死→死亡率。',
   egs=['**Morality** matters more than law.','Infant **mortality** has fallen.']),
 dict(type=FP, src=SRC, rows=[
   ('move','移动','移动','v. 移动/感动'),
   ('movie','电影','电影','n. 电影')],
   note='move 是"移动"（动起来），movie 是"电影"（会动的画面；-v- 是影像）；一动一片。',
   tip='m**o**ve 动→移动；mov**i**e 影→电影。',
   egs=['Do not **move** the chair.','We saw a great **movie**.']),
 dict(type=FP, src=SRC, rows=[
   ('naive','天真的','天真的','a. 天真的/幼稚的'),
   ('native','本地人,本国的','本国的','a. 本国的/与生俱来的; n. 本地人')],
   note='naive 是"天真的"（不懂事），native 是"本国的、天生的"（本土的）；一痴一土。',
   tip='na**i**ve 真→天真的；nat**i**ve 土→本国的。',
   egs=['He is **naive** about money.','She speaks her **native** language.']),
 dict(type=FP, src=SRC, rows=[
   ('neuron','神经原','神经原','n. 神经原/神经细胞'),
   ('neutron','中子','中子','n. 中子')],
   note='neuron 是"神经元"（神经细胞），neutron 是"中子"（原子里的粒子；-t- 是物理）；一神一中。',
   tip='ne**u**ron 神经→神经原；neutr**o**n 子→中子。',
   egs=['A **neuron** carries signals.','The **neutron** has no charge.']),
 dict(type=FP, src=SRC, rows=[
   ('pace','速度,步调','速度','n. 速度/步法; v. 踱步'),
   ('pane','窗玻璃','窗玻璃','n. 窗玻璃/窗格')],
   note='pace 是"步速"（走的快慢），pane 是"窗玻璃"（一块玻璃；-n- 是窗）；一步一玻。',
   tip='p**a**ce 步→速度；pan**e** 玻→窗玻璃。',
   egs=['Walk at a steady **pace**.','A **pane** of glass broke.']),
 dict(type=FP, src=SRC, rows=[
   ('pant','喘息','喘息','v. 喘息/渴望'),
   ('plant','植物','植物','n. 植物; v. 种植')],
   note='pant 是"喘息"（喘大气），plant 是"植物"（种下去的；-l- 是长）；一气一长。',
   tip='p**a**nt 喘→喘息；pl**a**nt 植→植物。',
   egs=['The dog **panted** heavily.','Water the **plant** daily.']),
 dict(type=FP, src=SRC, rows=[
   ('piece','块,片','块','n. 块/片/篇'),
   ('pierce','刺穿','刺穿','v. 刺穿/穿透')],
   note='piece 是"一块"（一部分），pierce 是"刺穿"（扎透；-r- 是尖）；一块一穿。',
   tip='pi**e**ce 块→块；pie**r**ce 尖→刺穿。',
   egs=['A **piece** of cake, please.','The nail **pierced** the tire.']),
 dict(type=FP, src=SRC, rows=[
   ('pint','品脱','品脱','n. 品脱(容量单位)'),
   ('print','打印,印刷','打印','n. 印刷物; v. 打印')],
   note='pint 是"品脱"（容量单位），print 是"印刷"（印出来；-r- 是印）；一量一印。',
   tip='p**i**nt 量→品脱；pr**i**nt 印→打印。',
   egs=['He drank a **pint** of milk.','**Print** the report clearly.']),
 dict(type=FP, src=SRC, rows=[
   ('plan','计划','计划','n. 计划/方案'),
   ('plant','植物','植物','n. 植物; v. 种植')],
   note='plan 是"计划"（先想后做），plant 是"植物"（种出来的；-l- 是长）；一想一长。',
   tip='pl**a**n 想→计划；pl**a**nt 植→植物。',
   egs=['We **plan** to travel in May.','The **plant** needs sunlight.']),
 dict(type=FP, src=SRC, rows=[
   ('plane','平面,飞机','飞机','n. 飞机/平面'),
   ('planet','行星','行星','n. 行星')],
   note='plane 是"飞机"（会飞的），planet 是"行星"（天上转的；-t- 是天体）；一飞一天。',
   tip='pl**a**ne 飞→飞机；plane**t** 星→行星。',
   egs=['The **plane** landed safely.','Earth is our **planet**.']),
 dict(type=F, src=SRC, rows=[
   ('plea','恳求','恳求','n. 恳求/抗辩'),
   ('plead','辩护,恳求','恳求','v. 辩护/恳求')],
   note='plea 是"恳求"（名词，请求），plead 是"辩护、恳求"（动词，法庭上说）；一名一动。',
   tip='ple**a** 求→恳求; plead**-** 辩→恳求。',
   egs=['Her **plea** moved the judge.','Lawyers **plead** for the accused.']),
 dict(type=FP, src=SRC, rows=[
   ('pure','纯的','纯的','a. 纯的/纯洁的'),
   ('purse','钱包','钱包','n. 钱包/金钱')],
   note='pure 是"纯的"（不掺假），purse 是"钱包"（装钱的；-r- 是钱袋）；一纯一钱。',
   tip='p**u**re 纯→纯的；purs**e** 钱→钱包。',
   egs=['The water is **pure**.','She kept coins in her **purse**.']),
 dict(type=FP, src=SRC, rows=[
   ('race','赛跑,比赛','比赛','n. 比赛/种族; v. 赛跑'),
   ('trace','痕迹','痕迹','n. 痕迹/踪迹; v. 追踪')],
   note='race 是"比赛"（比快慢），trace 是"痕迹"（留下的踪迹；-t- 是迹）；一赛一迹。',
   tip='r**a**ce 赛→比赛；tr**a**ce 迹→痕迹。',
   egs=['He won the **race**.','Police found no **trace**.']),
 dict(type=FP, src=SRC, rows=[
   ('radial','放射状的','放射状的','a. 放射状的/半径的'),
   ('radical','激进分子,激进的','激进的','a. 激进的/根本的; n. 激进分子')],
   note='radial 是"放射状的"（从中心散开），radical 是"激进的"（从根上改；-ic 的）；一散一改。',
   tip='radi**a**l 散→放射状的；radic**a**l 根→激进的。',
   egs=['**Radial** lines spread out.','He holds **radical** views.']),
 dict(type=FP, src=SRC, rows=[
   ('raid','袭击','袭击','n. 袭击; v. 奇袭'),
   ('rapid','迅速的','迅速的','a. 迅速的/急的')],
   note='raid 是"袭击"（突然打一下），rapid 是"迅速的"（非常快；-p- 是快）；一击一快。',
   tip='r**ai**d 袭→袭击；r**a**pid 快→迅速的。',
   egs=['Pirates made a **raid**.','He made a **rapid** recovery.']),
 dict(type=FP, src=SRC, rows=[
   ('rail','铁轨','铁轨','n. 铁轨/栏杆; v. 责骂'),
   ('trail','小径','小径','n. 小径/踪迹; v. 拖')],
   note='rail 是"铁轨"（火车走的），trail 是"小径"（人走的土路；-t- 是路）；一轨一路。',
   tip='r**ai**l 轨→铁轨；tr**ai**l 径→小径。',
   egs=['The train left the **rail**.','Follow the mountain **trail**.']),
 dict(type=FP, src=SRC, rows=[
   ('read','读','读','v. 读/阅读'),
   ('tread','踏','踏','v. 踏/行走; n. 鞋底')],
   note='read 是"读"（用眼），tread 是"踏"（用脚；-t- 是脚）；一眼一脚。',
   tip='r**ea**d 读→读；tr**ea**d 踏→踏。',
   egs=['She **read** the letter twice.','**Tread** carefully on ice.']),
 dict(type=FP, src=SRC, rows=[
   ('rifle','步枪','步枪','n. 步枪; v. 抢夺'),
   ('trifle','琐事','琐事','n. 琐事/少量')],
   note='rifle 是"步枪"（武器），trifle 是"琐事"（小事一桩；-f- 是轻）；一重一轻。',
   tip='r**i**fle 武→步枪；tr**i**fle 琐→琐事。',
   egs=['The soldier cleaned his **rifle**.','It is only a **trifle**.']),
 dict(type=FP, src=SRC, rows=[
   ('ring','环,戒指','环','n. 环/戒指/铃声; v. 响'),
   ('wring','扭绞','拧','v. 拧/绞/扭')],
   note='ring 是"环、铃响"（圈或声），wring 是"拧"（扭干水；-w- 是扭）；一环一拧。',
   tip='r**i**ng 圈→环；wr**i**ng 扭→拧。',
   egs=['She wore a gold **ring**.','**Wring** the wet cloth.']),
 dict(type=FP, src=SRC, rows=[
   ('sack','麻布袋','麻布袋','n. 麻布袋; v. 洗劫'),
   ('snack','小吃','小吃','n. 小吃/快餐')],
   note='sack 是"麻袋"（装东西的大袋），snack 是"小吃"（零嘴；-n- 是吃）；一袋一吃。',
   tip='s**a**ck 袋→麻布袋；sn**a**ck 食→小吃。',
   egs=['A **sack** of rice.','He ate a **snack**.']),
 dict(type=FP, src=SRC, rows=[
   ('sail','帆','帆','n. 帆/帆船; v. 航行'),
   ('snake','蛇','蛇','n. 蛇; v. 曲折行进')],
   note='sail 是"帆"（船上的布），snake 是"蛇"（-n- 是蜿蜒）；一帆一蛇。',
   tip='s**ai**l 帆→帆；sn**a**ke 蛇→蛇。',
   egs=['The **sail** caught the wind.','A **snake** slid away.']),
 dict(type=FP, src=SRC, rows=[
   ('peak','山峰','山峰','n. 山峰/顶点; a. 最高的'),
   ('speak','说','说','v. 说/发言')],
   note='peak 是"山峰"（最高的地方），speak 是"说话"（嘴的事；-s- 是声）；一峰一语。',
   tip='p**ea**k 峰→山峰；sp**ea**k 说→说。',
   egs=['Snow covered the **peak**.','May I **speak** to you?']),
 dict(type=FP, src=SRC, rows=[
   ('sale','出售','出售','n. 出售/减价销售'),
   ('scale','比例,规模','比例','n. 比例/规模/秤')],
   note='sale 是"出售"（卖东西），scale 是"比例、秤"（量轻重、比大小；-c- 是秤）；一卖一量。',
   tip='s**a**le 卖→出售；sc**a**le 量→比例。',
   egs=['The **sale** ends today.','Weigh it on the **scale**.']),
 dict(type=FP, src=SRC, rows=[
   ('sand','沙子','沙子','n. 沙子'),
   ('stand','站立','站立','v. 站立/忍受')],
   note='sand 是"沙子"（地上的小颗粒），stand 是"站立"（站着；-t- 是立）；一沙一立。',
   tip='s**a**nd 沙→沙子；st**a**nd 立→站立。',
   egs=['**Sand** got in my shoes.','**Stand** up, please.']),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
