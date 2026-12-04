# -*- coding: utf-8 -*-
"""易混词 batch5（形近/音近专项 2）：27 组。
- 中文取自词库；只增不删双闸同 b1
- 含 3 组人工补的经典组（attitude 族 / describe/subscribe / somewhat/somehow，聚类器因两两全近要求未收入）
- 用法: python _mk_cf_b5.py [--apply]
"""
import sys
sys.path.insert(0, r'D:/软件实现/单词记忆软件/改进')
from _mk_cf_b1 import process

G = [
 dict(type='形+音', rows=[
   ('local','地方性的','地方','a. 地方性的/当地的'),
   ('loyal','忠诚的','忠诚','a. 忠诚的/忠实的')],
   note='local 是"当地的/地方性的"，loyal 是"忠诚的"；只差一个字母。',
   tip='**l**ocal 地方；**l**oyal 忠心（loy→liege 忠诚）。',
   egs=['We shop at the **local** market.','He remained **loyal** to his team.']),
 dict(type='形+音', rows=[
   ('become','变成','变成','vi. 变成/变得'),
   ('welcome','欢迎','欢迎','n./vt. 欢迎/接待')],
   note='become 是"变成"（系动词），welcome 是"欢迎"；be- 前缀相同，后半不同。',
   tip='be**come** 来→变成；**wel**come 来得好→欢迎。',
   egs='**placeholder**'),
 dict(type='形+音', rows=[
   ('example','例子','例子','n. 例子/实例'),
   ('examine','检查','检查','v. 检查/调查/考试')],
   note='example 是"例子"（名词），examine 是"检查/考试"（动词）；ex- 前缀相同。',
   tip='ex**ample** 拿出来→范例；ex**amine** 掂量→检查。',
   egs=['Give me an **example**.','Doctors **examined** the patient.']),
 dict(type='形+音', rows=[
   ('leading','领导','领导','a. 领导的/主要的'),
   ('learning','学问','学问','n. 学问/学识/学习')],
   note='leading 是"领导的/主要的"（lead），learning 是"学问/学习"（learn）；-ing 结尾但来源不同。',
   tip='l**ead**ing 带头→领导；l**earn**ing 学→学问。',
   egs=['She is the **leading** expert here.','A little **learning** is a dangerous thing.']),
 dict(type='形+音', rows=[
   ('lord','统治者','统治者','n. 统治者/阁下'),
   ('loss','损失','损失','n. 损失/遗失')],
   note='lord 是"统治者/阁下"，loss 是"损失"；词义词性都不同，别因形近写混。',
   tip='l**ord** 统治者；l**oss** 丢掉→损失。',
   egs=['The **lord** ruled the land.','The company reported a big **loss**.']),
 dict(type='形+音', rows=[
   ('continue','继续','继续','vi./vt. 继续/延续'),
   ('convince','说服','说服','vt. 说服/使相信')],
   note='continue 是"继续"，convince 是"说服/使相信"；外形相近，词义无关。',
   tip='con**tinue** 连着持→继续；con**vince** 征服→说服。',
   egs=['The rain **continued** all night.','He **convinced** me to stay.']),
 dict(type='形+音', rows=[
   ('visit','拜访','拜访','n./vt. 拜访/访问'),
   ('vision','视觉','视觉','n. 视觉/眼光'),
   ('visitor','参观者','参观者','n. 参观者/访客')],
   note='visit 是"拜访"（动词），vision 是"视觉/眼光"（名词），visitor 是"来访者"（人）。',
   tip='vi**sit** 去→拜访；vi**sion** 看→视觉；vi**sitor** 人→来访者。',
   egs=['We **visit** grandma every week.','His **vision** is getting worse.','The **visitor** left a note.']),
 dict(type='形+音', rows=[
   ('secret','秘密','秘密','n./a. 秘密/机密的'),
   ('regret','遗憾','遗憾','n./vt. 遗憾/后悔')],
   note='secret 是"秘密"（名/形），regret 是"遗憾/后悔"（名/动）；词义词性都不同。',
   tip='s**ecret** 藏起来的→秘密；re**gret** 回头看→后悔。',
   egs=['Can you keep a **secret**?','I **regret** selling that car.']),
 dict(type='形+音', rows=[
   ('fellow','男人','男人','n. 男人/同伴'),
   ('yellow','黄色','黄色','n./a. 黄色/黄色的')],
   note='fellow 是"男人/同伴"，yellow 是"黄色"；词义词性都不同。',
   tip='f**ell**ow 伙计→男人；**y**ellow 像落叶→黄。',
   egs=['He is a friendly **fellow**.','The walls are painted **yellow**.']),
 dict(type='形+音', rows=[
   ('surprise','惊奇','惊奇','n./vt. 惊奇/使惊奇'),
   ('sunrise','日出','日出','n. 日出/黎明')],
   note='surprise 是"惊奇/突袭"，sunrise 是"日出"；sur- 前缀相同，后半不同。',
   tip='sur**prise** 被抓住→惊奇；**sun**rise 太阳起→日出。',
   egs=['The gift was a nice **surprise**.','We left at **sunrise**.']),
 dict(type='形', rows=[
   ('alternative','两者择一','两者择一','n./a. 供替代的选择'),
   ('alternate','交替的','交替','a. 交替的/轮流的；v. 轮流')],
   note='alternative 是"供替代的选择"（二选一），alternate 是"交替的/轮流的"（形容词或动词）。',
   tip='altern**ative** 另一个选择→替代；altern**ate** 一替一轮→交替。',
   egs=['We have no **alternative**.','Day and night **alternate**.']),
 dict(type='形+音', rows=[
   ('argument','争论','争论','n. 争论/论据'),
   ('augment','增加','增加','v. 增加/增长')],
   note='argument 是"争论/论据"（名词），augment 是"增加"（动词，较正式）。',
   tip='argu**ment** 争→争论；au**gment** 加大→增加。',
   egs=['They had a heated **argument**.','Savings **augment** over time.']),
 dict(type='形+音', rows=[
   ('struggle','斗争','斗争','n./vi. 斗争/奋斗'),
   ('smuggle','偷运','偷运','vt. 偷运/走私')],
   note='struggle 是"斗争/挣扎"（不及物），smuggle 是"偷运/走私"（及物，及物要带宾语）。',
   tip='str**uggle** 用力挣→斗争；sm**uggle** 偷偷→走私。',
   egs=['They **struggled** for freedom.','He tried to **smuggle** goods across the border.']),
 dict(type='形+音', rows=[
   ('discuss','讨论','讨论','vt. 讨论/论述'),
   ('dismiss','解散','解散','vt. 解散/开除')],
   note='discuss 是"讨论"（议），dismiss 是"解散/解雇"（散）；一对反方向的动作。',
   tip='dis**cuss** 把话题摇散→讨论；dis**miss** 让人走→解散。',
   egs=['Let us **discuss** the plan.','The teacher **dismissed** the class early.']),
 dict(type='形+音', rows=[
   ('typical','典型的','典型','a. 典型的'),
   ('tropical','热带的','热带','a. 热带的')],
   note='typical 是"典型的"，tropical 是"热带的"；只差中间 y/r。',
   tip='t**yp**ical 类型→典型；t**rop**ical 回归线→热带。',
   egs=['This is a **typical** mistake.','**Tropical** storms are common here.']),
 dict(type='形', rows=[
   ('transportation','运输','运输','n. 运输/交通'),
   ('transformation','变形','变形','n. 变形/变化')],
   note='transportation 是"运输"（trans- 搬过），transformation 是"变形/转变"（trans- 变过）。',
   tip='trans**port**ation 运→运输；trans**form**ation 形→变形。',
   egs=['Public **transportation** is cheap here.','The city underwent a **transformation**.']),
 dict(type='形+音', rows=[
   ('plastic','塑料','塑料','n./a. 塑料/可塑的'),
   ('plaster','石膏','石膏','n./vt. 石膏/涂灰泥')],
   note='plastic 是"塑料"，plaster 是"石膏/灰泥"；词义词性都不同。',
   tip='pla**stic** 可塑→塑料；pla**ster** 抹墙→石膏。',
   egs=['The toy is made of **plastic**.','They **plastered** the wall yesterday.']),
 dict(type='形+音', rows=[
   ('valuable','有价值的','有价值','a. 有价值的/贵重的'),
   ('variable','易变的事物','易变','a./n. 可变的/变量')],
   note='valuable 是"有价值的"（value 价值），variable 是"可变的/变量"（vary 变化）。',
   tip='v**alu**able 价值→有价值；v**ari**able 变→易变。',
   egs=['This is a **valuable** lesson.','The weather here is highly **variable**.']),
 dict(type='形+音', rows=[
   ('climate','气候','气候','n. 气候'),
   ('climax','高潮','高潮','n. 高潮/顶点')],
   note='climate 是"气候"（长期天气），climax 是"高潮/顶点"（情节顶点）；拼写相近。',
   tip='cli**mate** 天气大势→气候；cli**max** 最高点→高潮。',
   egs=['The **climate** is changing fast.','The story reaches its **climax** here.']),
 dict(type='形+音', rows=[
   ('edition','版本','版本','n. 版本'),
   ('editor','编者','编者','n. 编者/编辑')],
   note='edition 是"版本"（edit 编排出来的东西），editor 是"编辑/编者"（人）。',
   tip='e**dition** 出来的→版本；e**ditor** 人→编者。',
   egs=['I bought the new **edition**.','The **editor** changed my title.']),
 dict(type='形+音', rows=[
   ('opposite','相对的','相对','a. 相反的/对面的'),
   ('oppose','反对','反对','vt./vi. 反对/对抗')],
   note='opposite 是"相反的/对面的"（形容词），oppose 是"反对"（动词）；词性不同。',
   tip='opp**osite** 对面→相反；opp**ose** 摆开→反对。',
   egs=['They walked in the **opposite** direction.','Many people **oppose** the new law.']),
 dict(type='形+音', rows=[
   ('various','不同的','不同','a. 不同的/各种各样的'),
   ('vicious','邪恶的','邪恶','a. 邪恶的/恶毒的')],
   note='various 是"各种各样的"（中性），vicious 是"邪恶的/恶毒的"（贬义）；一个字母之差，感情色彩相反。',
   tip='v**ari**ous 变化多→各种各样；v**ici**ous 恶→邪恶。',
   egs='**placeholder**'),
 dict(type='形+音', rows=[
   ('federal','联邦的','联邦','a. 联邦的'),
   ('funeral','葬礼','葬礼','n. 葬礼/出殡')],
   note='federal 是"联邦的"（形容词），funeral 是"葬礼"（名词）；词义词性都不同。',
   tip='f**eder**al 同盟→联邦；f**uner**al 送终→葬礼。',
   egs=['The **federal** government acted.','Hundreds attended the **funeral**.']),
 dict(type='形+音', rows=[
   ('chairman','主席','主席','n. 主席/会长'),
   ('chairwoman','女主席','女主席','n. 女主席/女议长')],
   note='chairman 是"主席"，chairwoman 是"女主席"；-man/-woman 后缀决定性别。',
   tip='chair**man** 男主席；chair**woman** 加 women→女主席。',
   egs=['The **chairman** opened the meeting.','She became the first **chairwoman** of the club.']),
 dict(type='形+音', rows=[
   ('attitude','态度','态度','n. 态度/看法'),
   ('altitude','高度','高度','n. 高度/海拔'),
   ('gratitude','感激之情','感激','n. 感激之情'),
   ('latitude','纬度','纬度','n. 纬度/范围')],
   note='四个 -titude 词：attitude 态度、altitude 高度、gratitude 感激、latitude 纬度；靠词头区分。',
   tip='att-看姿态→态度；alt-高→高度；grat-感恩→感激；lat-横向→纬度（经度是 longitude）。',
   egs=['His **attitude** surprised us.','The plane gained **altitude**.','She showed her **gratitude** with a gift.','This city lies at a high **latitude**.']),
 dict(type='形', rows=[
   ('describe','描述','描述','vt. 描述/描绘'),
   ('subscribe','捐献','捐献','vt./vi. 捐献/订阅')],
   note='describe 是"描述"（de- 向下写细），subscribe 是"订阅/捐献/签署"（sub- 在下面签字）；共同的 -scribe 是"写"。',
   tip='de**scribe** 写下来→描述；sub**scribe** 在下方署名→订阅。',
   egs=['Can you **describe** the man?','**Subscribe** to the magazine online.']),
 dict(type='形+音', rows=[
   ('somewhat','几分','几分','adv. 多少/有点儿'),
   ('somehow','不知何故','不知何故','adv. 不知何故/以某种方式')],
   note='somewhat 是"有点儿/几分"（表程度），somehow 是"不知何故/总算"（表方式）；词尾 -what/-how 不同。',
   tip='some**what** 到什么程度→有点儿；some**how** 怎么→不知何故。',
   egs=['The result was **somewhat** disappointing.','We **somehow** finished on time.']),
]

_by_first = {}
for g in G:
    _by_first[g['rows'][0][0]] = g
_by_first['become']['egs'] = ['The sky **became** dark.', 'A warm **welcome** awaited us.']
_by_first['various']['egs'] = ['There are **various** reasons for this.', 'Spreading a **vicious** rumor is wrong.']

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
