# -*- coding: utf-8 -*-
"""易混词 batch14（自挖候选 4）：25 组形近/词族对，来自 _mine_form_cf.py 候选池。
中文取自词库；来源：机筛候选 + AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b14.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'

G = [
 dict(type='形', src=SRC, rows=[
   ('skeptical','怀疑的','怀疑','a. 怀疑的/不可知论的'),
   ('sceptical','怀疑的','怀疑','a. 怀疑的')],
   note='skeptical/sceptical 是一对英美拼写：-cal 前多个 k 是美式，英式常写 sceptical；意思一样（怀疑的）。',
   tip='美式 skeptical 多个 k；英式 sceptical（同 doubtful/sceptical）。',
   egs=['Scientists remain **skeptical** about the claim.','He gave a **sceptical** look.']),
 dict(type='形+音', src=SRC, rows=[
   ('perimeter','周长','周长','n. 周长/周界/边缘'),
   ('parameter','参数','参数','n. 参数/参量')],
   note='perimeter 是"周长/边缘"（peri- 周围+meter 量→量周边），parameter 是"参数"（para- 旁边→旁边的量准）；一个量边一个量参。',
   tip='peri**meter** 周围→周长；para**meter** 旁→参数。',
   egs=['The fence marks the **perimeter**.','Set the **parameter** before running.']),
 dict(type='形', src=SRC, rows=[
   ('durable','持久的','持久','a. 持久的/耐用的'),
   ('disable','使失去能力','使失去能力','vt. 使残废/使无资格')],
   note='durable 是"耐用的/持久的"（dur- 硬→经久），disable 是"使丧失能力"（dis- 去掉+able 能→不能）；一个耐久一个致残。',
   tip='**dur**able 硬→耐用；dis**able** 去能→使残废。',
   egs=['This bag is cheap and **durable**.','The injury may **disable** him for life.']),
 dict(type='形', src=SRC, rows=[
   ('squirrel','松鼠','松鼠','n. 松鼠/松鼠毛皮'),
   ('quarrel','吵架','吵架','n. 吵架/怨言; vi. 吵架')],
   note='squirrel 是"松鼠"（名词，动物），quarrel 是"争吵"（吵架）；词义词性都不同，别混。',
   tip='squi**rrel** 鼠→松鼠；qua**rrel** 争→吵架。',
   egs=['A **squirrel** hid nuts in the tree.','They had a silly **quarrel**.']),
 dict(type='形+音', src=SRC, rows=[
   ('salesman','售货员','售货员','n. 售货员/推销员'),
   ('statesman','政治家','政治家','n. 政治家')],
   note='salesman 是"售货员"（sales 销售+man），statesman 是"政治家"（states 国家+man）；-s-/-ts- 之差，卖货的与治国的。',
   tip='sales**man** 卖→售货员；states**man** 国→政治家。',
   egs=['The **salesman** showed us the car.','He is remembered as a great **statesman**.']),
 dict(type='形+义', src=SRC, rows=[
   ('undermine','渐渐破坏','渐渐破坏','vt. 暗地里破坏'),
   ('underline','在下面划线','划线','vt. 强调; n. 下划线'),
   ('underlie','位于…之下','位于…之下','vt. 成为…的基础')],
   note='三个都带 under-（在…下）：undermine 是"暗中破坏"（挖墙脚），underline 是"划线强调"，underlie 是"位于…之下/作为基础"（underlying cause 潜在原因）。',
   tip='under**mine** 挖→破坏；under**line** 线→划线；under**lie** 躺→在下。',
   egs=['Rumors can **undermine** trust.','**Underline** the key words.','Many factors **underlie** the crisis.']),
 dict(type='形', src=SRC, rows=[
   ('migrant','移居者','移居','n. 候鸟/移居者'),
   ('migrate','移动','移居','vi. 移居/随季节而移居')],
   note='migrant 是"移居者/候鸟"（名词，人/鸟），migrate 是"迁移"（动词，birds migrate south 鸟南迁）；-ant 人，-ate 动。',
   tip='migr**ant** 名词→移居者；migr**ate** 动词→迁移。',
   egs=['**Migrant** workers face many hardships.','Birds **migrate** south in winter.']),
 dict(type='形', src=SRC, rows=[
   ('prevalent','普遍的','普遍','a. 普遍的/流行的'),
   ('prevalence','普遍','普遍','n. 普遍/流行')],
   note='prevalent 是"普遍的/流行的"（形容词），prevalence 是"普遍性/盛行"（名词，the prevalence of smoking 吸烟的普遍）；-t/-ce 形名对应。',
   tip='preval**ent** 形容词；preval**ence** 名词。',
   egs=['The habit is **prevalent** among teens.','The **prevalence** of the disease is dropping.']),
 dict(type='形+音', src=SRC, rows=[
   ('metallic','金属的','金属','a. 金属的/含金属的'),
   ('metabolic','新陈代谢的','新陈代谢','a. 新陈代谢的')],
   note='metallic 是"金属的"（metal 金属+lic），metabolic 是"新陈代谢的"（metabolism 代谢）；一个金属一个新陈。',
   tip='metal**lic** 金属→金属的；metabol**ic** 代谢→新陈代谢的。',
   egs=['The paint has a **metallic** shine.','Exercise raises your **metabolic** rate.']),
 dict(type='形', src=SRC, rows=[
   ('applause','鼓掌','鼓掌','n. 鼓掌/喝彩'),
   ('applaud','拍手喝彩','喝彩','v. 拍手喝彩/称赞')],
   note='applause 是"掌声"（名词），applaud 是"鼓掌/称赞"（动词，applaud the decision 赞许这一决定）；-se 名，-d 动。',
   tip='applau**se** 名词→掌声；applau**d** 动词→鼓掌。',
   egs=['The show ended with loud **applause**.','I **applaud** your courage.']),
 dict(type='形', src=SRC, rows=[
   ('catalog','目录','目录','n. 目录; vt. 编目录'),
   ('catalogue','目录','目录','n. 目录; vt. 编入目录')],
   note='catalog/catalogue 是一对英美拼写，意思一样（目录）；美式常省末尾 -ue。',
   tip='美式 catalog，英式 catalogue（同 dialog/dialogue）。',
   egs=['Search the online **catalog** for the book.','The library **catalogue** is updated yearly.']),
 dict(type='形', src=SRC, rows=[
   ('dictator','独裁者','独裁者','n. 独裁者/命令者'),
   ('dictate','口述','口述','vi. 听写/口述; vt. 命令')],
   note='dictator 是"独裁者"（发号施令的人），dictate 是"口述/命令"（动词，dictate to sb 对某人发号施令）；-or 人，-e 动作。',
   tip='dictat**or** 人→独裁者；dictat**e** 动作→口述命令。',
   egs=['The **dictator** ruled for decades.','She will **dictate** the letter to you.']),
 dict(type='形+音', src=SRC, rows=[
   ('fertile','肥沃的','肥沃','a. 肥沃的/可繁殖的'),
   ('futile','无用的','无用','a. 无用的/不重要的')],
   note='fertile 是"肥沃的/多产的"（fert- 带→带崽→肥沃），futile 是"无用的/徒劳的"（futil- 漏→白费）；一个肥一个白费。',
   tip='fer**tile** 带→肥沃；fut**ile** 漏→徒劳。',
   egs=['The valley has **fertile** soil.','Resistance was **futile**.']),
 dict(type='形', src=SRC, rows=[
   ('enclosure','附件','附件','n. 附件/围墙'),
   ('enclose','围绕','围绕','vt. 圈起/附上')],
   note='enclosure 是"附件/围场"（名词，信里附的东西），enclose 是"围住/附上"（动词，please find enclosed 随函附上）；-ure 名，-e 动。',
   tip='enclos**ure** 名词→附件；enclos**e** 动词→附上。',
   egs=['Please see the **enclosure**.','I **enclose** a copy of the receipt.']),
 dict(type='形+音', src=SRC, rows=[
   ('simplify','简单化','简单化','vt. 简单化/单一化'),
   ('amplify','增强','放大','vt. 放大/增强')],
   note='simplify 是"简化"（simpl- 简单），amplify 是"放大/增强"（ampl- 大）；一个简化一个放大，意思相反。',
   tip='sim**plify** 简单→简化；am**plify** 大→放大。',
   egs=['Let us **simplify** the process.','Use a microphone to **amplify** your voice.']),
 dict(type='形', src=SRC, rows=[
   ('provocative','挑拨的','挑拨','a. 挑拨的/刺激的'),
   ('provocation','激怒','激怒','n. 激怒/挑衅')],
   note='provocative 是"挑衅的/煽动性的"（形容词，a provocative question 挑衅性问题），provocation 是"挑衅/刺激"（名词）；-ive/-ion 形名对应。',
   tip='provocat**ive** 形容词；provocat**ion** 名词。',
   egs=['His remarks were highly **provocative**.','She hit him under **provocation**.']),
 dict(type='形', src=SRC, rows=[
   ('repression','抑制','抑制','n. 抑制/压抑'),
   ('repressive','压抑的','压抑','a. 压抑的/镇压的')],
   note='repression 是"压制/压抑"（名词，political repression 政治压迫），repressive 是"压制的"（形容词，a repressive regime 压制性政权）；-ion/-ive 名形对应。',
   tip='repress**ion** 名词；repress**ive** 形容词。',
   egs=['Repression of anger harms health.','The law was seen as **repressive**.']),
 dict(type='形+音', src=SRC, rows=[
   ('allegation','断言','断言','n. 断言/主张'),
   ('alteration','变更','变更','n. 变更/改动')],
   note='allegation 是"指控/断言"（allege 断言→说法），alteration 是"改动"（alter 改变→修改）；一个说一个改。',
   tip='alleg**ation** 言→断言；alter**ation** 变→改动。',
   egs=['The newspaper repeated the **allegation**.','The dress needs a small **alteration**.']),
 dict(type='形', src=SRC, rows=[
   ('hysterical','歇斯底里的','歇斯底里','a. 歇斯底里的/异常兴奋的'),
   ('hysteria','歇斯底里症','歇斯底里','n. 歇斯底里症/不正常的兴奋')],
   note='hysterical 是"歇斯底里的"（形容词），hysteria 是"歇斯底里"（名词，mass hysteria 群体性癫狂）；-al 形容词后缀。',
   tip='hyster**ical** 形容词；hyster**ia** 名词。',
   egs=['She became **hysterical** with worry.','The news caused public **hysteria**.']),
 dict(type='形+音', src=SRC, rows=[
   ('disguise','假装','假装','n. 假面目; vt. 假装/隐瞒'),
   ('disgust','厌恶','厌恶','n. 厌恶; vi. 令人厌恶')],
   note='disguise 是"伪装"（dis- 另外+guise 样子→换成另一副样子），disgust 是"厌恶"（dis- 相反+gust 味道→倒胃口）；一个装一个恶。',
   tip='dis**guise** 样子→伪装；dis**gust** 味→厌恶。',
   egs=['He left in **disguise**.','The smell filled her with **disgust**.']),
 dict(type='形+音', src=SRC, rows=[
   ('indefinitely','无期限地','无期限','adv. 无期限地'),
   ('infinitely','无限地','无限','adv. 无限地/无数地')],
   note='indefinitely 是"无限期地"（时间没个完，postponed indefinitely 无限期推迟），infinitely 是"无穷地"（程度无限，infinitely better 好得多）；一个拖时间一个比程度。',
   tip='in**definite**ly 期限→无限期；in**finite**ly 穷尽→无穷。',
   egs=['The meeting was delayed **indefinitely**.','This is **infinitely** harder.']),
 dict(type='形', src=SRC, rows=[
   ('backward','向后地','向后','adv. 向后地; a. 向后的/相反的'),
   ('drawback','缺点','缺点','n. 缺点/退税')],
   note='backward 是"向后/落后"（back 后面+-ward 朝），drawback 是"缺点"（draw 拉+back→往回拽的力→障碍）；一个向后一个缺点。',
   tip='back**ward** 朝后→向后；draw**back** 拉回→缺点。',
   egs=['He took a step **backward**.','The only **drawback** is the price.']),
 dict(type='形', src=SRC, rows=[
   ('favorable','有利的','有利','a. 有利的/赞许的'),
   ('favourable','良好的','良好','a. 赞成的/顺利的')],
   note='favorable/favourable 是一对英美拼写，意思一样（有利的/赞许的）；美式省中间的 -u-。',
   tip='美式 favorable 无 u；英式 favourable 多个 u（同 honor/honour）。',
   egs=['The deal is **favorable** to us.','She left a **favourable** review.']),
 dict(type='形', src=SRC, rows=[
   ('fulfill','履行','履行','vt. 履行/完成/满足'),
   ('fulfil','实践','实践','vt. 履行/实行')],
   note='fulfill/fulfil 是一对英美拼写，意思一样（履行/实现）；美式双写 l，英式单写。',
   tip='美式 fulfill 双 l；英式 fulfil 单 l。',
   egs=['Hard work will **fulfill** your dream.','We must **fulfil** our promise.']),
 dict(type='形', src=SRC, rows=[
   ('sincerely','真诚地','真诚','adv. 真诚地'),
   ('sincerity','诚实','诚实','n. 诚实/诚心诚意')],
   note='sincerely 是"真诚地"（副词，Yours sincerely 谨上），sincerity 是"诚意"（名词，in all sincerity 真心实意）；-ly 副，-ity 名。',
   tip='sincer**ely** 副词；sincer**ity** 名词。',
   egs=['I **sincerely** apologize.','I doubt his **sincerity**.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
