# -*- coding: utf-8 -*-
"""易混词 batch15（自挖候选 5）：24 组形近/词族对，来自 _mine_form_cf.py 候选池。
中文取自词库；来源：机筛候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b15.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'

G = [
 dict(type='形+音', src=SRC, rows=[
   ('tentative','试验性的','试验','n. 试验; a. 试验性的/暂时的'),
   ('attentive','注意的','注意','a. 注意的/留心的')],
   note='tentative 是"试探性的/暂定的"（tent 试→试着来），attentive 是"专心的/周到的"（attend 注意→留心）；一个试探一个留心。',
   tip='tent**ative** 试→试探性；att**entive** 注意→专心。',
   egs=['We made a **tentative** plan.','Be **attentive** in class.']),
 dict(type='形', src=SRC, rows=[
   ('educate','教育','教育','vt. 教育/培养'),
   ('educator','教育家','教育家','n. 教育家')],
   note='educate 是"教育"（动词），educator 是"教育工作者"（名词，人）；-or 人后缀。',
   tip='educ**ate** 动作→教育；educ**ator** 人→教育家。',
   egs=['Schools **educate** the young.','She is a well-known **educator**.']),
 dict(type='形', src=SRC, rows=[
   ('translate','翻译','翻译','vt. 翻译/转化'),
   ('translator','翻译者','翻译者','n. 翻译者')],
   note='translate 是"翻译"（动词），translator 是"翻译者/译者"（名词，人）；-or 人后缀。',
   tip='trans**late** 动作→翻译；trans**lator** 人→译者。',
   egs=['Can you **translate** this sentence?','The **translator** kept the tone.']),
 dict(type='形+音', src=SRC, rows=[
   ('telegraph','电报','电报','n. 电报/电报机; vi. 打电报'),
   ('telegram','电报','电报','n. 电报/一封电报')],
   note='telegraph 是"电报机/电报（系统）"（-graph 写→远距离写的设备），telegram 是"一封电报"（-gram 写出来的东西）；一个设备一封电文。',
   tip='tele**graph** 机→电报机；tele**gram** 文→电报。',
   egs=['The **telegraph** changed news reporting.','He sent a short **telegram**.']),
 dict(type='形', src=SRC, rows=[
   ('evaluate','评估','评估','vt. 评估/评价'),
   ('evacuate','疏散','疏散','v. 疏散/撤出')],
   note='evaluate 是"评估"（value 价值→估价），evacuate 是"疏散"（vacu 空→清空）；一个估价一个清空。',
   tip='e**valu**ate 价值→评估；e**vacu**ate 空→疏散。',
   egs=['We must **evaluate** the risks.','The town was **evacuated** before the storm.']),
 dict(type='形', src=SRC, rows=[
   ('aluminum','铝','铝','n. 铝'),
   ('aluminium','铝','铝','n. 铝')],
   note='aluminum/aluminium 是一对英美拼写，都指"铝"；美式少一个 i。',
   tip='美式 aluminum，英式 aluminium。',
   egs=['The can is made of **aluminum**.','**Aluminium** foil covers the dish.']),
 dict(type='形+音', src=SRC, rows=[
   ('savage','野蛮的','野蛮','a. 野蛮的/残酷的'),
   ('sausage','香肠','香肠','n. 香肠/腊肠')],
   note='savage 是"野蛮的/凶残的"（形容词），sausage 是"香肠"（名词）；一个凶一个吃。',
   tip='sav**age** 野→野蛮；saus**age** 肠→香肠。',
   egs=['The attack was utterly **savage**.','I had eggs and **sausage**.']),
 dict(type='形', src=SRC, rows=[
   ('majesty','威严','威严','n. 威严/王权'),
   ('modesty','谦逊','谦逊','n. 谦逊/质朴')],
   note='majesty 是"威严/陛下"（maj- 大→大气），modesty 是"谦逊"（mod- 有度→不张扬）；一个大一个敛。',
   tip='**maj**esty 大→威严；**mod**esty 度→谦逊。',
   egs=['The **majesty** of the mountains impressed us.','She accepted the prize with **modesty**.']),
 dict(type='形+音', src=SRC, rows=[
   ('elaborate','精细的','精细','a. 详尽的; vt. 详细地说明'),
   ('evaporate','蒸发','蒸发','vi. 蒸发/消失')],
   note='elaborate 是"精心制作的/详细阐述"（labor 劳作→下功夫），evaporate 是"蒸发"（vapor 汽→变汽消失）；一个细做一个汽化。',
   tip='e**labor**ate 工→精细；e**vapor**ate 汽→蒸发。',
   egs=['He gave an **elaborate** explanation.','Water will **evaporate** in the sun.']),
 dict(type='形', src=SRC, rows=[
   ('quantity','量','量','n. 量/数量'),
   ('quantify','定量','定量','vt. 定量/用数量表示')],
   note='quantity 是"数量"（名词），quantify 是"量化"（动词，quantify the results 量化结果）；-ty 名，-fy 动（使…化）。',
   tip='quan**tity** 名词→数量；quan**tify** 动词→量化。',
   egs=['Buy vegetables in small **quantity**.','It is hard to **quantify** happiness.']),
 dict(type='形', src=SRC, rows=[
   ('optical','视觉的','视觉','a. 视觉的/光学的'),
   ('optimal','最佳的','最佳','a. 最佳的/最理想的'),
   ('optional','可选择的','选择','a. 可选择的')],
   note='三个都以 opt- 开头：optical 是"光学的/视觉的"（opt- 眼），optimal 是"最佳的"（optim- 最好），optional 是"可选的"（option 选择）；一眼一佳一选。',
   tip='**opt**ical 眼→视觉；**optim**al 好→最佳；**option**al 选→可选。',
   egs=['An **optical** illusion fooled us.','Find the **optimal** solution.','The course is **optional**.']),
 dict(type='形+音', src=SRC, rows=[
   ('comparable','可比较的','比较','a. 可比较的/比得上的'),
   ('compatible','能共处的','共处','a. 能共处的/适合的')],
   note='comparable 是"可比较的"（compare 比→能比），compatible 是"相容的/合得来的"（compat 相容→能共处）；一个比一个容。',
   tip='com**par**able 比→可比较；com**pat**ible 容→相容。',
   egs=['The two cars are **comparable**.','They are **compatible** roommates.']),
 dict(type='形', src=SRC, rows=[
   ('mathematics','数学','数学','n. 数学'),
   ('mathematical','数学的','数学','a. 数学的/精确的')],
   note='mathematics 是"数学"（名词，学科），mathematical 是"数学的"（形容词，a mathematical model 数学模型）；-s 学科，-al 形容词。',
   tip='mathematic**s** 学科→数学；mathematic**al** 形容词→数学的。',
   egs=['She teaches **mathematics**.','Use a **mathematical** formula.']),
 dict(type='形', src=SRC, rows=[
   ('convenient','方便的','方便','a. 方便的/合宜的'),
   ('convenience','方便','方便','n. 方便/便利的事物')],
   note='convenient 是"方便的"（形容词），convenience 是"便利/方便"（名词，at your convenience 方便时）；-t/-ce 形名对应。',
   tip='conveni**ent** 形容词；conveni**ence** 名词。',
   egs=['Is Tuesday **convenient** for you?','Please reply at your **convenience**.']),
 dict(type='形', src=SRC, rows=[
   ('infinite','无限的','无限','n. 无限; a. 无穷的/极大的'),
   ('infinity','无限大','无限大','n. 无限大/无限')],
   note='infinite 是"无限的"（形容词，infinite patience 无限的耐心），infinity 是"无穷大"（名词，数学符号 ∞）；-e 形，-y 名。',
   tip='infin**ite** 形容词→无限的；infin**ity** 名词→无穷大。',
   egs=['The universe seems **infinite**.','Stretch the line to **infinity**.']),
 dict(type='形', src=SRC, rows=[
   ('magnetic','有磁性的','磁性','a. 有磁性的/有吸引力的'),
   ('magnetism','磁性','磁性','n. 磁性/吸引力')],
   note='magnetic 是"有磁性的/有吸引力的"（形容词），magnetism 是"磁性/磁学"（名词）；-ic 形，-ism 名。',
   tip='magnet**ic** 形容词；magnet**ism** 名词。',
   egs=['The **magnetic** field is strong.','Iron loses its **magnetism** when heated.']),
 dict(type='形+音', src=SRC, rows=[
   ('mechanism','机械','机械','n. 机械/机构/机理'),
   ('mechanics','机械学','机械学','n. 机械学/力学')],
   note='mechanism 是"机械装置/机制"（可数名词，a defense mechanism 防御机制），mechanics 是"机械学/力学"（学科名词）；一个装置一门学。',
   tip='mechan**ism** 装置→机制；mechan**ics** 学科→机械学。',
   egs=['The clock has a tiny **mechanism**.','He studies **mechanics** at college.']),
 dict(type='形', src=SRC, rows=[
   ('specialist','专家','专家','n. 专家/专门医师'),
   ('socialist','社会主义者','社会主义者','n. 社会主义者')],
   note='specialist 是"专家"（special 专门+ist 人），socialist 是"社会主义者"（social 社会+ist 人）；-ial-/-ial- 中间差一个 c，专才与社会主义者。',
   tip='special**ist** 专→专家；social**ist** 社会→社会主义者。',
   egs=['See a heart **specialist**.','He joined the **socialist** party.']),
 dict(type='形', src=SRC, rows=[
   ('publicly','公然地','公开','adv. 公然地/以公众名义'),
   ('publicity','名声','宣传','n. 名声/宣传')],
   note='publicly 是"公开地"（副词，publicly apologize 公开道歉），publicity 是"宣传/公众关注"（名词，gain publicity 获得关注）；-ly 副，-ity 名。',
   tip='publi**cly** 副词→公开；publi**city** 名词→宣传。',
   egs=['He **publicly** admitted the error.','The film gained wide **publicity**.']),
 dict(type='形', src=SRC, rows=[
   ('similarly','相像地','相像','adv. 相像地/类似于'),
   ('similarity','类似','类似','n. 类似/类似处')],
   note='similarly 是"同样地"（副词），similarity 是"相似之处"（名词）；-ly 副，-ity 名。',
   tip='simil**arly** 副词；simil**arity** 名词。',
   egs=['**Similarly**, other cities followed.','There is a clear **similarity**.']),
 dict(type='形', src=SRC, rows=[
   ('stability','安定','安定','n. 安定/稳定性'),
   ('stabilize','使安定','安定','vt. 使安定/使稳固; vi. 稳定')],
   note='stability 是"稳定性"（名词，political stability 政治稳定），stabilize 是"使稳定"（动词，stabilize prices 稳定物价）；-ity 名，-ize 动。',
   tip='stabil**ity** 名词→稳定；stabil**ize** 动词→使稳定。',
   egs=['The country needs **stability**.','Doctors **stabilized** the patient.']),
 dict(type='形', src=SRC, rows=[
   ('athletic','运动的','运动','a. 运动的'),
   ('athlete','运动员','运动员','n. 运动员/运动选手')],
   note='athletic 是"运动的/体育的"（形容词，athletic shoes 运动鞋），athlete 是"运动员"（名词，人）；-ic 形，-e 人。',
   tip='athlet**ic** 形容词→运动的；athlet**e** 名词→运动员。',
   egs=['He has an **athletic** build.','Every **athlete** trained hard.']),
 dict(type='形', src=SRC, rows=[
   ('bankruptcy','破产','破产','n. 破产者'),
   ('bankrupt','破产的','破产','n. 破产者; a. 破产的')],
   note='bankruptcy 是"破产（状态/程序）"（名词，file for bankruptcy 申请破产），bankrupt 是"破产的"（形容词，go bankrupt 破产）；-cy 状态，形容词直接 bankrupt。',
   tip='bankrupt**cy** 状态→破产；bankrupt 形容词→破产的。',
   egs=['The company faced **bankruptcy**.','The firm went **bankrupt** last year.']),
 dict(type='形', src=SRC, rows=[
   ('molecular','分子的','分子','a. 分子的/由分子组成的'),
   ('molecule','分子','分子','n. 分子/些微')],
   note='molecular 是"分子的"（形容词，molecular structure 分子结构），molecule 是"分子"（名词）；-ar 形，-e 名。',
   tip='molecul**ar** 形容词→分子的；molecul**e** 名词→分子。',
   egs=['Water has a simple **molecular** structure.','A drop holds billions of **molecules**.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
