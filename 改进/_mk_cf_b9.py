# -*- coding: utf-8 -*-
"""易混词 batch9（外部来源专项 2）：30 组，词对来自 GitHub ysl2/momo-markmap。
中文取自词库；来源如实标注。只增不删双闸同 b1。
用法: python _mk_cf_b9.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

SRC = 'GitHub@ysl2/momo-markmap + AI整理'

G = [
 dict(type='形+音', src=SRC, rows=[
   ('conversion','转变','转变','n. 转变/转换'),
   ('convene','召集','召集','vt. 召集/集合')],
   note='conversion 是"转变/换算"（名词），convene 是"召集/集合"（动词）；词义词性都不同。',
   tip='con**version** 变→转变；con**vene** 来→召集。',
   egs=['The **conversion** took months.','The board will **convene** at nine.']),
 dict(type='形+音', src=SRC, rows=[
   ('convene','召集','召集','vt. 召集/集合'),
   ('convention','大会','大会','n. 大会/惯例')],
   note='convene 是"召集"（动词，动作），convention 是"大会/惯例"（名词，结果）。',
   tip='con**vene** 召集；con**vention** 会→大会。',
   egs=['They **convene** every spring.','The **convention** drew thousands.']),
 dict(type='形+音', src=SRC, rows=[
   ('convention','大会','大会','n. 大会/惯例'),
   ('conviction','坚信','坚信','n. 坚信/定罪')],
   note='convention 是"大会/惯例"，conviction 是"坚信/定罪"（deep conviction 坚定信念）；词义词性都不同。',
   tip='con**vention** 集会→大会；con**viction** 信→坚信。',
   egs=['It is a social **convention**.','She spoke with deep **conviction**.']),
 dict(type='形', src=SRC, rows=[
   ('empirical','经验主义的','经验主义','a. 经验主义的'),
   ('imperative','命令式的','命令式','a. 命令式的/势在必行的')],
   note='empirical 是"经验主义的"（基于观察），imperative 是"势在必行的/命令式的"（必须做）。',
   tip='em**pirical** 试→经验主义；im**perative** 命令→势在必行。',
   egs=['The claim lacks **empirical** support.','It is **imperative** that you leave now.']),
 dict(type='形+音', src=SRC, rows=[
   ('solitude','孤独','孤独','n. 孤独/独处'),
   ('solidarity','团结','团结','n. 团结/共同一致')],
   note='solitude 是"孤独"（一个人），solidarity 是"团结"（一群人）；一词之差，意境相反。',
   tip='sol**itude** 独→孤独；sol**idarity** 实心→团结。',
   egs=['He enjoys the **solitude** of the hills.','The strike showed worker **solidarity**.']),
 dict(type='形', src=SRC, rows=[
   ('procession','队伍','队伍','n. 队伍/列队行进'),
   ('recession','衰退','衰退','n. 衰退/后退')],
   note='procession 是"队伍/行列"（往前走），recession 是"衰退/后退"（往后退）；pro-/re- 方向相反。',
   tip='pro**cession** 向前→队伍；re**cession** 退→衰退。',
   egs=['A funeral **procession** passed by.','The country entered a **recession**.']),
 dict(type='形+音', src=SRC, rows=[
   ('fatigue','疲乏','疲乏','n. 疲乏/疲劳'),
   ('weary','疲倦的','疲倦','a. 疲倦的/厌倦的')],
   note='fatigue 是"疲乏"（名词，身体累），weary 是"疲倦的/厌倦的"（形容词，含心累）。',
   tip='fa**tigue** 累→疲乏；w**eary** 倦→疲倦的。',
   egs=['Driver **fatigue** causes crashes.','They grew **weary** of waiting.']),
 dict(type='形+音', src=SRC, rows=[
   ('mesh','网孔','网孔','n. 网孔/网状物；vt. 啮合'),
   ('smash','打碎','打碎','n./vt. 打碎/猛击')],
   note='mesh 是"网孔/啮合"（连起来），smash 是"打碎/猛击"（砸下去）；动作方向相反。',
   tip='m**esh** 网→网孔；sm**ash** 砸→打碎。',
   egs=['The gears **mesh** smoothly.','He **smashed** the window.']),
 dict(type='形+音', src=SRC, rows=[
   ('feeble','微弱的','微弱','a. 微弱的/衰弱的'),
   ('reckless','鲁莽的','鲁莽','a. 鲁莽的/不顾后果的')],
   note='feeble 是"微弱的"（没力气），reckless 是"鲁莽的"（太有胆、不顾后果）；一弱一莽。',
   tip='f**eeble** 虚弱→微弱的；reck**less** 不顾→鲁莽的。',
   egs=['A **feeble** cry came from the room.','**Reckless** spending ruined him.']),
 dict(type='形+音', src=SRC, rows=[
   ('plead','恳求','恳求','vi./vt. 恳求/辩护'),
   ('pledge','诺言','诺言','n./vt. 诺言/保证')],
   note='plead 是"恳求/辩护"（动词，plead for mercy 求情），pledge 是"诺言/保证"（名/动）。',
   tip='pl**ead** 求→恳求；pl**edge** 押→诺言。',
   egs=['He **pleaded** for another chance.','They made a **pledge** to help.']),
 dict(type='形+音', src=SRC, rows=[
   ('demography','人口统计学','人口统计','n. 人口统计学'),
   ('democracy','民主政治','民主','n. 民主/民主主义')],
   note='demography 是"人口统计学"（研究人口），democracy 是"民主政治"（制度）；demos=人民，但学科不同。',
   tip='demo**graphy** 画人口→人口统计；demo**cracy** 人民治→民主。',
   egs=['**Demography** tracks birth rates.','Voting is the heart of **democracy**.']),
 dict(type='形', src=SRC, rows=[
   ('contrive','图谋','图谋','v. 发明/图谋'),
   ('conspire','共谋','共谋','vi. 共谋/阴谋')],
   note='contrive 是"设计/图谋"（想办法做成），conspire 是"共谋/勾结"（一起搞阴谋）。',
   tip='con**trive** 造→图谋；con**spire** 同呼吸→共谋。',
   egs=['They **contrived** a clever plan.','Rivals **conspired** against him.']),
 dict(type='形', src=SRC, rows=[
   ('contrast','差别','差别','n./vt. 差别/对比'),
   ('conspicuous','显著的','显著','a. 显著的/显眼的')],
   note='contrast 是"对比/差别"，conspicuous 是"显眼的/引人注目的"（conspicuous consumption 炫富）。',
   tip='con**trast** 对→差别；con**spicuous** 看得到→显著的。',
   egs=['In **contrast**, costs fell.','He wore a **conspicuous** red hat.']),
 dict(type='形+音', src=SRC, rows=[
   ('ambitious','有野心的','有野心','a. 有雄心的/有野心的'),
   ('amplitude','幅度','幅度','n. 幅度/广阔')],
   note='ambitious 是"有雄心的"（说人），amplitude 是"幅度"（物理量）；词义词性都不同。',
   tip='am**bitious** 奔走→有野心；am**plitude** 宽→幅度。',
   egs=['An **ambitious** young lawyer.','The **amplitude** of the wave doubled.']),
 dict(type='形+音', src=SRC, rows=[
   ('exploration','探测','探测','n. 探险/探测'),
   ('explosion','爆炸','爆炸','n. 爆炸/激增')],
   note='exploration 是"探测/探险"（探明），explosion 是"爆炸/激增"（爆发）；词义词性都不同。',
   tip='explo**ration** 探→探测；explo**sion** 爆→爆炸。',
   egs=['Space **exploration** continues.','The gas **explosion** destroyed the block.']),
 dict(type='形+音', src=SRC, rows=[
   ('parade','游行','游行','n./v. 游行/炫耀'),
   ('paradise','天堂','天堂','n. 天堂/乐园')],
   note='parade 是"游行/炫耀"（热闹），paradise 是"天堂/乐园"（美好之地）；词义词性都不同。',
   tip='pa**rade** 展示→游行；para**dise** 园→天堂。',
   egs=['The **parade** filled the streets.','This island is a **paradise**.']),
 dict(type='形+音', src=SRC, rows=[
   ('paradigm','范例','范例','n. 范例/范式'),
   ('pedestrian','行人','行人','n. 行人/步行者')],
   note='paradigm 是"范例/范式"（抽象典范），pedestrian 是"行人"（具体的人）；词义词性都不同。',
   tip='para**digm** 样板→范例；ped**estrian** 脚→行人。',
   egs=['A new **paradigm** in teaching.','A **pedestrian** bridge crosses here.']),
 dict(type='形+音', src=SRC, rows=[
   ('regime','政权','政权','n. 政权/体制'),
   ('regiment','团','团','n. （军队）团；vt. 严格管制')],
   note='regime 是"政权/体制"（政治），regiment 是"（军队）团"（军事编制）；词义词性都不同。',
   tip='reg**ime** 治→政权；reg**iment** 军队→团。',
   egs=['The old **regime** collapsed.','A **regiment** of soldiers marched past.']),
 dict(type='形+音', src=SRC, rows=[
   ('domestic','家庭的','家庭','a. 家庭的/国内的'),
   ('dormant','静止的','静止','a. 睡眠状态的/静止的')],
   note='domestic 是"家庭的/国内的"（家里的），dormant 是"休眠的/静止的"（睡着的）；词义词性都不同。',
   tip='dom**estic** 家→家庭的；dorm**ant** 睡→静止的。',
   egs=['**Domestic** flights leave from T2.','The volcano lay **dormant** for years.']),
 dict(type='形+音', src=SRC, rows=[
   ('ambient','周围的','周围','a. 周围的'),
   ('auxiliary','辅助的','辅助','a. 辅助的/备用的')],
   note='ambient 是"周围的"（环境），auxiliary 是"辅助的/备用的"（备胎、助动词）；词义词性都不同。',
   tip='amb**ient** 绕→周围的；aux**iliary** 助→辅助的。',
   egs=['**Ambient** music played softly.','An **auxiliary** generator stood by.']),
 dict(type='形+音', src=SRC, rows=[
   ('pant','喘息','喘息','n./vi. 喘息/渴望'),
   ('pants','裤子','裤子','n. 裤子/长裤')],
   note='pant 是"喘息"（动词），pants 是"裤子"（名词，总用复数）；一词加 -s，词义词性全变。',
   tip='p**ant** 喘→喘息；p**ants** 两条腿→裤子。',
   egs=['The dog **panted** after the run.','These **pants** are too tight.']),
 dict(type='形', src=SRC, rows=[
   ('turmoil','骚动','骚动','n. 骚动/混乱'),
   ('turbulent','狂暴的','狂暴','a. 狂暴的/骚乱的')],
   note='turmoil 是"骚动/混乱"（名词），turbulent 是"狂暴的"（形容词， turbulent flight 气流不稳的航程）。',
   tip='tur**moil** 乱→骚动；tur**bulent** 沸腾→狂暴的。',
   egs=['The country was in **turmoil**.','The **turbulent** sea stopped the ferry.']),
 dict(type='形', src=SRC, rows=[
   ('proton','质子','质子','n. 质子（带正电）'),
   ('neutron','中子','中子','n. 中子（不带电）')],
   note='proton 是"质子"（正电），neutron 是"中子"（不带电）；物理常考对比。',
   tip='pro**ton** 正电；**neutr**al→neutron 不带电。',
   egs=['A **proton** carries a positive charge.','A **neutron** has no charge.']),
 dict(type='形+音', src=SRC, rows=[
   ('dispose','处理','处理','vt. 处理/布置'),
   ('disposition','性情','性情','n. 性情/处置'),
   ('despise','轻视','轻视','vt. 轻视/鄙视')],
   note='dispose 是"处理"（动词），disposition 是"性情/处置"（名词），despise 是"鄙视"（动词）；三词同源而义不同。',
   tip='dis**pose** 摆开→处理；dis**position** 摆法→性情；de**spise** 看低→轻视。',
   egs=['**Dispose** of the trash.','He has a calm **disposition**.','I **despise** dishonesty.']),
 dict(type='形', src=SRC, rows=[
   ('literacy','读写能力','读写能力','n. 识字/读写能力'),
   ('literate','学者','学者','n. 学者；a. 有读写能力的')],
   note='literacy 是"识字率/读写能力"（抽象能力），literate 是"有文化的/学者"（人或形容词）。',
   tip='liter**acy** 能力→读写能力；liter**ate** 人→学者。',
   egs=['Adult **literacy** has improved.','Every **literate** citizen can vote.']),
 dict(type='形', src=SRC, rows=[
   ('obstinate','顽固的','顽固','a. 顽固的/倔强的'),
   ('obsolete','陈旧的','陈旧','a. 陈旧的/废弃的')],
   note='obstinate 是"顽固的"（说人倔强），obsolete 是"过时的/废弃的"（说物淘汰）；词义词性都不同。',
   tip='ob**stinate** 站着不动→顽固；ob**solete** 废→陈旧。',
   egs=['He is too **obstinate** to apologize.','The machine is now **obsolete**.']),
 dict(type='形+音', src=SRC, rows=[
   ('literal','字面上的','字面','a. 逐字的/字面上的'),
   ('literally','逐字地','逐字','adv. 逐字地/简直')],
   note='literal 是"字面上的"（形容词），literally 是"逐字地/简直"（副词，口语常滥用表强调）。',
   tip='liter**al** 形容词；liter**ally** 副词收 ly。',
   egs=['Do not take it in a **literal** sense.','It **literally** took all day.']),
 dict(type='形+音', src=SRC, rows=[
   ('occasion','时机','时机','n. 场合/时机'),
   ('opportunity','机会','机会','n. 机会/时机')],
   note='occasion 是"场合/时机"（某个时刻，on this occasion 在这个场合），opportunity 是"机会"（可利用的时机）。',
   tip='oc**casion** 降临→场合；op**portunity** 港口→机会。',
   egs=['I have met him on one **occasion**.','Do not miss this **opportunity**.']),
 dict(type='形+音', src=SRC, rows=[
   ('conscious','有意识的','有意识','a. 有意识的/觉察的'),
   ('conscientious','有责任心的','有责任心','a. 认真的/有责任心的')],
   note='conscious 是"有意识的/醒着的"（aware），conscientious 是"认真负责的"（凭良心做事）。',
   tip='con**scious** 知→有意识；con**scientious** 良心→有责任心。',
   egs=['The patient is **conscious** now.','A **conscientious** student checks twice.']),
 dict(type='形', src=SRC, rows=[
   ('intricate','复杂的','复杂','a. 复杂的/错综的'),
   ('intrigue','阴谋','阴谋','n./vi. 阴谋/密谋')],
   note='intricate 是"复杂精细的"（形容词，intricate pattern 精细图案），intrigue 是"阴谋/密谋"（名/动）。',
   tip='in**tricate** 缠→复杂；in**trigue** 诡→阴谋。',
   egs=['An **intricate** design.','Court **intrigue** brought him down.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
