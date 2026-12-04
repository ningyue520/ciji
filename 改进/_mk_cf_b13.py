# -*- coding: utf-8 -*-
"""易混词 batch13（自挖候选 3）：30 组形近/词族对，来自 _mine_form_cf.py 候选池。
中文取自词库；来源：机筛候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b13.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'

G = [
 dict(type='形', src=SRC, rows=[
   ('paralyze','使瘫痪','瘫痪','vt. 使瘫痪/使麻痹'),
   ('paralyse','使麻痹','麻痹','vt. 使麻痹/使无力')],
   note=' paralyze/paralyse 是一对英美拼写：-ze 美式、-se 英式，意思一样（使瘫痪）。考试里见到任一种都别当成另一个词。',
   tip='美式 -ze，英式 -se：paralyze/paralyse、organize/organise 同理。',
   egs=['Fear seemed to **paralyze** him.','The stroke may **paralyse** one side.']),
 dict(type='形+音', src=SRC, rows=[
   ('eastwards','向东方地','向东','adv. 向东方地'),
   ('westwards','向西','向西','adv. 向西')],
   note='eastwards 是"向东"，westwards 是"向西"；只差开头 e-/w-，方向正好相反，别背串。',
   tip='e**ast**wards 东→向东；w**est**wards 西→向西。',
   egs=['The river flows **eastwards** to the sea.','They sailed **westwards** for weeks.']),
 dict(type='形', src=SRC, rows=[
   ('punctual','准时的','准时','a. 准时的/守时的'),
   ('punctuate','给文章加标点','加标点','vt. 加标点/强调')],
   note='punctual 是"准时的"（形容词，形容人守时），punctuate 是"加标点"（动词， punctuate a sentence）；-al/-ate 决定词性。',
   tip='punct**ual** 准时的；punct**uate** 加标点（punch 的点→标点）。',
   egs=['Please be **punctual** for class.','Remember to **punctuate** your essay.']),
 dict(type='形', src=SRC, rows=[
   ('inflate','使膨胀','膨胀','vt. 使膨胀/使充气'),
   ('insulate','使绝缘','绝缘','vt. 使绝缘/隔离')],
   note='inflate 是"使膨胀/充气"（in- 往里吹气），insulate 是"使绝缘/隔离"（insula 岛→隔成孤岛）；一个充气，一个隔热。',
   tip='in**flate** 吹→膨胀；in**sulate** 岛→绝缘隔离。',
   egs=['We **inflate** the balloons with air.','Rubber can **insulate** electricity.']),
 dict(type='形', src=SRC, rows=[
   ('unify','统一','统一','v. 统一/使成一体'),
   ('purify','变纯净','纯净','vi. 变纯净/提纯')],
   note='unify 是"统一"（uni- 一），purify 是"净化"（pur- 纯）；前缀不同，动作对象不同。',
   tip='**uni**fy 一→统一；**pur**ify 纯→净化。',
   egs=['The treaty helped **unify** Europe.','This machine can **purify** water.']),
 dict(type='形', src=SRC, rows=[
   ('firewood','木柴','木柴','n. 木柴'),
   ('firework','烟火具','烟火','n. 烟火/焰火')],
   note='firewood 是"木柴"（烧火的木头），firework 是"烟花"（fireworks 烟花表演）；-wood/-work 之别。',
   tip='fire**wood** 木头→木柴；fire**work** 作品→烟花。',
   egs=['They gathered **firewood** for the night.','The **fireworks** lit up the sky.']),
 dict(type='形+音', src=SRC, rows=[
   ('embody','具体表达','体现','vt. 具体表达/使具体化'),
   ('embed','使插入','嵌入','vt. 使嵌入/深留脑中')],
   note='embody 是"体现/具体表达"（embody an idea 体现想法），embed 是"嵌入"（embed a nail 钉入、be embedded in 深植于）；一个抽象一个具体。',
   tip='em**body** 身体→体现；em**bed** 床→嵌入。',
   egs=['Her paintings **embody** true beauty.','The bullet was **embedded** in the wall.']),
 dict(type='形+音', src=SRC, rows=[
   ('stiffness','坚硬','坚硬','n. 坚硬/呆板'),
   ('stillness','静止','静止','n. 静止/沉静')],
   note='stiffness 是"僵硬"（stiff 硬的），stillness 是"寂静/静止"（still 静的）；只差一个 f，一个硬一个静。',
   tip='st**iff**ness 硬→僵硬；st**ill**ness 静→寂静。',
   egs=['The **stiffness** of the rope surprised him.','The **stillness** of the night was deep.']),
 dict(type='形', src=SRC, rows=[
   ('superstition','迷信','迷信','n. 迷信'),
   ('superstitious','迷信的','迷信','a. 迷信的')],
   note='superstition 是"迷信"（名词），superstitious 是"迷信的"（形容词）；-tion/-tious 名词变形容词。',
   tip='supersti**tion** 名词；supersti**tious** 形容词。',
   egs=['Breaking a mirror is pure **superstition**.','He is **superstitious** about black cats.']),
 dict(type='形+音', src=SRC, rows=[
   ('eloquent','雄辩的','雄辩','a. 雄辩的/有口才的'),
   ('eloquence','口才','口才','n. 口才/雄辩术')],
   note='eloquent 是"雄辩的"（形容词，修饰人/演讲），eloquence 是"口才"（名词）；-t/-ce 区分形名。',
   tip='eloqu**ent** 形容词；eloqu**ence** 名词。',
   egs=['She gave an **eloquent** speech.','He spoke with great **eloquence**.']),
 dict(type='形+音', src=SRC, rows=[
   ('signify','象征','象征','vt. 象征/预示'),
   ('magnify','放大','放大','vt. 放大/夸大')],
   note='signify 是"象征/意味"（sign 记号→表示），magnify 是"放大"（magn- 大）；一个表意，一个放大。',
   tip='**sign**ify 记号→象征；**magn**ify 大→放大。',
   egs=['A red light **signifies** danger.','This lens can **magnify** tiny objects.']),
 dict(type='形', src=SRC, rows=[
   ('recurrent','再发生的','复发','a. 再发生的/反复的'),
   ('recurrence','再现','复发','n. 再现/再发生')],
   note='recurrent 是"反复出现的"（形容词），recurrence 是"再次发生"（名词，the recurrence of the disease 疾病复发）；同根不同词性。',
   tip='recurr**ent** 形容词；recurr**ence** 名词。',
   egs=['The problem is **recurrent**.','Doctors fear a **recurrence** of the illness.']),
 dict(type='形', src=SRC, rows=[
   ('rupture','破裂','破裂','n. 破裂/裂开; v. (使)破裂'),
   ('rapture','兴高采烈','狂喜','n. 狂喜/着迷')],
   note='rupture 是"破裂"（rupt- 断，rupture of blood vessels 血管破裂），rapture 是"狂喜"（rapt- 夺走→魂被夺走）；一个破一个喜。',
   tip='**rupt**ure 断→破裂；**rapt**ure 夺→狂喜。',
   egs=['The **rupture** of the pipe flooded the room.','She gazed at the baby in **rapture**.']),
 dict(type='形', src=SRC, rows=[
   ('predominant','占主导地位的','主导','a. 占主导地位的'),
   ('predominate','掌握','支配','vt.vi. 占主导地位/支配')],
   note='predominant 是"占主导地位的"（形容词），predominate 是"占主导/支配"（动词）；-ant/-ate 形动之分。',
   tip='predomin**ant** 形容词；predomin**ate** 动词。',
   egs=['English is the **predominant** language here.','Pine trees **predominate** in this forest.']),
 dict(type='形+音', src=SRC, rows=[
   ('descendant','后裔','后裔','n. 后裔/子孙'),
   ('dependent','依赖的','依赖','n. 依赖他人者; a. 依赖的/从属的')],
   note='descendant 是"后裔"（descend 下降→往下传的人），dependent 是"依赖的"（depend 依靠）；一个往下传，一个靠别人。',
   tip='descend**ant** 降→后裔；depend**ent** 靠→依赖。',
   egs=['He is a **descendant** of the king.','The child is **dependent** on her parents.']),
 dict(type='形', src=SRC, rows=[
   ('affluent','丰富的','富裕','a. 富裕的'),
   ('affluence','富裕','富裕','n. 富裕/丰富')],
   note='affluent 是"富裕的"（形容词，an affluent family），affluence 是"富裕"（名词）；-t/-ce 形名对应。',
   tip='afflu**ent** 形容词；afflu**ence** 名词。',
   egs=['They live in an **affluent** suburb.','The country grew in **affluence**.']),
 dict(type='形', src=SRC, rows=[
   ('prudent','审慎的','审慎','a. 审慎的/精明的'),
   ('prudence','审慎','审慎','n. 审慎/慎重')],
   note='prudent 是"审慎的"（形容词，a prudent decision），prudence 是"审慎"（名词）；同根形名。',
   tip='prud**ent** 形容词；prud**ence** 名词。',
   egs=['It is **prudent** to save money.','He acted with great **prudence**.']),
 dict(type='形', src=SRC, rows=[
   ('proficiency','精通','精通','n. 精通/熟练'),
   ('proficient','精通的','精通','n. 高手; a. 精通的/熟练的')],
   note='proficiency 是"精通"（名词，proficiency in English），proficient 是"精通的"（形容词，be proficient at）；-cy/-t 名形对应。',
   tip='profici**ency** 名词；profici**ent** 形容词。',
   egs=['She has **proficiency** in three languages.','He is **proficient** at coding.']),
 dict(type='形', src=SRC, rows=[
   ('appraisal','评价','评价','n. 评价/估价'),
   ('appraise','评价','估价','vt. 评价/估价')],
   note='appraisal 是"评价/估价"（名词），appraise 是"评估"（动词，appraise the situation 估计形势）；-al 名词后缀。',
   tip='apprais**al** 名词；apprais**e** 动词。',
   egs=['The house needs an **appraisal**.','Experts **appraise** the damage.']),
 dict(type='形', src=SRC, rows=[
   ('coincide','一致','一致','vi. 一致/符合'),
   ('concede','承认','让步','vt. 承认/退让; vi. 让步'),
   ('concise','简洁的','简洁','a. 简洁的/简明的')],
   note='coincide 是"一致/巧合"（co- 共同+in 落→落到一起），concede 是"承认/让步"（con- 彻底+cede 走→让到底），concise 是"简洁的"（con-+cise 切→切掉废话）；三个都带 co-，尾巴不同。',
   tip='coin**cide** 落一起→一致；con**cede** 让走→让步；con**cise** 切→简洁。',
   egs=['Our views **coincide** on this point.','He refused to **concede** defeat.','Keep your answer **concise**.']),
 dict(type='形', src=SRC, rows=[
   ('microscope','显微镜','显微镜','n. 显微镜'),
   ('microscopic','显微镜的','微观','a. 微观的/极微小的')],
   note='microscope 是"显微镜"（名词），microscopic 是"微观的/极小的"（形容词，a microscopic error 微不足道的错误）；-scope/-scopic 名形对应。',
   tip='micro**scope** 镜→显微镜；micro**scopic** 镜的→微观的。',
   egs=['Look at the cell under a **microscope**.','The difference is **microscopic**.']),
 dict(type='形', src=SRC, rows=[
   ('diligence','勤奋','勤奋','n. 勤奋'),
   ('diligent','勤勉的','勤勉','a. 勤勉的/用功的')],
   note='diligence 是"勤奋"（名词，due diligence 尽职调查），diligent 是"勤勉的"（形容词，a diligent student）；-ce/-t 名形对应。',
   tip='diligen**ce** 名词；diligen**t** 形容词。',
   egs=['Success comes from **diligence**.','She is a **diligent** worker.']),
 dict(type='形', src=SRC, rows=[
   ('fluent','流利的','流利','a. 流利的/流畅的'),
   ('fluency','流畅','流畅','n. 流畅/雄辩')],
   note='fluent 是"流利的"（形容词，be fluent in English），fluency 是"流畅"（名词）；-t/-cy 形名对应。',
   tip='flu**ent** 形容词；flu**ency** 名词。',
   egs=['She is **fluent** in French.','He speaks with great **fluency**.']),
 dict(type='形', src=SRC, rows=[
   ('flourish','繁荣','繁荣','vi. 繁荣/茂盛; vt. 挥舞'),
   ('nourish','滋养','滋养','vt. 滋养/怀有')],
   note='flourish 是"繁荣/挥舞"（flour 花→花开→繁荣），nourish 是"滋养"（nour 养）；一个旺一个养。',
   tip='**flour**ish 花→繁荣；**nour**ish 养→滋养。',
   egs=['The business began to **flourish**.','Rain **nourishes** the crops.']),
 dict(type='形+音', src=SRC, rows=[
   ('disturb','扰乱','扰乱','vt. 扰乱/使不安'),
   ('distort','扭曲','歪曲','vt. 扭曲/歪曲')],
   note='disturb 是"打扰/扰乱"（disturb the peace 扰乱治安），distort 是"歪曲"（distort the facts 歪曲事实）；一个扰一个曲。',
   tip='dist**urb** 搅→扰乱；dist**ort** 扭→歪曲。',
   egs=['Do not **disturb** the sleeping baby.','The media **distorted** his words.']),
 dict(type='形', src=SRC, rows=[
   ('fragment','碎片','碎片','n. 碎片/片段'),
   ('fragrant','芬香的','芬芳','a. 芬芳的/馥郁的')],
   note='fragment 是"碎片"（frag- 破，fragments of glass 玻璃碎片），fragrant 是"芬芳的"（fragr- 香）；一个碎一个香。',
   tip='frag**ment** 破→碎片；frag**rant** 香→芬芳。',
   egs=['A **fragment** of the vase remained.','The garden is **fragrant** in May.']),
 dict(type='形', src=SRC, rows=[
   ('induce','引诱','引诱','vt. 引诱/招致'),
   ('indulge','纵情于','沉溺','vt.vi. 纵情/沉溺')],
   note='induce 是"引诱/导致"（induce sb to do 诱使），indulge 是"沉溺/迁就"（indulge in 沉溺于）；一个诱一个溺。',
   tip='ind**uce** 引→引诱；ind**ulge** 溺→纵情。',
   egs=['Ads **induce** people to buy.','Do not **indulge** in too much sugar.']),
 dict(type='形', src=SRC, rows=[
   ('courageous','勇敢的','勇敢','a. 勇敢的/有胆量的'),
   ('courteous','彬彬有礼','谦恭','a. 彬彬有礼的')],
   note='courageous 是"勇敢的"（courage 勇气），courteous 是"谦恭有礼的"（courtesy 礼貌）；-age-/-esy- 之别，一勇一礼。',
   tip='cour**age**ous 勇→勇敢；cour**tesy**→courteous 礼→谦恭。',
   egs=['The **courageous** firefighter ran in.','He was **courteous** to every guest.']),
 dict(type='形+音', src=SRC, rows=[
   ('admirable','可钦佩的','可钦佩','a. 可钦佩的/极好的'),
   ('advisable','适当的','明智','a. 适当的/明智的')],
   note='admirable 是"可钦佩的"（admire 钦佩），advisable 是"明智的/可取的"（advise 建议→It is advisable to do 做…是明智的）；一褒人一评事。',
   tip='admir**able** 佩→可钦佩；advis**able** 议→明智。',
   egs=['Her **admirable** effort paid off.','It is **advisable** to wear a helmet.']),
 dict(type='形', src=SRC, rows=[
   ('compose','组成','组成','vt. 组成/作曲; vi. 创作'),
   ('compute','计算','计算','v. 计算/估算')],
   note='compose 是"组成/作曲"（com- 一起+pose 放→放到一起），compute 是"计算"（com-+pute 算→估算）；一个组一个算。',
   tip='com**pose** 放一起→组成；com**pute** 算→计算。',
   egs=['Water is **composed** of H and O.','The software can **compute** totals fast.']),
 dict(type='形', src=SRC, rows=[
   ('inherit','继承','继承','vt. 继承/遗传'),
   ('inhibit','禁止','抑制','vt. 禁止/抑制')],
   note='inherit 是"继承"（in-+herit 继承人→接过来），inhibit 是"抑制/禁止"（in-+hibit 拿住→摁住）；一个接一个摁。',
   tip='in**her**it 继承；in**hib**it 抑制（hold 拿住）。',
   egs=['She will **inherit** the farm.','Fear can **inhibit** learning.']),
 dict(type='形', src=SRC, rows=[
   ('admiration','赞赏','赞赏','n. 赞赏/钦佩'),
   ('aspiration','热望','志向','n. 热望/志向')],
   note='admiration 是"钦佩"（admire 欣赏），aspiration 是"志向/渴望"（aspire 向往）；一赏一向。',
   tip='admir**ation** 赏→钦佩；aspir**ation** 气→志向。',
   egs=['I have great **admiration** for her.','He has high **aspirations**.']),
 dict(type='形', src=SRC, rows=[
   ('browse','浏览','浏览','v. 浏览/吃草'),
   ('blouse','宽松的上衣','女衬衫','n. 宽松的上衣')],
   note='browse 是"浏览"（动词，browse the web 上网浏览），blouse 是"女衬衫"（名词）；一个动词一个衣裳。',
   tip='brow**se** 浏览；blou**se** 衬衫。',
   egs=['I like to **browse** bookshops.','She wore a white **blouse**.']),
 dict(type='形', src=SRC, rows=[
   ('weaver','织布者','织工','n. 织布者/织工'),
   ('weave','编织','编织','n. 编法; vt. 编织/组合')],
   note='weaver 是"织工"（人），weave 是"编织"（动作，weave a basket 编篮子）；-er 人后缀。',
   tip='weav**er** 人→织工；weav**e** 动作→编织。',
   egs=['The **weaver** works at a loom.','They **weave** cloth by hand.']),
 dict(type='形', src=SRC, rows=[
   ('outgoing','外出','外向','n. 外出; a. 喜欢外出的/即将离职的'),
   ('outing','郊游','郊游','n. 郊游/远足')],
   note='outgoing 是"外向的/即将离职的"（形容词，an outgoing personality 外向性格），outing 是"郊游"（名词，a family outing）；一形一名。',
   tip='out**going** 出去的→外向；out**ing** 出去一趟→郊游。',
   egs=['She is warm and **outgoing**.','We went on an **outing** to the lake.']),
 dict(type='形', src=SRC, rows=[
   ('meadow','草地','草地','n. 草地/牧场'),
   ('endow','捐赠','捐赠','vt. 捐赠/赋予')],
   note='meadow 是"草地"（名词），endow 是"捐赠/赋予"（动词，endow a school with funds 给学校捐资）；一个草一个钱。',
   tip='mea**dow** 草→草地；en**dow** 给→捐赠。',
   egs=['Cows grazed in the **meadow**.','They **endow** a scholarship each year.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
