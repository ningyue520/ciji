# -*- coding: utf-8 -*-
"""易混词 batch16（lev1 形近池 1）：30 组拼写仅差 1 个字母、且不同词干的形近词。
来源：_why41b.py lev==1 挖掘（词库内）+ AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b16.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=F, src=SRC, rows=[
   ('ease','安乐,悠闲','安乐','n. 安乐/悠闲; vt. 减轻/放松'),
   ('tease','戏弄,取笑','戏弄','v. 戏弄/取笑; n. 揶揄')],
   note='ease 是"安乐、悠闲"（放松的状态），tease 是"戏弄、取笑"（拿人开玩笑）；一个安逸一个嘲弄。',
   tip='e**a**se 安→安乐；t**e**ase 戏→戏弄。',
   egs=['The medicine brought him **ease**.','Do not **tease** your little sister.']),
 dict(type=F, src=SRC, rows=[
   ('action','行动,动作','行动','n. 行动/活动/行为'),
   ('auction','拍卖','拍卖','n. 拍卖; vt. 拍卖')],
   note='action 是"行动、动作"（做出来的事），auction 是"拍卖"（公开竞价出卖）；一个做，一个卖。',
   tip='ac**tion** 做→行动；auc**tion** 价→拍卖。',
   egs=['We must take **action** at once.','The vase was sold at **auction**.']),
 dict(type=F, src=SRC, rows=[
   ('actor','男演员,行动者','男演员','n. 演员/行动者'),
   ('factor','因素,因数','因素','n. 因素/要素/代理人')],
   note='actor 是"演员"（演戏的人），factor 是"因素"（起作用的要素）；台上一个人，背后一个因。',
   tip='act**or** 人→演员；fact**or** 作用→因素。',
   egs=['The **actor** forgot his lines.','Diet is an important **factor** in health.']),
 dict(type=FP, src=SRC, rows=[
   ('earth','泥土,地球','泥土','n. 泥土/地球'),
   ('hearth','炉床,灶台','炉床','n. 炉床/灶台/炉边')],
   note='earth 是"泥土、大地"（踩在脚下的土），hearth 是"炉床、灶台"（家里生火的地方）；一地一炉。',
   tip='e**a**rth 大地→泥土；h**ea**rth 火炉→炉床。',
   egs=['Seeds are buried in the **earth**.','The cat slept beside the **hearth**.']),
 dict(type=F, src=SRC, rows=[
   ('lease','租约,租期','租约','n. 租约; vt. 出租'),
   ('please','请,使高兴','请','adv. 请; vt. 使高兴')],
   note='lease 是"租约"（白纸黑字的合同），please 是"请"（嘴上的客气话）；一纸一言。',
   tip='le**a**se 租→租约；pl**ea**se 请→使高兴。',
   egs=['We signed a one-year **lease**.','**Please** close the door.']),
 dict(type=FP, src=SRC, rows=[
   ('edge','边缘,刀刃','边缘','n. 边缘/刀刃/优势'),
   ('wedge','楔子,楔形物','楔子','n. 楔子/楔形物; vt. 楔住')],
   note='edge 是"边缘"（物体的边），wedge 是"楔子"（塞进缝里的三角块）；一边一楔。',
   tip='e**d**ge 边→边缘；we**dge** 楔→楔子。',
   egs=['Do not stand at the **edge** of the cliff.','He forced the door open with a **wedge**.']),
 dict(type=F, src=SRC, rows=[
   ('fight','打架,争吵','打架','n. 打架/斗志; v. 对抗'),
   ('fright','惊骇,吃惊','惊骇','n. 惊骇/吃惊')],
   note='fight 是"打架"（动手对打），fright 是"惊吓"（心里一惊）；一个动手一个吃惊。',
   tip='f**i**ght 打→打架；fr**igh**t 惊→惊骇。',
   egs=['The boys had a **fight** after school.','The crash gave me a **fright**.']),
 dict(type=F, src=SRC, rows=[
   ('lumber','木材,废物','木材','n. 木材/废旧家具; v. 乱堆'),
   ('plumber','水管工人','水管工人','n. 水管工人')],
   note='lumber 是"木材"（木料），plumber 是"水管工"（修管子的人，lead 铅管引申）；一木一管。',
   tip='l**u**mber 木→木材；pl**u**mber 铅管→水管工。',
   egs=['The shed is full of **lumber**.','We called a **plumber** to fix the pipe.']),
 dict(type=F, src=SRC, rows=[
   ('sort','分类,种类','分类','n. 种类; vt. 分类/挑选'),
   ('sport','运动,游戏','运动','n. 运动/游戏')],
   note='sort 是"分类、挑选"（按种类分开），sport 是"运动"（身体的游戏）；一分一玩。',
   tip='s**o**rt 分→分类；sp**o**rt 动→运动。',
   egs=['Please **sort** the cards by color.','Swimming is my favorite **sport**.']),
 dict(type=F, src=SRC, rows=[
   ('shoe','鞋,靴','鞋','n. 鞋/靴'),
   ('shove','推,挤','推','n. 推/挤; vt. 猛推')],
   note='shoe 是"鞋"（穿在脚上），shove 是"推、挤"（用手猛推）；一穿一推。',
   tip='sh**o**e 脚上物→鞋；sh**o**ve 手动作→推。',
   egs=['This **shoe** is too tight.','Give the stuck door a **shove**.']),
 dict(type=F, src=SRC, rows=[
   ('sing','唱,唱歌','唱','v. 唱/演唱/鸣'),
   ('sting','叮,刺痛','叮','n. 叮/刺痛; vt. 叮/刺激')],
   note='sing 是"唱"（嘴出声），sting 是"叮、刺"（虫咬或刺痛）；一唱一疼。',
   tip='s**i**ng 口→唱；st**i**ng 针→叮刺。',
   egs=['Birds **sing** at dawn.','A wasp can **sting** you.']),
 dict(type=F, src=SRC, rows=[
   ('anger','忿怒,激怒','忿怒','n. 忿怒; vt. 激怒'),
   ('danger','危险,威胁','危险','n. 危险/威胁')],
   note='anger 是"愤怒"（对人生气），danger 是"危险"（可能受伤害）；一气一险。',
   tip='ang**e**r 气→忿怒；dang**e**r 险→危险。',
   egs=['He could not hide his **anger**.','Smoking is a **danger** to health.']),
 dict(type=F, src=SRC, rows=[
   ('beast','野兽,畜生','野兽','n. 野兽/畜生'),
   ('breast','胸部,胸怀','胸部','n. 胸部/胸怀; vt. 面对')],
   note='beast 是"野兽"（四条腿的动物），breast 是"胸部"（人的前胸）；一兽一人。',
   tip='be**a**st 兽→野兽；bre**a**st 胸→胸部。',
   egs=['The **beast** escaped from the cage.','The mother held the baby to her **breast**.']),
 dict(type=F, src=SRC, rows=[
   ('bend','使弯曲,屈服','使弯曲','v. 使弯曲/屈服'),
   ('blend','混合','混合','v. 混合; n. 混合')],
   note='bend 是"弯曲"（形状变了），blend 是"混合"（几种东西合一起）；一弯一合。',
   tip='be**n**d 弯→使弯曲；ble**n**d 合→混合。',
   egs=['**Bend** the wire into a loop.','**Blend** the flour with milk.']),
 dict(type=F, src=SRC, rows=[
   ('cart','二轮运货马车','二轮运货马车','n. 二轮运货马车; v. 用车装载'),
   ('chart','图表,海图','图表','n. 图表/海图; vt. 制成图表')],
   note='cart 是"马车"（拉货的车），chart 是"图表"（画数据的图）；一车一图。',
   tip='c**a**rt 车→马车；ch**a**rt 图→图表。',
   egs=['The horse pulled a heavy **cart**.','The **chart** shows sales rising.']),
 dict(type=FP, src=SRC, rows=[
   ('chap','小伙子,龟裂','小伙子','n. 小伙子/颌; v. 皲裂'),
   ('cheap','便宜的,不值钱的','便宜的','a. 便宜的/可鄙的; adv. 便宜地')],
   note='chap 是"小伙子"（家伙），cheap 是"便宜的"（价钱低）；一人一价。',
   tip='ch**a**p 人→小伙子；che**a**p 价→便宜的。',
   egs=['He is a friendly **chap**.','These shoes are very **cheap**.']),
 dict(type=F, src=SRC, rows=[
   ('chat','闲谈,聊天','闲谈','n. 闲谈; v. 聊天'),
   ('cheat','欺骗,作弊','欺骗','n. 欺骗/作弊; v. 骗取')],
   note='chat 是"闲聊"（轻松说话），cheat 是"欺骗、作弊"（不老实）；一闲一骗。',
   tip='ch**a**t 说→闲谈；che**a**t 假→欺骗。',
   egs=['We had a long **chat** over coffee.','He was caught trying to **cheat** in the exam.']),
 dict(type=F, src=SRC, rows=[
   ('chef','厨师','厨师','n. 厨师'),
   ('chief','领袖,主要的','领袖','n. 领袖/酋长; a. 主要的')],
   note='chef 是"厨师"（厨房的头），chief 是"首领"（一群人的头；同一个"头"两处用）；一厨一首。',
   tip='ch**e**f 厨→厨师；chi**e**f 首→领袖。',
   egs=['The **chef** prepared a special dish.','The **chief** of the tribe spoke first.']),
 dict(type=F, src=SRC, rows=[
   ('clap','拍手,鼓掌','拍手','n. 拍手/拍手声; v. 鼓掌'),
   ('clasp','扣子,紧握','扣子','n. 扣子/钩; v. 扣紧/紧握')],
   note='clap 是"拍手"（两手相拍），clasp 是"扣紧、紧握"（扣子或抓住不放）；一拍一扣。',
   tip='cl**a**p 拍→拍手；cl**a**sp 扣→扣紧。',
   egs=['The crowd began to **clap**.','She **clasped** her bag tightly.']),
 dict(type=FP, src=SRC, rows=[
   ('coal','煤,木炭','煤','n. 煤/木炭; v. 加煤'),
   ('coral','珊瑚,珊瑚色','珊瑚','n. 珊瑚/珊瑚色')],
   note='coal 是"煤"（黑石头烧火），coral 是"珊瑚"（海里长的）；一火一海。',
   tip='c**o**al 黑石→煤；cor**a**l 海生→珊瑚。',
   egs=['They burn **coal** in winter.','Divers found red **coral**.']),
 dict(type=F, src=SRC, rows=[
   ('comic','滑稽的,喜剧的','滑稽的','a. 滑稽的/喜剧的; n. 连环漫画'),
   ('cosmic','宇宙的,宇宙航行的','宇宙的','a. 宇宙的/无限的')],
   note='comic 是"滑稽的、喜剧的"（逗人笑），cosmic 是"宇宙的"（大到全宇宙）；一小一大。',
   tip='com**i**c 笑→滑稽的；cosm**i**c 宇宙→宇宙的。',
   egs=['He loves **comic** stories.','**Cosmic** dust fills the galaxy.']),
 dict(type=F, src=SRC, rows=[
   ('cope','应付,竞争','应付','vi. 应付/竞争'),
   ('scope','范围,眼界','范围','n. 范围/眼界/射程')],
   note='cope 是"应付"（想办法对付），scope 是"范围"（管得着的边界）；一对一边。',
   tip='c**o**pe 对→应付；sc**o**pe 界→范围。',
   egs=['She learned to **cope** with stress.','That is beyond the **scope** of this book.']),
 dict(type=F, src=SRC, rows=[
   ('daring','大胆的','大胆的','a. 大胆的'),
   ('darling','亲爱的,可爱的人','亲爱的','n. 亲爱的/可爱的人; a. 可爱的')],
   note='daring 是"大胆的"（敢冒险），darling 是"亲爱的"（心爱的人）；一勇一亲。',
   tip='dar**i**ng 敢→大胆的；darl**i**ng 爱→亲爱的。',
   egs=['It was a **daring** escape.','Good night, my **darling**.']),
 dict(type=F, src=SRC, rows=[
   ('face','脸,正面','脸','n. 脸/正面; vt. 面对'),
   ('facet','方面,琢面','方面','n. (多面体的)面/方面')],
   note='face 是"脸、正面"（一整面），facet 是"琢面、方面"（多面体上的一个面/问题的一个方面）；一整体一局部。',
   tip='f**a**ce 整面→脸；fac**e**t 琢面→方面。',
   egs=['Wash your **face** before dinner.','Every **facet** of the plan was checked.']),
 dict(type=FP, src=SRC, rows=[
   ('fake','假货,假的','假货','n. 假货/欺骗; a. 假的'),
   ('flake','小薄片,扁薄的一层','小薄片','n. 小薄片/火星; v. 剥落')],
   note='fake 是"假货"（冒充真品），flake 是"薄片"（一小片雪/金属屑）；一假一薄。',
   tip='f**a**ke 假→假货；fl**a**ke 片→小薄片。',
   egs=['The painting was a **fake**.','A **flake** of snow landed on his nose.']),
 dict(type=FP, src=SRC, rows=[
   ('fried','油炸的','油炸的','a. 油炸的'),
   ('friend','朋友,支持者','朋友','n. 朋友/支持者')],
   note='fried 是"油炸的"（fry 的过去分词当形容词），friend 是"朋友"（友好的人；fry 油炸 → friend 朋友只差一个字母）；一炸一友。',
   tip='fr**ie**d 油炸→油炸的；fri**e**nd 友好→朋友。',
   egs=['He ordered **fried** chicken.','She is my closest **friend**.']),
 dict(type=F, src=SRC, rows=[
   ('grave','坟墓,庄重的','坟墓','n. 坟墓; a. 庄重的/严肃的'),
   ('gravel','砂砾,碎石','砂砾','n. 砂砾/碎石')],
   note='grave 是"坟墓"（埋人的地方），gravel 是"碎石"（铺路的小石子）；一墓一石。',
   tip='gr**a**ve 墓→坟墓；grav**e**l 石→砂砾。',
   egs=['They visited his **grave**.','The path is covered with **gravel**.']),
 dict(type=F, src=SRC, rows=[
   ('idea','主意,思想','主意','n. 主意/思想/概念'),
   ('ideal','理想,典范','理想','n. 理想/典范; a. 理想的')],
   note='idea 是"主意"（脑子里的念头），ideal 是"理想"（追求的最高目标；-al 的）；一念一标。',
   tip='id**e**a 念→主意；ide**a**l 标→理想。',
   egs=['I have a better **idea**.','Peace is an **ideal** worth pursuing.']),
 dict(type=F, src=SRC, rows=[
   ('inch','英寸,身高','英寸','n. 英寸/身高; v. 慢慢前进'),
   ('pinch','捏,拧','捏','n. 捏/少量; vt. 捏/掐/挤压')],
   note='inch 是"英寸"（长度单位），pinch 是"捏、掐"（两指一夹；还指一撮盐）；一尺一捏。',
   tip='**i**nch 寸→英寸；p**i**nch 夹→捏。',
   egs=['The nail is one **inch** long.','**Pinch** a little salt into the soup.']),
 dict(type=FP, src=SRC, rows=[
   ('lace','饰带,鞋带','鞋带','n. 饰带/鞋带; vt. 系带子'),
   ('place','地方,位置','地方','n. 地方/位置; vt. 放置')],
   note='lace 是"鞋带、花边"（带子），place 是"地方"（地点）；一带一地。',
   tip='l**a**ce 带→鞋带；pl**a**ce 位→地方。',
   egs=['Tie your shoe **lace**.','This is a quiet **place**.']),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
