# -*- coding: utf-8 -*-
"""易混词 batch2：主打义近同中文组。复用 _mk_cf_b1.process（含中文取词库校验 + 只增不删双闸）。"""
from _mk_cf_b1 import process

G = [
 dict(type='义', rows=[
   ('accomplish','完成；实现','完成','侧重"成功做完（较难的任务）"'),
   ('achieve','完成；达到','完成','侧重"达成目标/如愿以偿"')],
   note='accomplish 侧重成功做完（较难的事），achieve 侧重达成目标、如愿以偿。',
   tip='ac**complish** 含 complete→"彻底完成"；a**chieve** 和 aim/chief→"达成目标"。',
   egs=['We **accomplished** the mission on time.','She **achieved** her goal of entering college.']),
 dict(type='义', rows=[
   ('among','在…之中','在','用于三者或以上"之中"'),
   ('between','在…之间','在','用于二者"之间"')],
   note='among 用于三者或以上"之中"，between 用于二者"之间"（也可指多方两两之间）。',
   tip='a**mong** 在一堆(many)里→三者以上；be**tween** = by two→两者之间。',
   egs=['The secret was shared **among** the team.','Choose **between** these two options.']),
 dict(type='义', rows=[
   ('amount','总数；总额','总数','指不可数的"量/总额"'),
   ('number','数；数字；数目','数','指可数的"数/数目"')],
   note='amount 指不可数的"量/总额"，number 指可数的"数/数目"。',
   tip='a**mount** 一堆→不可数的"量"；**number** 可一个个"数"。',
   egs=['A large **amount** of money was spent.','The **number** of students is rising.']),
 dict(type='义', rows=[
   ('adapt','使适应；改编','适应','侧重"改变自身以适应"'),
   ('adjust','调整；校准','调整','侧重"小幅调整/校准"')],
   note='adapt 侧重改变自身以适应，adjust 侧重小幅调整、校准。',
   tip='a**dapt** = fit→改变去适应；ad**just** = just right→调到刚刚好。',
   egs=['Species **adapt** to their environment.','Please **adjust** the mirror before driving.']),
 dict(type='义+形', rows=[
   ('apparent','显然的；表面上的','显然','常含"表面看如此（未必属实）"'),
   ('evident','显然的；明显的','显然','强调"有证据可见"'),
   ('obvious','明显的；明白的','明显','最常用，语气最直接')],
   note='三者都表"明显"：apparent 常指表面如此（未必属实），evident 强调有据可见，obvious 最直白。',
   tip='ap**parent** 像 appear→表面"看得出"；e**vident** 有 evidence→有据；ob**vious** 摆在眼前→一目了然。',
   egs=['It was **apparent** that he was tired.','There is **evident** proof of his guilt.','The answer is **obvious**.']),
 dict(type='义', rows=[
   ('ban','禁止；取缔','禁止','正式"明令禁止/取缔"（接活动、物品）'),
   ('forbid','禁止；不准','禁止','（权威）"不许"，较个人/书面')],
   note='ban 多指明令禁止、取缔（正式），forbid 偏权威"不许"（较个人、书面）。',
   tip='**ban** 短促→一刀切"禁令"；for**bid** → 出价前先"不许"。',
   egs=['The city **banned** smoking in parks.','Her parents **forbade** her to stay out late.']),
 dict(type='义', rows=[
   ('bring','带来；促使','带来','朝说话者"带来"'),
   ('take','拿；取；带领','拿','"拿走/带走"'),
   ('fetch','接来；取来','取来','"去取回"（一去一回）')],
   note='bring 指向说话者带来，take 指带走，fetch 指去取回（一去一回）。',
   tip='**bring** → 拿"来"；**take** → 拿"走"；**fetch** → 去"取回"。',
   egs=['Please **bring** your book tomorrow.','Do not forget to **take** your umbrella.','The dog **fetched** the ball.']),
 dict(type='义', rows=[
   ('cure','治疗；治愈','治愈','侧重治愈疾病（宾语多是病/人）'),
   ('heal','痊愈；治愈','治愈','侧重使伤口痊愈、复原（也用于情感）')],
   note='cure 侧重治愈疾病，heal 侧重使伤口痊愈、复原（也用于情感创伤）。',
   tip='**cure** 用药"治好"病；**heal** 伤口慢慢"愈合"。',
   egs=['This medicine will **cure** your cold.','The wound will **heal** in a week.']),
 dict(type='义', rows=[
   ('decrease','减少','减少','侧重数量"下降"'),
   ('reduce','减少；降低','减少','侧重"降低/缩减"（及物，幅度大）')],
   note='都表"减少"：decrease 侧重数量下降，reduce 侧重降低、缩减。',
   tip='de**crease** 数量往下"减"；re**duce** re-=back→"缩减"。',
   egs=['Sales **decreased** by 10%.','We must **reduce** costs.']),
 dict(type='义', rows=[
   ('delay','耽搁；延迟','耽搁','多指"延误/耽搁"（常不如期）'),
   ('postpone','延迟；延期','延迟','"主动改期"（延到以后）')],
   note='delay 多指延误、耽搁（常不如期），postpone 指主动改期、延到以后。',
   tip='de**lay** 躺下→"耽搁"；post**pone** 往后放→"延期"。',
   egs=['The flight was **delayed** by two hours.','They **postponed** the meeting until Friday.']),
]

if __name__ == '__main__':
    apply = '--apply' in __import__('sys').argv
    process(G, apply)
