# -*- coding: utf-8 -*-
"""易混词 batch6（形近/音近专项 3）：31 组。中文取自词库；只增不删双闸同 b1。
含 gratitude/latitude 人工组（attitude 4-word 族被双闸拦下后，给 gratitude 单独配覆盖）。
用法: python _mk_cf_b6.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

G = [
 dict(type='形+音', rows=[
   ('soccer','英式足球','英式足球','n. 英式足球（美式足球是 football）'),
   ('saucer','茶碟','茶碟','n. 茶碟/茶托')],
   note='soccer 是"英式足球"（运动），saucer 是"茶碟"（餐具）；读音相近，词义无关。',
   tip='so**ccer** 踢球；sau**cer** 托茶杯。',
   egs=['The boys play **soccer** after school.','She placed the cup on the **saucer**.']),
 dict(type='形+音', rows=[
   ('circuit','电路','电路','n. 电路/环道'),
   ('circus','马戏团','马戏团','n. 马戏团/竞技场')],
   note='circuit 是"电路/环行道"，circus 是"马戏团"；circ- 前缀相同，后半不同。',
   tip='circ**uit** 走一圈→电路/环道；circ**us** 圆场→马戏团。',
   egs=['A short **circuit** started the fire.','The **circus** came to town.']),
 dict(type='形+音', rows=[
   ('format','开本','开本','n. 开本/版式/格式'),
   ('formal','正式的','正式','a. 正式的/拘谨的')],
   note='format 是"格式/版式"（名词），formal 是"正式的"（形容词）。',
   tip='for**mat** 编排→格式；for**mal** 礼数→正式。',
   egs=['Save the file in PDF **format**.','This is a **formal** occasion.']),
 dict(type='形+音', rows=[
   ('reputation','名誉','名誉','n. 名誉/声望'),
   ('repetition','重复','重复','n. 重复/背诵')],
   note='reputation 是"名誉/声望"，repetition 是"重复"；词义词性都不同。',
   tip='re**put**ation 众人评→名誉；re**pet**ition 再说→重复。',
   egs=['The school has a good **reputation**.','Learning by **repetition** works.']),
 dict(type='形+音', rows=[
   ('hungry','饥饿的','饥饿','a. 饥饿的/渴望的'),
   ('hurry','匆忙','匆忙','n./v. 匆忙/催促')],
   note='hungry 是"饥饿的"（形容词），hurry 是"匆忙/催促"（名/动）；词义词性都不同。',
   tip='h**ungry** 肚子空→饥饿；h**urry** 赶→匆忙。',
   egs=['The **hungry** children ate quickly.','Do not **hurry** the decision.']),
 dict(type='形+音', rows=[
   ('confident','有信心的','有信心','a. 有信心的/有把握的'),
   ('continent','大陆','大陆','n. 大陆/洲')],
   note='confident 是"有信心的"（形容词），continent 是"大陆"（名词）；con- 前缀相同。',
   tip='con**fident** 信→有信心；con**tinent** 连成一片→大陆。',
   egs=['She is **confident** of winning.','Africa is a **continent**.']),
 dict(type='形+音', rows=[
   ('welfare','福利','福利','n. 福利/幸福'),
   ('warfare','战争','战争','n. 战争/交战')],
   note='welfare 是"福利"（民生），warfare 是"战争"（军事）；词义词性都不同。',
   tip='**wel**fare 好→福利；**war**fare 战→战争。',
   egs=['The state provides **welfare** support.','Modern **warfare** uses drones.']),
 dict(type='形+音', rows=[
   ('capture','抓取','抓取','n./vt. 抓取/捕获'),
   ('capsule','胶囊','胶囊','n. 胶囊/航天舱')],
   note='capture 是"抓取/捕获"（动作），capsule 是"胶囊"（物体）；读音相近。',
   tip='cap**ture** 抓→捕获；cap**sule** 小盒→胶囊。',
   egs=['The police **captured** the thief.','Take one **capsule** after meals.']),
 dict(type='形+音', rows=[
   ('electrical','电的','电','a. 电的/与电有关的'),
   ('electrician','电工','电工','n. 电工/电气技师')],
   note='electrical 是"电的"（形容词），electrician 是"电工"（人）；-al/-ian 后缀决定词性。',
   tip='electr**ical** 与电有关；electr**ician** 人→电工。',
   egs=['An **electrical** fault caused the fire.','We called an **electrician**.']),
 dict(type='形+音', rows=[
   ('flower','花','花','n./vi. 花/开花'),
   ('follower','从者','从者','n. 追随者/属下')],
   note='flower 是"花"，follower 是"追随者"；词义词性都不同。',
   tip='fl**ower** 花开；f**ollow**er 跟随→从者。',
   egs=['The **flower** smells sweet.','He has thousands of **followers**.']),
 dict(type='形+音', rows=[
   ('bureau','局','局','n. 局/办公处'),
   ('burial','埋葬','埋葬','n. 埋葬/葬礼')],
   note='bureau 是"局/办公处"（办公），burial 是"埋葬"（丧葬）；读音相近，词义无关。',
   tip='bur**eau** 办公室→局；bur**ial** 埋→埋葬。',
   egs=['She works at the weather **bureau**.','The **burial** was held at dawn.']),
 dict(type='形+音', rows=[
   ('colonel','陆军上校','陆军上校','n. 陆军上校'),
   ('colonial','殖民的','殖民','a. 殖民的/殖民地的')],
   note='colonel 是"陆军上校"（军衔，名词），colonial 是"殖民的"（形容词）；词义词性都不同。',
   tip='colo**nel** 军职→上校；colo**nial** 拓殖→殖民的。',
   egs=['The **colonel** gave the order.','The city has a **colonial** past.']),
 dict(type='形+音', rows=[
   ('cousin','堂兄弟姊妹','堂兄弟','n. 堂/表兄弟姊妹'),
   ('coffin','棺材','棺材','n. 棺材/灵柩')],
   note='cousin 是"堂表亲"（人），coffin 是"棺材"（物）；词义词性都不同。',
   tip='cou**sin** 亲→堂兄弟；co**ffin** 装殓→棺材。',
   egs=['My **cousin** lives nearby.','The **coffin** was lowered slowly.']),
 dict(type='形+音', rows=[
   ('dramatic','戏剧性的','戏剧性','a. 戏剧性的/生动的'),
   ('drastic','激烈的','激烈','a. 激烈的/猛烈的')],
   note='dramatic 是"戏剧性的/突然的"（如 dramatic change），drastic 是"激烈的/严厉的"（如 drastic measures）；都表"大"，搭配不同。',
   tip='dr**am**atic 戏剧→戏剧性；dr**ast**ic 猛→激烈。',
   egs=['There was a **dramatic** improvement.','The government took **drastic** measures.']),
 dict(type='形+音', rows=[
   ('illness','疾病','疾病','n. 疾病'),
   ('idleness','懒惰','懒惰','n. 懒惰/闲散')],
   note='illness 是"疾病"（身体），idleness 是"懒惰/闲散"（状态）；词义词性都不同。',
   tip='ill**ness** 病→疾病；idl**eness** 闲→懒惰。',
   egs=['A serious **illness** kept him home.','**Idleness** is the devil\'s workshop.']),
 dict(type='形+音', rows=[
   ('promotion','晋级','晋级','n. 晋级/促销'),
   ('proportion','比例','比例','n. 比例/比率')],
   note='promotion 是"晋级/晋升"，proportion 是"比例"；词义词性都不同。',
   tip='pro**motion** 向前→晋级；pro**portion** 份→比例。',
   egs=['She got a **promotion** last month.','A large **proportion** of students passed.']),
 dict(type='形+音', rows=[
   ('landing','登陆','登陆','n. 登陆/降落'),
   ('lining','衬里','衬里','n. 衬里/内层'),
   ('longing','渴望','渴望','n. 渴望/憧憬')],
   note='三个 -ing 名词：landing 登陆/降落，lining 衬里，longing 渴望；词义词性都不同。',
   tip='l**and**ing 落地→登陆；l**in**ing 里子→衬里；l**ong**ing 长久→渴望。',
   egs=['The plane made a smooth **landing**.','The coat has a silk **lining**.','He felt a deep **longing** for home.']),
 dict(type='形+音', rows=[
   ('entrance','入口','入口','n. 入口/进入'),
   ('enhance','提高','提高','vt. 提高/加强')],
   note='entrance 是"入口"（名词，注意重音在首音节），enhance 是"提高/增强"（动词）。',
   tip='en**trance** 走进去→入口；en**hance** 抬高→提高。',
   egs=['Meet me at the main **entrance**.','Exercise can **enhance** your mood.']),
 dict(type='形+音', rows=[
   ('idiot','白痴','白痴','n. 白痴/蠢人'),
   ('idiom','习语','习语','n. 习语/成语')],
   note='idiot 是"白痴"（骂人蠢），idiom 是"习语/成语"（语言单位）；词义词性都不同。',
   tip='idi**ot** 人→白痴；idi**om** 语言方式→习语。',
   egs=['Do not call him an **idiot**.','"Under the weather" is an **idiom**.']),
 dict(type='形+音', rows=[
   ('liquid','液体','液体','n./a. 液体/液体的'),
   ('liquor','酒','酒','n. 酒/烈酒')],
   note='liquid 是"液体"（统称），liquor 是"酒/烈酒"（特指含酒精饮料）。',
   tip='li**quid** 流动→液体；li**quor** 饮用→酒。',
   egs=['Add a little **liquid** to the mix.','The shop sells beer and **liquor**.']),
 dict(type='形+音', rows=[
   ('translation','翻译','翻译','n. 翻译/译文'),
   ('transaction','交易','交易','n. 交易/办理')],
   note='translation 是"翻译/译文"（语言转换），transaction 是"交易"（商业往来）；trans- 前缀相同。',
   tip='trans**lation** 换语言→翻译；trans**action** 办事→交易。',
   egs=['The **translation** reads well.','Every bank **transaction** was recorded.']),
 dict(type='形+音', rows=[
   ('hunter','猎人','猎人','n. 猎人/猎犬'),
   ('heater','加热器','加热器','n. 加热器')],
   note='hunter 是"猎人"（人），heater 是"加热器"（物）；词义词性都不同。',
   tip='h**unt**er 打猎→猎人；h**eat**er 供热→加热器。',
   egs=['The **hunter** tracked the deer.','Turn on the **heater**, please.']),
 dict(type='形+音', rows=[
   ('reverse','相反','相反','a./n. 相反的/背面'),
   ('revenge','报仇','报仇','n./vt. 报仇/报复')],
   note='reverse 是"相反的/颠倒"（中性），revenge 是"报仇"（带有情绪的动作）；词义词性都不同。',
   tip='re**verse** 倒→相反；re**venge** 复仇→报仇。',
   egs=['Print them in **reverse** order.','He sought **revenge** for his brother.']),
 dict(type='形+音', rows=[
   ('heritage','遗产','遗产','n. 遗产/继承物'),
   ('hesitate','犹豫','犹豫','vi. 犹豫/迟疑')],
   note='heritage 是"遗产"（名词），hesitate 是"犹豫"（动词）；读音相近，词义无关。',
   tip='her**itage** 继承→遗产；hes**itate** 含含糊糊→犹豫。',
   egs=['We must protect our cultural **heritage**.','Do not **hesitate** to ask.']),
 dict(type='形+音', rows=[
   ('ethnic','人种的','人种','a. 种族的/人种的'),
   ('ethics','道德规范','道德规范','n. 道德规范/伦理')],
   note='ethnic 是"种族的"（形容词），ethics 是"道德规范/伦理"（名词）；词义词性都不同。',
   tip='eth**nic** 族→人种的；eth**ics** 准则→道德规范。',
   egs=['The city is known for its **ethnic** diversity.','Medical **ethics** forbids that.']),
 dict(type='形+音', rows=[
   ('radical','激进分子','激进分子','n. 激进分子/词根'),
   ('rascal','流氓','流氓','n. 流氓/淘气鬼')],
   note='radical 是"激进分子/根本的"，rascal 是"流氓/淘蛋鬼"；词义词性都不同。',
   tip='rad**ical** 根→激进/根本；rasc**al** 无赖→流氓。',
   egs=['The **radical** demanded change.','That little **rascal** hid my keys.']),
 dict(type='形+音', rows=[
   ('dependent','依赖他人者','依赖他人者','n./a. 依赖他人者/依赖的'),
   ('defendant','被告','被告','n. 被告')],
   note='dependent 是"依赖的/受抚养者"，defendant 是"被告"（法律用语）；词义词性都不同。',
   tip='de**pendent** 吊在…上→依赖；de**fendant** 被诉→被告。',
   egs=['The child is **dependent** on his parents.','The **defendant** pleaded not guilty.']),
 dict(type='形+音', rows=[
   ('involve','包括','包括','vt. 包括/使陷入'),
   ('invoice','发票','发票','n. 发票/发货单')],
   note='involve 是"包括/牵涉"（动词），invoice 是"发票"（名词）；词义词性都不同。',
   tip='in**volve** 卷进去→包括；in**voice** 单据→发票。',
   egs=['The job **involves** travel.','Keep the **invoice** for a refund.']),
 dict(type='形+音', rows=[
   ('garage','车库','车库','n. 车库/修车厂'),
   ('garbage','垃圾','垃圾','n. 垃圾/废物')],
   note='garage 是"车库"（停车的），garbage 是"垃圾"（扔的）；读音相近，词义无关。',
   tip='gar**age** 停车→车库；garb**age** 废弃物→垃圾。',
   egs=['Park the car in the **garage**.','Take out the **garbage**.']),
 dict(type='形+音', rows=[
   ('potato','马铃薯','马铃薯','n. 马铃薯/土豆'),
   ('tomato','番茄','番茄','n. 番茄/西红柿')],
   note='potato 是"马铃薯"，tomato 是"番茄"；两种常见蔬菜，拼写只差一格。',
   tip='p**otato** 地里挖→马铃薯；t**omato** 红果→番茄。',
   egs=['Boil the **potato** until soft.','Add the **tomato** to the salad.']),
 dict(type='形+音', rows=[
   ('gratitude','感激之情','感激','n. 感激之情'),
   ('latitude','纬度','纬度','n. 纬度/范围')],
   note='gratitude 是"感激之情"（grate 感恩），latitude 是"纬度/范围"；同属 -titude 家族但词义无关（另见 altitude/attitude 组）。',
   tip='grat**itude** 感恩→感激；lat**itude** 横向跨度→纬度。',
   egs=['She showed her **gratitude** with a letter.','Sailors once measured **latitude** by the stars.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
