# -*- coding: utf-8 -*-
"""易混词 batch12（自挖候选 2）：30 组形近对，来自 _mine_form_cf.py 候选池。
中文取自词库；来源：词库机筛形近候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b12.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'

G = [
 dict(type='形+音', src=SRC, rows=[
   ('grandfather','祖父','祖父','n. 祖父/外祖父'),
   ('grandmother','祖母','祖母','n. 祖母/外祖母')],
   note='grandfather 是"祖父"，grandmother 是"祖母"；-father/-mother 后缀决定性别。',
   tip='grand**father** 祖父；grand**mother** 祖母。',
   egs=['My **grandfather** tells great stories.','My **grandmother** bakes cookies.']),
 dict(type='形', src=SRC, rows=[
   ('casual','偶然的','偶然','a. 偶然的/随意的'),
   ('coastal','海岸的','海岸','a. 海岸的/沿海的')],
   note='casual 是"偶然的/随意的"（casual clothes 休闲装），coastal 是"沿海的"（地理）；词义词性都不同。',
   tip='cas**ual** 碰→偶然；coast**al** 岸→海岸的。',
   egs=['It was just a **casual** remark.','**Coastal** cities face storms.']),
 dict(type='形', src=SRC, rows=[
   ('civilian','平民','平民','n./a. 平民/民用的'),
   ('civility','礼貌','礼貌','n. 礼貌/礼仪'),
   ('civilize','使开化','使开化','vt. 使开化/使文明')],
   note='civilian 是"平民"（人），civility 是"礼貌"（教养），civilize 是"使文明"（动作）；同根而词性词义不同。',
   tip='civ**ilian** 人→平民；civil**ity** 德→礼貌；civil**ize** 化→使开化。',
   egs=['**Civilian** areas were spared.','He treated us with **civility**.','Schools help **civilize** society.']),
 dict(type='形+音', src=SRC, rows=[
   ('outdoor','户外的','户外','a. 户外的/露天的'),
   ('outlook','观点','观点','n. 观点/前途/景色')],
   note='outdoor 是"户外的"（形容词，outdoor activities 户外活动），outlook 是"观点/前景"（名词）。',
   tip='out**door** 门→户外；out**look** 看→观点。',
   egs=['We love **outdoor** sports.','She has a positive **outlook**.']),
 dict(type='形+音', src=SRC, rows=[
   ('biology','生物学','生物学','n. 生物学'),
   ('apology','道歉','道歉','n. 道歉/辩护')],
   note='biology 是"生物学"（学科），apology 是"道歉"（言语行为）；词义词性都不同。',
   tip='bio**logy** 生命→生物学；ap**ology** 辩→道歉。',
   egs=['She majors in **biology**.','He accepted my **apology**.']),
 dict(type='序', src=SRC, rows=[
   ('generate','产生','产生','vt. 产生/导致'),
   ('teenager','少年','少年','n. 青少年')],
   note='generate 是"产生"（动词，发电/产生想法），teenager 是"青少年"（人）；词义词性都不同。',
   tip='gen**erate** 生→产生；**teen**ager 十几岁→少年。',
   egs=['Wind farms **generate** power.','Every **teenager** wants freedom.']),
 dict(type='形+音', src=SRC, rows=[
   ('pleasant','愉快的','愉快','a. 愉快的/可爱的'),
   ('peasant','农夫','农夫','n. 农夫/乡下人')],
   note='pleasant 是"愉快的"（形容词，说感受），peasant 是"农夫"（名词，说人）；一词之差。',
   tip='plea**sant** 悦→愉快；pe**asant** 农→农夫。',
   egs=['A **pleasant** surprise.','The **peasant** worked the fields.']),
 dict(type='形', src=SRC, rows=[
   ('safely','安全地','安全','adv. 安全地'),
   ('solely','仅仅','仅仅','adv. 仅仅/单独地')],
   note='safely 是"安全地"（无危险），solely 是"仅仅/单独地"（sole 只）；词义词性都不同。',
   tip='safe**ly** 安→安全地；sole**ly** 只→仅仅。',
   egs=['They arrived **safely**.','It was done **solely** for money.']),
 dict(type='形', src=SRC, rows=[
   ('advocate','提倡者','提倡者','n. 提倡者；vt. 提倡'),
   ('allocate','分派','分派','vt. 分派/分配')],
   note='advocate 是"提倡者/主张"（拥护），allocate 是"分配/分派"（发放资源）；词义词性都不同。',
   tip='ad**vocate** 声→提倡；all**ocate** 地方→分派。',
   egs=['She is an **advocate** of change.','**Allocate** funds carefully.']),
 dict(type='形', src=SRC, rows=[
   ('clever','聪明的','聪明','a. 聪明的/精明的'),
   ('cleaner','清洁工人','清洁工人','n. 清洁工人/清洁剂')],
   note='clever 是"聪明的"（形容词，说人机灵），cleaner 是"清洁工/清洁剂"（名词）；一词之差。',
   tip='cle**ver** 灵→聪明；clea**ner** 净→清洁工。',
   egs=['A **clever** idea.','The **cleaner** comes on Mondays.']),
 dict(type='形', src=SRC, rows=[
   ('criteria','标准','标准','pl. 标准（复数）'),
   ('criterion','标准','标准','n. 标准/准则（单数）')],
   note='criteria 是"标准"（复数，criteria are），criterion 是"标准"（单数，a criterion is）；单复数别用混。',
   tip='criteri**a** 复数收 a；criteri**on** 单数收 on。',
   egs=['What are the **criteria**?','Price is one **criterion**.']),
 dict(type='形+音', src=SRC, rows=[
   ('detective','侦探','侦探','n. 侦探'),
   ('detection','发现','发现','n. 发现/察觉')],
   note='detective 是"侦探"（人），detection 是"察觉/发现"（事，crime detection 破案）；词义词性都不同。',
   tip='det**ective** 人→侦探；det**ection** 事→发现。',
   egs=['The **detective** solved the case.','Early **detection** saves lives.']),
 dict(type='形', src=SRC, rows=[
   ('fence','围墙','围墙','n. 围墙/栅栏'),
   ('fierce','凶猛的','凶猛','a. 凶猛的/猛烈的')],
   note='fence 是"围墙/栅栏"（名词，sit on the fence 骑墙），fierce 是"凶猛的/猛烈的"（形容词）；词义词性都不同。',
   tip='fe**nce** 拦→围墙；fi**erce** 猛→凶猛。',
   egs=['The dog jumped the **fence**.','A **fierce** wind blew.']),
 dict(type='形', src=SRC, rows=[
   ('imperial','帝王的','帝王','a. 帝王的/至尊的'),
   ('impartial','公平的','公平','a. 公平的/不偏不倚的')],
   note='imperial 是"帝王的/帝国的"（与皇权有关），impartial 是"公正的"（不偏袒，im- 表"不"）；一词之差，一霸一公。',
   tip='im**perial** 帝国→帝王；**im**partial 不偏→公平。',
   egs=['The **imperial** palace opened.','Judges must be **impartial**.']),
 dict(type='形', src=SRC, rows=[
   ('chronic','慢性的','慢性','a. 慢性的/长期性的'),
   ('chronicle','编年史','编年史','n. 编年史/记录')],
   note='chronic 是"慢性的/长期的"（形容词，chronic disease 慢性病），chronicle 是"编年史"（名词）。',
   tip='chron**ic** 性→慢性的；chron**icle** 书→编年史。',
   egs=['He suffers **chronic** pain.','The book is a **chronicle** of the war.']),
 dict(type='形', src=SRC, rows=[
   ('emotion','情绪','情绪','n. 情绪/情感'),
   ('erosion','腐蚀','腐蚀','n. 腐蚀/侵蚀')],
   note='emotion 是"情绪"（心理），erosion 是"腐蚀/侵蚀"（自然或信任的损耗）；词义词性都不同。',
   tip='e**motion** 动→情绪；e**rosion** 咬→腐蚀。',
   egs=['He hid his **emotion**.','Soil **erosion** harms farms.']),
 dict(type='形', src=SRC, rows=[
   ('cherry','樱桃','樱桃','n. 樱桃/樱桃树'),
   ('clergy','牧师','牧师','n. 牧师/神职人员')],
   note='cherry 是"樱桃"（水果），clergy 是"神职人员"（人，总称）；词义词性都不同。',
   tip='che**rry** 果→樱桃；cle**rgy** 教→牧师。',
   egs=['A bowl of **cherry** tomatoes.','The local **clergy** attended.']),
 dict(type='形', src=SRC, rows=[
   ('mixture','混合','混合','n. 混合/混合物'),
   ('moisture','湿气','湿气','n. 湿气/水分')],
   note='mixture 是"混合物"（混在一起的东西），moisture 是"湿气/水分"（潮湿）；词义词性都不同。',
   tip='mix**ture** 混→混合；moist**ure** 潮→湿气。',
   egs=['Add the **mixture** slowly.','The desert air lacks **moisture**.']),
 dict(type='形', src=SRC, rows=[
   ('perception','知觉','知觉','n. 知觉/领悟力'),
   ('perfection','完美','完美','n. 完美/完成')],
   note='perception 是"知觉/看法"（感知），perfection 是"完美"（无瑕疵）；词义词性都不同。',
   tip='per**ception** 感→知觉；per**fection** 全→完美。',
   egs=['Public **perception** is changing.','She plays to **perfection**.']),
 dict(type='形', src=SRC, rows=[
   ('partial','部分的','部分','a. 部分的/偏袒的'),
   ('particle','颗粒','颗粒','n. 颗粒/粒子')],
   note='partial 是"部分的/偏袒的"（形容词），particle 是"微粒/粒子"（名词，dust particles 尘埃）；词义词性都不同。',
   tip='part**ial** 偏→部分；part**icle** 点→颗粒。',
   egs=['A **partial** recovery.','A **particle** of dust.']),
 dict(type='形+音', src=SRC, rows=[
   ('treasure','宝物','宝物','n. 宝物/财富；vt. 珍爱'),
   ('treasurer','会计','会计','n. 会计/司库')],
   note='treasure 是"宝藏/珍爱"（物或动作），treasurer 是"会计/司库"（管钱的人）；词义词性都不同。',
   tip='treas**ure** 财→宝物；treas**urer** 人→会计。',
   egs=['They dug for **treasure**.','The club **treasurer** keeps records.']),
 dict(type='形', src=SRC, rows=[
   ('fifteen','十五','十五','num. 十五'),
   ('sixteen','十六','十六','num. 十六')],
   note='fifteen 是"十五"，sixteen 是"十六"；数字形近易看错，注意中间 fif-/six-。',
   tip='fif**teen** 五→十五；six**teen** 六→十六。',
   egs=['She is **fifteen** today.','He turns **sixteen** in May.']),
 dict(type='形', src=SRC, rows=[
   ('invitation','邀请','邀请','n. 邀请/请柬'),
   ('indication','指示','指示','n. 指示/迹象')],
   note='invitation 是"邀请"（请人来），indication 是"指示/迹象"（显示信号）；词义词性都不同。',
   tip='in**vitation** 请→邀请；in**dication** 指→指示。',
   egs=['Thanks for the **invitation**.','There is no **indication** of rain.']),
 dict(type='形', src=SRC, rows=[
   ('lecture','演讲','演讲','n. 演讲/训诫'),
   ('leisure','空闲','空闲','n. 空闲/悠闲')],
   note='lecture 是"演讲/讲课"（学），leisure 是"闲暇"（歇，leisure time 休闲时光）；一词之差，一忙一闲。',
   tip='le**cture** 讲→演讲；lei**sure** 闲→空闲。',
   egs=['The **lecture** was boring.','I read for **leisure**.']),
 dict(type='形', src=SRC, rows=[
   ('goodness','仁慈','仁慈','n. 仁慈/善良'),
   ('goddess','女神','女神','n. 女神')],
   note='goodness 是"仁慈/善良"（品德），goddess 是"女神"（神）；词义词性都不同。',
   tip='good**ness** 善→仁慈；god**dess** 神→女神。',
   egs=['Thank **goodness** you are safe.','Athena is a Greek **goddess**.']),
 dict(type='形', src=SRC, rows=[
   ('homework','家庭作业','家庭作业','n. 家庭作业'),
   ('housework','家事','家事','n. 家务/家事')],
   note='homework 是"（学生的）功课"，housework 是"（家里的）家务"；一词之差，一学一做。',
   tip='home**work** 作业；house**work** 家事。',
   egs=['Finish your **homework** first.','They share the **housework**.']),
 dict(type='形', src=SRC, rows=[
   ('interface','界面','界面','n. 界面/接口'),
   ('interfere','妨碍','妨碍','vi. 妨碍/干涉')],
   note='interface 是"界面/接口"（名词，接触面），interfere 是"干涉/妨碍"（动词，interfere with 干扰）；词义词性都不同。',
   tip='inter**face** 面→界面；inter**fere** 冲→妨碍。',
   egs=['The app has a simple **interface**.','Do not **interfere** with nature.']),
 dict(type='形+音', src=SRC, rows=[
   ('jungle','丛林','丛林','n. 丛林/杂乱的一堆'),
   ('jingle','叮当声','叮当声','n. 叮当声'),
   ('juggle','玩戏法','玩戏法','vi. 玩戏法/歪曲')],
   note='jungle 是"丛林"，jingle 是"叮当声"（铃声），juggle 是"耍戏法/篡改"（juggle figures 篡改数字）；词义词性都不同。',
   tip='jun**gle** 密→丛林；jin**gle** 响→叮当声；jug**gle** 抛→玩戏法。',
   egs=['A tiger lives in the **jungle**.','The bells gave a **jingle**.','He can **juggle** three balls.']),
 dict(type='形', src=SRC, rows=[
   ('facial','脸的','脸','a. 脸的/面部的'),
   ('fatal','致命的','致命','a. 致命的/重大的')],
   note='facial 是"面部的"（形容词，facial expression 表情），fatal 是"致命的"（a fatal error 致命错误）；一词之差。',
   tip='fa**cial** 脸→脸的；fa**tal** 命→致命。',
   egs=['A **facial** treatment relaxed her.','The crash proved **fatal**.']),
 dict(type='形', src=SRC, rows=[
   ('monetary','货币的','货币','a. 货币的/金钱的'),
   ('momentary','瞬间的','瞬间','a. 瞬间的/刹那间的')],
   note='monetary 是"货币的"（monetary policy 货币政策），momentary 是"瞬间的"（一会儿）；词义词性都不同。',
   tip='mon**etary** 钱→货币；moment**ary** 刻→瞬间。',
   egs=['**Monetary** policy affects rates.','It was a **momentary** lapse.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
