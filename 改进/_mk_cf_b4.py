# -*- coding: utf-8 -*-
"""易混词 batch4（形近/音近专项）：25 组"长得像"的真易混组。
- 中文取自词库（按 key 校验）；只增不删双闸同 b1
- 用法: python _mk_cf_b4.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

G = [
 dict(type='形', rows=[
   ('international','国际的','国际','a. 国际的（nation→nations 国家之间）'),
   ('intentional','故意的','故意','a. 故意的（intention 意图）')],
   note='只差一个字母：international 是"国际的"，intentional 是"故意的"。',
   tip='inter**nation**al 国家之间→国际的；int**ention**al 带着意图→故意的。',
   egs=['It was an **international** effort.','He made an **intentional** mistake.']),
 dict(type='形', rows=[
   ('image','影像','影像','n. 影像/形象/图像'),
   ('imagine','想像','想像','vt. 想像/设想（动词）')],
   note='image 是"影像/形象"（名词），imagine 是"想像/设想"（动词）。',
   tip='im**age** 收尾 e 是名词；im**agin**e 里有 in→在心里"想"。',
   egs=['The **image** on the screen is clear.','**Imagine** a world without war.']),
 dict(type='形', rows=[
   ('contract','合约','合约','n. 合约/契约'),
   ('contrast','差别','差别','n. 差别/对比'),
   ('contrary','相反的','相反','a. 相反的/对立的')],
   note='contract 是"合约"，contrast 是"对比/差别"，contrary 是"相反的"；三词同为 con- 前缀。',
   tip='con**tract** 互相拉住→订契约；con**trast** 对着摆→显差别；con**trary** 相对→相反。',
   egs=['They signed the **contract** yesterday.','In **contrast**, prices fell.','**Contrary** to expectations, he agreed.']),
 dict(type='形+音', rows=[
   ('finding','发现','发现','n. 发现/调查结果（find 的名词）'),
   ('funding','资金','资金','n. 资金/拨款（fund 资助）')],
   note='finding 是"发现/调查结果"，funding 是"资金/拨款"；一个来自 find，一个来自 fund。',
   tip='f**ind**ing 找到→发现；f**und**ing 出钱→资金。',
   egs=['The report lists its key **findings**.','The project lacks **funding**.']),
 dict(type='形+音', rows=[
   ('rural','乡下的','乡下','a. 乡下的/乡村的'),
   ('royal','王室','王室','n./a. 王室/皇家的')],
   note='rural 是"乡下的"（乡村），royal 是"王室的"（皇家）；词义词性都不同。',
   tip='r**ur**al 乡村绕来绕去；r**oy**al 王室气派。',
   egs=['She grew up in a **rural** area.','The **royal** family attended the event.']),
 dict(type='形', rows=[
   ('external','外部','外部','a./n. 外部的/外部'),
   ('eternal','永恒的','永恒','a. 永恒的/永远的')],
   note='external 是"外部的"（空间在外面），eternal 是"永恒的"（时间没有尽头）。',
   tip='ex**tern**al 出到外面→外部；et**ern**al 恒远→永恒。',
   egs=['Don\'t be swayed by **external** pressure.','Nothing is **eternal** except change.']),
 dict(type='形+音', rows=[
   ('clinical','临床的','临床','a. 临床的/门诊的'),
   ('cynical','愤世嫉俗的','愤世嫉俗','a. 愤世嫉俗的/冷嘲的')],
   note='clinical 是"临床的"（医学、冷静客观），cynical 是"愤世嫉俗的"（不相信人的善意，贬义）。',
   tip='cli**nic**al 来自 clinic 诊所→临床；**cyn**ical 犬儒学派→愤世嫉俗。',
   egs=['The drug passed **clinical** trials.','He gave a **cynical** laugh.']),
 dict(type='形+音', rows=[
   ('healthy','健康的','健康','a. 健康的'),
   ('wealthy','富有的','富有','a. 富有的/丰裕的')],
   note='healthy 是"健康的"（health），wealthy 是"富有的"（wealth 财富）。',
   tip='**h**ealthy→health 健康；**w**ealthy→wealth 财富。',
   egs=['A **healthy** diet includes vegetables.','The **wealthy** investor donated a library.']),
 dict(type='形+音', rows=[
   ('shooting','发射','发射','n. 发射/射击（shoot）'),
   ('shopping','买东西','买东西','n. 购物（shop）')],
   note='shooting 是"射击/发射"，shopping 是"购物"；一个来自 shoot，一个来自 shop。',
   tip='sh**oot**ing 开枪；sh**opp**ing 逛店。',
   egs='**placeholder**'),
 dict(type='形', rows=[
   ('conference','会议','会议','n. 会议'),
   ('confidence','信心','信心','n. 信心/信任')],
   note='conference 是"会议"（confer 商议），confidence 是"信心"（confide 信任）；con- 前缀相同，后半不同。',
   tip='confe**rence** 聚众商议→会议；confi**dence** 信→信心。',
   egs=['She spoke at the press **conference**.','He answered with **confidence**.']),
 dict(type='形+音', rows=[
   ('professor','教授','教授','n. 教授（人）'),
   ('profession','职业','职业','n. 职业/行业')],
   note='professor 是"教授"（人），profession 是"职业"（行业）；都来自 profess。',
   tip='prof**essor** 人→教授；prof**ession** 业→职业。',
   egs=['The **professor** published a new book.','Teaching is a noble **profession**.']),
 dict(type='形+音', rows=[
   ('customer','消费者','消费者','n. 消费者/顾客（人）'),
   ('customs','海关','海关','n. 海关/关税（常用 -s）')],
   note='customer 是"顾客/消费者"（人），customs 是"海关/关税"；只差一个词尾 -s，词义全变。',
   tip='custom**er** 人→顾客；custom**s** 海关纳税。',
   egs=['Every **customer** was served with a smile.','We got stuck at **customs** for an hour.']),
 dict(type='形+音', rows=[
   ('faculty','才能','才能','n. 才能/（大学）系/全体教员'),
   ('facility','设备','设备','n. 设备/便利（常用复数 facilities）')],
   note='faculty 指"才能/系/全体教员"（人或能力），facility 指"设备/设施"（物）。',
   tip='fac**ulty** 才能、教员（偏人）；fac**ility** 设施（偏物）。',
   egs=['She joined the **faculty** last year.','The hotel has excellent **facilities**.']),
 dict(type='形+音', rows=[
   ('opinion','意见','意见','n. 意见/看法'),
   ('option','选择权','选择权','n. 选择权/选项')],
   note='opinion 是"意见/看法"，option 是"选择权/选项"。',
   tip='op**inion** 心里所想→意见；op**tion** 可选→选项。',
   egs=['In my **opinion**, we should wait.','You have three **options**.']),
 dict(type='形+音', rows=[
   ('previous','早先的','早先','a. 早先的/前面的'),
   ('precious','宝贵的','宝贵','a. 宝贵的/珍贵的')],
   note='previous 是"早先的"（时间在前），precious 是"宝贵的"（价值珍贵）。',
   tip='pre**vious** 走在前→先前；pre**cious** 珍贵→宝贵。',
   egs='**placeholder**'),
 dict(type='形+音', rows=[
   ('unless','除非','除非','conj. 除非（= if not）'),
   ('useless','无用的','无用','a. 无用的/无效的')],
   note='unless 是连词"除非"，useless 是"无用的"；外形相似，词性词义都不同。',
   tip='un**less** 少于条件→除非；use**less** 无→无用。',
   egs=['**Unless** it rains, we will go.','This broken pen is **useless**.']),
 dict(type='形+音', rows=[
   ('witness','证人','证人','n. 证人/目击者；vt. 目击'),
   ('waitress','女侍者','女侍者','n. 女侍者/女服务员')],
   note='witness 是"证人/目击"（wit 知），waitress 是"女侍者"（wait 侍候）。',
   tip='wi**tness** 知道内情→证人；wa**itress** 端茶送水→女侍者。',
   egs=['A **witness** described the crash.','The **waitress** took our order.']),
 dict(type='形+音', rows=[
   ('defeat','败北','败北','n./vt. 败北/击败'),
   ('decent','有分寸的','有分寸','a. 得体的/有分寸的')],
   note='defeat 是"击败/败北"，decent 是"得体的/有分寸的"；词义词性都不同。',
   tip='de**feat** 打败→败北；de**cent** 像样→得体。',
   egs='**placeholder**'),
 dict(type='形', rows=[
   ('approach','接近','接近','n./vt. 接近/方法'),
   ('reproach','责备','责备','n./vt. 责备/申斥')],
   note='approach 是"接近/方法"（ap- 向），reproach 是"责备"（re- 回，往回指责）。',
   tip='ap**proach** 走近→接近；re**proach** 往回指责→责备。',
   egs=['We need a new **approach**.','He **reproached** her for lying.']),
 dict(type='形+音', rows=[
   ('handle','柄','柄','n. 柄/把手；vt. 处理'),
   ('hardly','几乎不','几乎不','adv. 几乎不（否定副词）')],
   note='handle 是"柄/处理"（hand 手→用手操作），hardly 是"几乎不"——是否定副词，别误译成"努力地"。',
   tip='hand**le** 用手→处理；hard**ly** 艰难→几乎不。',
   egs=['Can you **handle** the pressure?','I have **hardly** any time left.']),
 dict(type='形+音', rows=[
   ('once','一次','一次','adv. 一次/曾经'),
   ('ounce','盎司','盎司','n. 盎司（重量单位）')],
   note='once 是"一次/曾经"，ounce 是"盎司"（重量单位，缩写 oz）。',
   tip='**once** 一次就够；**ounce** 称重用。',
   egs=['I have been there only **once**.','Add an **ounce** of sugar.']),
 dict(type='形', rows=[
   ('limited','有限的','有限','a. 有限的'),
   ('unlimited','无限的','无限','a. 无限的/不受限制的')],
   note='limited 是"有限的"，unlimited 是"无限的"；un- 否定前缀一加，意思相反。',
   tip='limited 有限；un**limited** 无→无限。',
   egs=['We have **limited** resources.','The plan offers **unlimited** access.']),
 dict(type='形', rows=[
   ('different','不同的','不同','a. 不同的'),
   ('difference','不同','不同','n. 差异/不同')],
   note='different 是"不同的"（形容词），difference 是"差异"（名词）；词尾 -t/-ce 决定词性。',
   tip='differe**nt** 形容词收 t；differe**nce** 名词收 ce。',
   egs=['Their views are quite **different**.','There is a big **difference**.']),
 dict(type='形+音', rows=[
   ('program','节目','节目','n. 节目/程序（美式拼写）'),
   ('programme','节目','节目','n. 节目/计划（英式拼写）')],
   note='同词异拼：program 是美式拼写（计算机程序尤常用），programme 是英式拼写（节目/计划）。',
   tip='美式 program 短；英式 programme 多一组 me。',
   egs=['The **program** crashed twice.','What is your favorite TV **programme**?']),
 dict(type='形', rows=[
   ('whatever','无论什么','无论什么','pron. 无论什么'),
   ('whenever','每当','每当','conj./adv. 每当/不论何时'),
   ('whoever','任何人','任何人','pron. 无论谁'),
   ('wherever','无论哪里','无论哪里','adv. 无论哪里')],
   note='四个 -ever 词：whatever 无论什么（物），whenever 每当（时间），whoever 无论谁（人），wherever 无论哪里（地点）。',
   tip='what→物、when→时、who→人、where→地，都加 -ever 表"无论"。',
   egs=['Take **whatever** you need.','Come **whenever** you like.','**Whoever** calls, do not answer.','**Wherever** you go, I will follow.']),
]

# ---- 补齐遗漏的例句（上面为省篇幅留了占位）----
_by_first = {}
for g in G:
    _by_first[g['rows'][0][0]] = g
_by_first['shooting']['egs'] = ['They went **shooting** at dawn.', 'I did some **shopping** online.']
_by_first['previous']['egs'] = ['Read the **previous** chapter first.', 'This old photo is **precious** to me.']
_by_first['defeat']['egs'] = ['Our team suffered a narrow **defeat**.', 'He is a **decent** man.']

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
