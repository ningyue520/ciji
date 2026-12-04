# -*- coding: utf-8 -*-
"""易混词 batch7（形近/音近专项 4）：30 组。中文取自词库；只增不删双闸同 b1。
用法: python _mk_cf_b7.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

G = [
 dict(type='形+音', rows=[
   ('painter','画家','画家','n. 画家/油漆匠'),
   ('printer','印刷工','印刷工','n. 印刷工/打印机')],
   note='painter 是"画家/油漆匠"（paint 画/漆），printer 是"印刷工/打印机"（print 印）。',
   tip='pai**n**ter 颜料→画家；pri**n**ter 印刷→印刷工。',
   egs=['The **painter** finished the portrait.','The **printer** is out of ink.']),
 dict(type='形', rows=[
   ('heroin','海洛因','海洛因','n. 海洛因（毒品）'),
   ('heroic','英勇的','英勇','a. 英勇的/英雄式的')],
   note='heroin 是"海洛因"（毒品，名词），heroic 是"英勇的"（形容词）；一词之差，一毒一褒。',
   tip='hero**in** 毒品别碰；hero**ic** 英雄气概→英勇。',
   egs=['**Heroin** addiction destroys lives.','The firefighter made a **heroic** rescue.']),
 dict(type='形+音', rows=[
   ('sculpture','雕刻','雕刻','n./vt. 雕刻/雕塑'),
   ('scripture','圣经','圣经','n. 圣经/经文')],
   note='sculpture 是"雕刻/雕塑"（造型艺术），scripture 是"圣经/经文"（宗教文献）。',
   tip='scul**pture** 刻→雕塑；scri**pture** 写下的→经文。',
   egs=['The museum displays ancient **sculpture**.','He quoted a line from **scripture**.']),
 dict(type='形', rows=[
   ('immunity','免疫','免疫','n. 免疫/免除'),
   ('impurity','杂质','杂质','n. 杂质/不纯')],
   note='immunity 是"免疫/免除"（医疗或法律），impurity 是"杂质"（不纯）；词义词性都不同。',
   tip='im**munity** 免→免疫；im**purity** 不纯→杂质。',
   egs=['The vaccine gives **immunity** for years.','Filter out the **impurities**.']),
 dict(type='形', rows=[
   ('foolish','愚蠢的','愚蠢','a. 愚蠢的/傻的'),
   ('abolish','废止','废止','vt. 废止/革除')],
   note='foolish 是"愚蠢的"（形容词，说人傻），abolish 是"废止/废除"（动词，废除制度）。',
   tip='fool**ish** 傻→愚蠢；ab**olish** 连根拔→废止。',
   egs=['It was **foolish** to lie.','Slavery was **abolished** long ago.']),
 dict(type='形+音', rows=[
   ('plague','瘟疫','瘟疫','n./vt. 瘟疫/折磨'),
   ('vague','含糊的','含糊','a. 含糊的/不清楚的')],
   note='plague 是"瘟疫/灾祸"（名/动），vague 是"含糊的"（形容词）；词义词性都不同。',
   tip='pl**ague** 疫→瘟疫；v**ague** 飘忽→含糊。',
   egs=['The **plague** killed thousands.','He gave a **vague** answer.']),
 dict(type='形+音', rows=[
   ('maturity','成熟','成熟','n. 成熟/到期'),
   ('maternity','母性','母性','n. 母性/怀孕')],
   note='maturity 是"成熟/到期"（泛指成长），maternity 是"母性/怀孕"（专指母亲身份）。',
   tip='mat**urity** 长成→成熟；mater**nity** 母亲→母性。',
   egs=['He shows great **maturity** for his age.','She bought **maternity** clothes.']),
 dict(type='形', rows=[
   ('autonomy','自治','自治','n. 自治/自治权'),
   ('astronomy','天文学','天文学','n. 天文学')],
   note='autonomy 是"自治/自主"（政治），astronomy 是"天文学"（学科）；词义词性都不同。',
   tip='auto**nomy** 自己法→自治；astro**nomy** 星→天文学。',
   egs=['The region gained **autonomy**.','**Astronomy** studies the stars.']),
 dict(type='形+音', rows=[
   ('carriage','马车','马车','n. 马车/客车厢'),
   ('cartridge','弹药筒','弹药筒','n. 弹药筒/墨盒')],
   note='carriage 是"马车/车厢"（交通工具），cartridge 是"弹药筒/墨盒"（消耗部件）；词义词性都不同。',
   tip='carr**iage** 载→马车；cartr**idge** 弹药/墨盒。',
   egs=['The **carriage** rolled away.','Replace the ink **cartridge**.']),
 dict(type='形', rows=[
   ('obscure','模糊的','模糊','a. 模糊的/晦涩的'),
   ('obscene','淫秽的','淫秽','a. 淫秽的/猥亵的')],
   note='obscure 是"模糊的/晦涩的"（中性，指难懂），obscene 是"淫秽的"（贬义，指内容下流）。',
   tip='ob**scure** 遮住→模糊；ob**scene** 场景肮脏→淫秽。',
   egs=['The poem is too **obscure** for me.','The call was **obscene** and rude.']),
 dict(type='形', rows=[
   ('proposition','建议','建议','n. 建议/命题'),
   ('preposition','前置词','前置词','n. 介词/前置词')],
   note='proposition 是"建议/命题"（名词），preposition 是"介词"（语法术语）；词义词性都不同。',
   tip='pro**position** 提出→建议；pre**position** 前置→介词。',
   egs=['That is an attractive **proposition**.','"In" is a **preposition**.']),
 dict(type='形+音', rows=[
   ('splash','飞溅','飞溅','n./v. 飞溅/泼'),
   ('squash','挤压','挤压','n./vt. 挤压/压扁')],
   note='splash 是"飞溅/泼"（液体四溅），squash 是"挤压/压扁"（用力压）；词义词性都不同。',
   tip='spl**ash** 水花四溅；squ**ash** 压扁→挤压。',
   egs=['The kids **splash** in the pool.','Do not **squash** the box.']),
 dict(type='形+音', rows=[
   ('discourse','谈话','谈话','n./vi. 谈话/演讲'),
   ('discourage','使气馁','使气馁','vt. 使气馁/阻碍')],
   note='discourse 是"谈话/演讲"（名词），discourage 是"使气馁"（动词）；词义词性都不同。',
   tip='dis**course** 谈→谈话；dis**courage** 无勇气→气馁。',
   egs=['He gave a long **discourse** on art.','Do not let failure **discourage** you.']),
 dict(type='形', rows=[
   ('electron','电子','电子','n. 电子'),
   ('electrode','电极','电极','n. 电极')],
   note='electron 是"电子"（粒子），electrode 是"电极"（器件）；词义词性都不同。',
   tip='elec**tron** 微粒→电子；elec**trode** 通路→电极。',
   egs=['**Electrons** orbit the nucleus.','Clean the **electrode** before welding.']),
 dict(type='形+音', rows=[
   ('reckless','鲁莽的','鲁莽','a. 鲁莽的/不顾后果的'),
   ('restless','不安静的','不安静','a. 不安静的/焦躁的')],
   note='reckless 是"鲁莽的"（不顾危险），restless 是"不安静的/焦躁的"（静不下来）；词义相反方向。',
   tip='reck**less** 不顾→鲁莽；rest**less** 无休息→焦躁。',
   egs=['**Reckless** driving caused the crash.','The child grew **restless** in the seat.']),
 dict(type='形', rows=[
   ('submarine','潜水艇','潜水艇','n. 潜水艇'),
   ('summarize','概述','概述','v. 概述/总结')],
   note='submarine 是"潜水艇"（名词），summarize 是"概述/总结"（动词）；词义词性都不同。',
   tip='sub**marine** 海下→潜水艇；sum**marize** 要点→概述。',
   egs=['The **submarine** surfaced quietly.','Let me **summarize** the findings.']),
 dict(type='形', rows=[
   ('extraction','抽出','抽出','n. 抽出/取出'),
   ('extinction','消失','消失','n. 消失/灭绝')],
   note='extraction 是"抽出/取出"（取出来），extinction 是"灭绝/消失"（彻底没了）；词义词性都不同。',
   tip='ex**traction** 拉出→抽出；ex**tinction** 灭→消失。',
   egs=['The **extraction** of the tooth took minutes.','Dinosaurs faced **extinction**.']),
 dict(type='形+音', rows=[
   ('harmless','无害处的','无害处','a. 无害的/无恶意的'),
   ('harness','马具','马具','n./vt. 马具/利用')],
   note='harmless 是"无害的"（形容词），harness 是"马具/利用"（名/动）；词义词性都不同。',
   tip='harm**less** 无害处；harn**ess** 套上→马具。',
   egs=['The snake is **harmless**.','They **harness** the river for power.']),
 dict(type='形+音', rows=[
   ('spokesman','发言人','发言人','n. 发言人'),
   ('sportsman','运动员','运动员','n. 运动员')],
   note='spokesman 是"发言人"（代言者），sportsman 是"运动员"；词义词性都不同。',
   tip='spoke**sman** 嘴→发言人；sport**sman** 运动→运动员。',
   egs=['A **spokesman** denied the report.','He is a true **sportsman**.']),
 dict(type='序', rows=[
   ('turnover','翻倒','翻倒','n. 翻倒/营业额/周转'),
   ('overturn','倾覆','倾覆','n./vt. 推翻/翻倒')],
   note='turnover 是"翻倒/营业额/人员流动"（名词），overturn 是"推翻/倾覆"（动词）；字母顺序也相近。',
   tip='turn**over** 转过来→翻倒；over**turn** 翻→倾覆。',
   egs=['Annual **turnover** rose sharply.','The truck nearly **overturned**.']),
 dict(type='形', rows=[
   ('insufficient','不够的','不够','a. 不够的/不充足的'),
   ('inefficient','无效率的','无效率','a. 无效率的/无能的')],
   note='insufficient 是"不够的"（数量不足），inefficient 是"无效率的"（效率低）；in- 前缀相同。',
   tip='in**sufficient** 不足→不够；in**efficient** 无效→无效率。',
   egs=['There is **insufficient** evidence.','The old machine is **inefficient**.']),
 dict(type='形+音', rows=[
   ('jelly','果冻','果冻','n. 果冻/胶状物'),
   ('jolly','愉快的','愉快','a. 愉快的/高兴的')],
   note='jelly 是"果冻"（名词），jolly 是"愉快的"（形容词）；词义词性都不同。',
   tip='j**elly** 胶→果冻；j**olly** 欢→愉快。',
   egs=['The kids ate strawberry **jelly**.','He was in a **jolly** mood.']),
 dict(type='形', rows=[
   ('geology','地质学','地质学','n. 地质学'),
   ('ecology','生态学','生态学','n. 生态学')],
   note='geology 是"地质学"（研究地球），ecology 是"生态学"（研究生物与环境）；词义词性都不同。',
   tip='geo**logy** 地→地质学；eco**logy** 生态→生态学。',
   egs=['She studies **geology** at college.','**Ecology** concerns all of us.']),
 dict(type='形', rows=[
   ('conception','观念','观念','n. 观念/概念'),
   ('contention','争论','争论','n. 争论/论点')],
   note='conception 是"观念/概念"（构思），contention 是"争论/论点"（争议）；词义词性都不同。',
   tip='con**ception** 构想→观念；con**tention** 争→争论。',
   egs=['The whole **conception** is flawed.','His **contention** was rejected.']),
 dict(type='形+音', rows=[
   ('gallon','加仑','加仑','n. 加仑（容量单位）'),
   ('gallop','疾驰','疾驰','n./vi. 疾驰/飞奔')],
   note='gallon 是"加仑"（容量单位，名词），gallop 是"疾驰"（飞奔，动词）；词义词性都不同。',
   tip='ga**llon** 量→加仑；ga**llop** 跑→疾驰。',
   egs=['The tank holds ten **gallons**.','The horse **galloped** away.']),
 dict(type='形+音', rows=[
   ('violate','违犯','违犯','vt. 违犯/侵犯'),
   ('vibrate','振动','振动','vi./vt. 振动/颤动')],
   note='violate 是"违犯/侵犯"（违规），vibrate 是"振动/颤动"（物理运动）；词义词性都不同。',
   tip='vi**olate** 犯→违犯；vi**brate** 抖→振动。',
   egs=['Do not **violate** the rules.','The phone began to **vibrate**.']),
 dict(type='形', rows=[
   ('devotion','热爱','热爱','n. 热爱/投入'),
   ('deviation','背离','背离','n. 背离/偏离')],
   note='devotion 是"热爱/投入"（褒义），deviation 是"背离/偏离"（偏离常规）；词义词性都不同。',
   tip='de**votion** 献身→热爱；de**viation** 偏→背离。',
   egs=['Her **devotion** to teaching is admirable.','Any **deviation** from the plan is risky.']),
 dict(type='形+音', rows=[
   ('patriot','爱国者','爱国者','n. 爱国者'),
   ('patron','赞助人','赞助人','n. 赞助人/顾客')],
   note='patriot 是"爱国者"（爱国者），patron 是"赞助人/老顾客"（出钱或光顾的人）。',
   tip='patri**ot** 国→爱国者；patr**on** 庇护→赞助人。',
   egs=['He is a true **patriot**.','The library thanks its **patrons**.']),
 dict(type='形+音', rows=[
   ('rumor','谣言','谣言','n. 谣言/传闻'),
   ('razor','剃刀','剃刀','n. 剃刀')],
   note='rumor 是"谣言"（名词），razor 是"剃刀"（名词）；读音相近，词义无关。',
   tip='ru**mor** 传→谣言；ra**zor** 刮→剃刀。',
   egs=['A **rumor** spread online.','He cut himself with the **razor**.']),
 dict(type='形+音', rows=[
   ('marginal','边缘的','边缘','a. 边缘的/最低限度的'),
   ('marital','婚姻的','婚姻','a. 婚姻的/夫妇间的')],
   note='marginal 是"边缘的/微不足道的"（margin 边缘），marital 是"婚姻的"（marriage 婚姻）。',
   tip='marg**inal** 边→边缘的；mar**ital** 婚→婚姻的。',
   egs=['The gain was only **marginal**.','They sought **marital** counseling.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
