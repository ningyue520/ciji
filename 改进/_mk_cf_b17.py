# -*- coding: utf-8 -*-
"""易混词 batch17（lev1 形近池 2）：30 组拼写仅差 1 个字母的形近词（一方已入 CF 亦可组新组）。
来源：_why41b.py lev==1 挖掘（词库内）+ AI整理。只增不删双闸同 b1。
用法: python _mk_cf_b17.py [--apply]
"""
import sys
sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
from _mk_cf_b1 import process

SRC = '词库机筛形近候选 + AI整理'
F = '形'
FP = '形+音'

G = [
 dict(type=F, src=SRC, rows=[
   ('able','能干的','能干的','a. 能干的/能够的'),
   ('fable','寓言','寓言','n. 寓言/神话/谎言')],
   note='able 是"能够的"（有能力），fable 是"寓言"（讲道理的小故事）；一能一讲。',
   tip='**a**ble 能→能够的；f**a**ble 故事→寓言。',
   egs=['He is **able** to swim.','Aesop\'s **fables** are famous.']),
 dict(type=F, src=SRC, rows=[
   ('alley','小路,巷','小巷','n. 小巷/小路'),
   ('valley','山谷,溪谷','山谷','n. 山谷/溪谷')],
   note='alley 是"小巷"（城里两楼之间的小路），valley 是"山谷"（两山之间的低地）；一城一山。',
   tip='all**e**y 巷→小巷；vall**e**y 谷→山谷。',
   egs=['The **alley** is too narrow for cars.','The **valley** is green in spring.']),
 dict(type=F, src=SRC, rows=[
   ('ally','同盟者','同盟者','n. 同盟者/同盟国; v. 结盟'),
   ('rally','集合,群众集会','集合','n. 集会; v. 集合/重振旗鼓')],
   note='ally 是"同盟者"（一边的伙伴），rally 是"集会"（把人聚起来，或重新振作）；一伙伴一聚会。',
   tip='all**y** 盟→同盟者；rall**y** 聚→集会。',
   egs=['France was a close **ally**.','Thousands gathered at the **rally**.']),
 dict(type=FP, src=SRC, rows=[
   ('alter','改变','改变','vt. 改变'),
   ('falter','支吾,颤抖','支吾','v. 支吾/颤抖/踌躇')],
   note='alter 是"改变"（改衣服、改计划），falter 是"支吾、颤抖"（声音发抖、走路不稳）；一改一颤。',
   tip='alt**e**r 改→改变；falt**e**r 抖→支吾。',
   egs=['The tailor **altered** the jacket.','His voice began to **falter**.']),
 dict(type=FP, src=SRC, rows=[
   ('ample','充足的,大量的','充足的','a. 充足的/大量的'),
   ('sample','样品,样本','样品','n. 样品/样本; vt. 抽样')],
   note='ample 是"充足的"（足够多），sample 是"样品"（拿出来看的一小份）；一多一小。',
   tip='am**pl**e 足→充足的；sam**pl**e 样→样品。',
   egs=['There is **ample** time to finish.','The nurse took a blood **sample**.']),
 dict(type=F, src=SRC, rows=[
   ('angle','角,角度','角度','n. 角/角度; v. 钓鱼/谋取'),
   ('tangle','缠结,混乱','缠结','n. 缠结/混乱; v. 缠住')],
   note='angle 是"角度"（几何的角），tangle 是"缠结"（线乱成一团）；一角一团。',
   tip='ang**l**e 角→角度；tang**l**e 缠→缠结。',
   egs=['Measure the **angle** carefully.','Her hair was in a **tangle**.']),
 dict(type=FP, src=SRC, rows=[
   ('arch','拱门,拱形','拱门','n. 拱门/拱形; v. 拱起'),
   ('march','进行,行军','行军','n. 三月/行军; v. 进军')],
   note='arch 是"拱门"（弯着的门），march 是"行军"（齐步走；也是三月）；一拱一行。',
   tip='**a**rch 弓→拱门；m**a**rch 走→行军。',
   egs=['We walked under the stone **arch**.','The soldiers began to **march**.']),
 dict(type=FP, src=SRC, rows=[
   ('arrow','箭,箭头记号','箭','n. 箭/箭头记号'),
   ('narrow','狭窄的','狭窄的','a. 狭窄的/有限的; v. 变窄')],
   note='arrow 是"箭"（射出去快），narrow 是"窄的"（宽度小）；一飞一窄。',
   tip='arr**o**w 箭→箭；narr**o**w 窄→狭窄的。',
   egs=['The **arrow** hit the target.','The bridge is very **narrow**.']),
 dict(type=FP, src=SRC, rows=[
   ('aunt','阿姨,姑妈','姑妈','n. 姑妈/阿姨'),
   ('haunt','常到的地方,萦绕','常到','v. 常到/萦绕; n. 生息地')],
   note='aunt 是"姑妈"（亲戚），haunt 是"常去、萦绕"（老去一个地方，或鬼魂出没）；一亲一地。',
   tip='**a**unt 亲→姑妈；h**a**unt 常去→常到。',
   egs=['My **aunt** lives in Beijing.','Ghosts are said to **haunt** the old house.']),
 dict(type=FP, src=SRC, rows=[
   ('bake','烘焙,烤','烘烤','v. 烘焙/烤'),
   ('brake','刹车','刹车','n. 刹车; v. 刹车')],
   note='bake 是"烘烤"（烤箱里做面包），brake 是"刹车"（让车停下）；一烤一停。',
   tip='b**a**ke 烤→烘烤；br**a**ke 停→刹车。',
   egs=['She will **bake** a cake.','He slammed on the **brake**.']),
 dict(type=FP, src=SRC, rows=[
   ('band','带子,乐队','乐队','n. 带子/乐队; v. 联合'),
   ('brand','商标,牌子','商标','n. 商标/牌子; vt. 打烙印')],
   note='band 是"带子/乐队"（一圈带子或一伙人），brand 是"商标"（牌子，烙印的印记）；一伙一名。',
   tip='b**a**nd 带→乐队；br**a**nd 牌→商标。',
   egs=['The **band** played until midnight.','This **brand** is world famous.']),
 dict(type=FP, src=SRC, rows=[
   ('beach','海滩','海滩','n. 海滩'),
   ('bleach','漂白,漂白剂','漂白','v. 漂白; n. 漂白剂')],
   note='beach 是"海滩"（沙与水），bleach 是"漂白"（把颜色去掉）；一沙一白。',
   tip='be**a**ch 沙→海滩；ble**a**ch 白→漂白。',
   egs=['Children played on the **beach**.','**Bleach** removes stains.']),
 dict(type=FP, src=SRC, rows=[
   ('bead','珠子,滴','珠子','n. 珠子/滴; v. 用珠装饰'),
   ('bread','面包','面包','n. 面包/生计')],
   note='bead 是"珠子"（串起来的小球），bread 是"面包"（吃的主食）；一珠一食。',
   tip='be**a**d 珠→珠子；bre**a**d 包→面包。',
   egs=['She wore a necklace of wooden **beads**.','He bought a loaf of **bread**.']),
 dict(type=FP, src=SRC, rows=[
   ('care','小心,照料','关心','n. 小心/照料; v. 关心/介意'),
   ('scare','惊吓,恐慌','惊吓','n. 惊吓; v. 使恐慌')],
   note='care 是"关心、小心"（放在心上），scare 是"惊吓"（突然害怕）；一上心一惊。',
   tip='c**a**re 心→关心；sc**a**re 惊→惊吓。',
   egs=['Take **care** of your sister.','The loud noise gave me a **scare**.']),
 dict(type=FP, src=SRC, rows=[
   ('cause','原因,引起','原因','n. 原因/目标; vt. 引起'),
   ('clause','子句,条款','子句','n. 子句/条款')],
   note='cause 是"原因"（为什么），clause 是"子句"（句子的一部分，也指合同条款）；一因一句。',
   tip='c**au**se 因→原因；cl**au**se 句→子句。',
   egs=['Smoking is a **cause** of cancer.','This **clause** has a subject and a verb.']),
 dict(type=FP, src=SRC, rows=[
   ('cent','分','分','n. 分（货币单位）'),
   ('scent','气味,香味','气味','n. 气味/香味; v. 嗅出')],
   note='cent 是"分"（钱单位），scent 是"气味"（鼻子闻的）；一钱一鼻。',
   tip='c**e**nt 币→分；sc**e**nt 味→气味。',
   egs=['The pen costs fifty **cents**.','The **scent** of roses filled the room.']),
 dict(type=F, src=SRC, rows=[
   ('close','关,结束','关','v. 关/结束'),
   ('closet','壁橱,小室','壁橱','n. 壁橱/小室')],
   note='close 是"关"（把门关上），closet 是"壁橱"（关东西的小房间）；一关一橱。',
   tip='cl**o**se 关→关闭；clos**e**t 橱→壁橱。',
   egs=['Please **close** the window.','Hang your coat in the **closet**.']),
 dict(type=F, src=SRC, rows=[
   ('compete','竞争,对抗','竞争','vi. 竞争/对抗'),
   ('complete','完全的,完成','完全的','a. 完全的; vt. 完成')],
   note='compete 是"竞争"（跟人比），complete 是"完成"（做完了）；一赛一完。',
   tip='comp**e**te 竞→竞争；complet**e** 完→完成。',
   egs=['Ten teams will **compete**.','The work is almost **complete**.']),
 dict(type=FP, src=SRC, rows=[
   ('corn','玉蜀黍,谷类','玉蜀黍','n. 玉米/谷粒'),
   ('scorn','轻蔑,藐视','轻蔑','n. 轻蔑/藐视; vt. 不屑做')],
   note='corn 是"玉米"（地里的粮食），scorn 是"轻蔑"（看不起）；一粮一蔑。',
   tip='c**o**rn 粮→玉蜀黍；sc**o**rn 蔑→轻蔑。',
   egs=['The field is full of **corn**.','She looked at him with **scorn**.']),
 dict(type=FP, src=SRC, rows=[
   ('crew','全体人员','全体人员','n. 全体队员/工作人员'),
   ('screw','螺旋,螺钉','螺旋','n. 螺钉/螺旋; vt. 拧紧')],
   note='crew 是"全体人员"（船上/机上一伙），screw 是"螺钉"（拧的小零件）；一伙一钉。',
   tip='cr**e**w 队→全体人员；scr**e**w 钉→螺钉。',
   egs=['The **crew** abandoned the ship.','Tighten the **screw**.']),
 dict(type=FP, src=SRC, rows=[
   ('cure','治疗,治愈','治疗','v. 治疗/治愈; n. 治疗法'),
   ('curse','咒骂,诅咒','诅咒','v. 诅咒; n. 咒骂')],
   note='cure 是"治疗"（把病治好），curse 是"诅咒"（咒人倒霉）；一治一咒。',
   tip='c**u**re 治→治疗；curs**e** 咒→诅咒。',
   egs=['The doctor **cured** the infection.','He **cursed** the broken machine.']),
 dict(type=F, src=SRC, rows=[
   ('deal','交易,处理','交易','n. 交易/数量; v. 处理/分配'),
   ('ideal','理想,典范','理想','n. 理想/典范; a. 理想的')],
   note='deal 是"交易"（买卖成交），ideal 是"理想"（心里的目标）；一买卖一想。',
   tip='de**a**l 交→交易；ide**a**l 想→理想。',
   egs=['We made a **deal** yesterday.','She still pursues her **ideal**.']),
 dict(type=F, src=SRC, rows=[
   ('east','东方,东','东方','n. 东方; a. 东方的'),
   ('feast','宴会,酒席','宴会','n. 宴会/酒席; v. 款待')],
   note='east 是"东方"（太阳升起的方向），feast 是"宴会"（大吃一顿）；一东一宴。',
   tip='e**a**st 东→东方；fe**a**st 宴→宴会。',
   egs=['The sun rises in the **east**.','The king held a great **feast**.']),
 dict(type=F, src=SRC, rows=[
   ('eject','逐放,喷射','逐放','vt. 逐放/喷射'),
   ('reject','拒绝,否决','拒绝','vt. 拒绝/驳回')],
   note='eject 是"弹出、逐放"（往外扔），reject 是"拒绝"（不要）；一出一拒。',
   tip='e**j**ect 出→逐放；re**j**ect 拒→拒绝。',
   egs=['The pilot **ejected** safely.','They **rejected** our proposal.']),
 dict(type=F, src=SRC, rows=[
   ('ensue','跟着发生,继起','跟着发生','vi. 接着发生'),
   ('ensure','确定,保证','保证','vt. 保证/确保')],
   note='ensue 是"继而发生"（事后跟着来），ensure 是"确保"（保证做到）；一跟一保。',
   tip='ens**u**e 继→跟着发生；ensur**e** 保→保证。',
   egs=['A heated argument **ensued**.','Please **ensure** the door is locked.']),
 dict(type=F, src=SRC, rows=[
   ('even','偶数的,平坦的','偶数的','a. 偶数的/平坦的'),
   ('seven','七,七个','七','num. 七')],
   note='even 是"偶数"（双数），seven 是"七"（奇数）；一个双一个单。',
   tip='ev**e**n 双→偶数的；sev**e**n 七→七。',
   egs=['Pick an **even** number.','**Seven** people came.']),
 dict(type=F, src=SRC, rows=[
   ('exert','发挥,运用','发挥','vt. 发挥/运用'),
   ('expert','专家,行家','专家','n. 专家; a. 老练的')],
   note='exert 是"发挥、运用"（用力气），expert 是"专家"（很在行的人）；一用一专。',
   tip='ex**e**rt 用→发挥；exp**e**rt 专→专家。',
   egs=['He **exerted** all his strength.','She is an **expert** in ancient coins.']),
 dict(type=F, src=SRC, rows=[
   ('faction','小派系,内讧','小派系','n. 小派系/内讧'),
   ('fraction','小部分,分数','小部分','n. 小部分/分数')],
   note='faction 是"派系"（人分成一伙一伙），fraction 是"分数、小部分"（数的一小块）；一人一分。',
   tip='fac**ti**on 伙→小派系；frac**ti**on 分→分数。',
   egs=['A small **faction** opposed the plan.','Only a **fraction** of the students passed.']),
 dict(type=F, src=SRC, rows=[
   ('fail','失败,缺乏','失败','v. 失败/不及格'),
   ('frail','脆弱的,虚弱的','脆弱的','a. 脆弱的/虚弱的')],
   note='fail 是"失败"（没做到），frail 是"虚弱的"（身体不强）；一败一弱。',
   tip='f**ai**l 败→失败；fr**ai**l 弱→脆弱的。',
   egs=['Do not **fail** to call me.','His **frail** body shook.']),
 dict(type=FP, src=SRC, rows=[
   ('bead','珠子','珠子','n. 珠子'),
   ('beard','胡须','胡须','n. 胡须')],
   note='bead 是"珠子"（穿线的圆粒），beard 是"胡须"（下巴上的毛）；一珠一须。',
   tip='be**a**d 珠→珠子；be**a**rd 须→胡须。',
   egs=['A **bead** rolled off the table.','He grew a thick **beard**.']),
]

def main():
    return process(G, apply='--apply' in sys.argv)

if __name__ == '__main__':
    main()
