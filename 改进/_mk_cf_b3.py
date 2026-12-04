# -*- coding: utf-8 -*-
"""易混词 batch3：义近同中文组为主。复用 _mk_cf_b1.process（中文取词库校验 + 只增不删双闸）。"""
from _mk_cf_b1 import process

G = [
 dict(type='义', rows=[
   ('aid','帮助；援助','帮助','多指物质/经济援助（较正式）'),
   ('help','帮助；帮忙','帮助','最通用'),
   ('assist','帮助；协助','帮助','侧重"协助/辅助"，常作助手')],
   note='aid 多指物质、经济援助（正式），help 最通用，assist 侧重协助、辅助。',
   tip='**aid** 联想 money→"援助"；as**sist** 站在旁→"协助"。',
   egs=['They sent **aid** to the flood area.','Could you **help** me carry this?','She **assisted** the professor with the research.']),
 dict(type='义', rows=[
   ('aim','目标；瞄准','目标','侧重"瞄准的方向/意图"'),
   ('goal','目标；终点','目标','侧重"要达成的终点/目标"'),
   ('target','目标；靶子','目标','侧重"具体指标/靶子"')],
   note='aim 侧重瞄准的方向、意图，goal 侧重要达成的终点，target 侧重具体指标。',
   tip='**aim** 端枪瞄"准"；**goal** 球门→终"点"；**target** 练靶的"指标"。',
   egs=['His **aim** is to become a doctor.','She finally reached her **goal**.','We hit the sales **target**.']),
 dict(type='义', rows=[
   ('almost','几乎；差不多','几乎','"差一点就…"（接近完成）'),
   ('nearly','几乎；密切地','几乎','"将近/接近某个数"')],
   note='almost 指差一点就…；nearly 指将近某个数；与 no/none/never 连用只用 almost。',
   tip='**almost** = all most→差一点全"几乎"；**nearly** near→"将近"。',
   egs=['I have **almost** finished.','It costs **nearly** 100 yuan.']),
 dict(type='形+音', rows=[
   ('aloud','出声地；大声地','出声','侧重"出声（能被听见）"'),
   ('loud','大声的；高声地','大声','"声音大、响亮"（副词常用 loudly）')],
   note='aloud 侧重出声、能被听见（常配 read/think），loud 指声音大、响亮。',
   tip='a**loud** 加 a→"出声"读；**loud** 就是"大声"。',
   egs=['Please read the text **aloud**.','He spoke in a **loud** voice.']),
 dict(type='义', rows=[
   ('amaze','使吃惊','吃惊','侧重"惊叹、意想不到"'),
   ('astonish','使惊讶','惊讶','侧重"震惊、难以置信"（程度更强）'),
   ('surprise','使惊奇','惊奇','最通用')],
   note='程度 surprise < amaze < astonish；surprise 最通用，amaze 惊叹，astonish 最震惊。',
   tip='a**maze** 像 maze 迷宫→"惊叹"；a**stonish** 像 stone→惊"石"。',
   egs=['Your skill **amazes** me.','The news **astonished** everyone.','It will **surprise** you.']),
 dict(type='义', rows=[
   ('annoy','使恼怒；骚扰','恼怒','"使恼火、打扰"（较轻）'),
   ('irritate','激怒；使发炎','激怒','"刺激、激怒"（或使发炎）')],
   note='annoy 指使恼火、打扰（较轻），irritate 指刺激、激怒（或使发炎）。',
   tip='an**noy** 纠缠→"恼"；irrit**ate** 刺激→"激怒/发炎"。',
   egs=['The noise really **annoys** me.','Smoke **irritates** my eyes.']),
 dict(type='义', rows=[
   ('answer','答案；回答','回答','最通用（回答问题）'),
   ('reply','答复；回答','答复','较正式，"答复、回应"（reply to）')],
   note='answer 最通用，reply 较正式，指答复、回应。',
   tip='**answer** 张口就"答"；re**ply** 回应→"答复"。',
   egs=['Please **answer** my question.','He **replied** to my email.']),
 dict(type='义', rows=[
   ('anticipate','预期；提前','预期','"预料并事先准备"'),
   ('expect','预期；盼望','预期','"期待、认为会发生"')],
   note='anticipate 侧重预料并事先准备，expect 侧重期待、认为会发生。',
   tip='anti**cipate** 提前拿→"预期备好"；ex**pect** 向外看→"期待"。',
   egs=['We **anticipated** the delay and left early.','I **expect** to hear from you.']),
 dict(type='义', rows=[
   ('appropriate','适当的','适当','"得体、合宜"'),
   ('suitable','适当的；相配的','适当','"相配、适合（场合/人）"'),
   ('fit','适宜的；合身','适宜','"合身/胜任"')],
   note='都表"合适"：appropriate 得体合宜，suitable 相称合场合，fit 合身、胜任。',
   tip='ap**propriate** 合"宜"；suit**able** 相配；**fit** 合身/胜任。',
   egs=['Wear clothes **appropriate** for the occasion.','This film is not **suitable** for children.','She is **fit** for the job.']),
 dict(type='义', rows=[
   ('arrange','安排；排列','安排','"安排、整理（具体事务）"'),
   ('organize','组织；有机化','组织','"组织、筹备（活动/机构）"')],
   note='arrange 侧重安排、整理具体事务，organize 侧重组织、筹备活动或机构。',
   tip='ar**range** 排成行→"安排"；**organize** 给机体→"组织"。',
   egs=['I will **arrange** a meeting.','They **organized** a charity event.']),
 dict(type='义', rows=[
   ('artificial','人造的；假的','人造','"仿造、非天然（常含假的）"'),
   ('synthetic','人造的；合成的','人造','"化学合成的"')],
   note='都表"人造"：artificial 仿造、非天然（常含假），synthetic 化学合成。',
   tip='arti**ficial** 靠技艺"仿造"；syn**thetic** 合在一起→"合成"。',
   egs=['This is **artificial** silk.','**Synthetic** fabrics are cheaper.']),
 dict(type='义', rows=[
   ('awkward','笨拙的；棘手的','笨拙','还指"棘手的、难为情的"'),
   ('clumsy','笨拙的；粗陋的','笨拙','侧重"动作笨拙、粗陋"')],
   note='都表"笨拙"：awkward 还指棘手、难为情，clumsy 侧重动作笨拙、粗陋。',
   tip='**awkward** 不顺手→"笨拙/尴尬"；**clumsy** 常绊倒→动作"笨"。',
   egs=['He felt **awkward** at the party.','The **clumsy** boy dropped the plates.']),
 dict(type='形+义', rows=[
   ('abrupt','突然的；唐突的','突然','还指"唐突、陡峭、不连贯"'),
   ('sudden','突然的；意外的','突然','侧重"意外、迅速"')],
   note='都表"突然"：abrupt 还指唐突、陡峭，sudden 侧重意外、迅速。',
   tip='ab**rupt** 断裂→"突然/唐突"；**sudden** 一下就"突然"。',
   egs=['His **abrupt** departure surprised us.','There was a **sudden** change in weather.']),
 dict(type='义', rows=[
   ('adequate','足够的；适当的','足够','"刚够、刚好符合要求"'),
   ('sufficient','足够的；充分的','足够','"充足、绰绰有余"')],
   note='都表"足够"：adequate 刚够、符合要求，sufficient 充足、有余。',
   tip='ad**equate** 等于→刚"够"；suf**ficient** 富余地→"充足"。',
   egs=['His salary is **adequate** for a small family.','We have **sufficient** time.']),
 dict(type='义', rows=[
   ('admire','钦佩；赞美','钦佩','"钦佩、欣赏（才能/成就）"'),
   ('respect','尊敬；尊重','尊敬','"尊敬、敬重（人格/地位）"')],
   note='admire 侧重钦佩、欣赏才能成就，respect 侧重尊敬、敬重人格地位。',
   tip='ad**mire** 像 mirror→"赞美"；re**spect** 回头看→"尊敬"。',
   egs=['I **admire** her courage.','We **respect** our teacher.']),
]

if __name__ == '__main__':
    apply = '--apply' in __import__('sys').argv
    process(G, apply)
