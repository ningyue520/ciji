# -*- coding: utf-8 -*-
# b25: 异序词（anagram，字母完全一样顺序不同）第一批，用户点名认可的类型
import sys, os, io, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mk_cf_b1 as B

# 异序词组常含超纲词（slate/glean/mane 等不在 gk/cet4/cet6/ky 四书），
# 把校验库扩容为全词库（只会更严：更多词要过中文校验；超纲词已打第5元素标记）
def _full_lib():
    raw = io.open(B.WB, encoding='utf-8').read()
    books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
    info = {}
    for tag, es in books.items():
        for e in es:
            w = e['word'].lower()
            if w not in info:
                info[w] = B.norm(' '.join(m.get('text', '') for m in e.get('meanings', [])))
    return info
B.load_lib = _full_lib
from _mk_cf_b1 import process

T = '序'
SRC = '词库异序词候选 + AI整理'

G = [
 dict(type=T, src=SRC, rows=[('mate', '配偶', '配偶', 'n.. 配偶, 对手, 助手, (象棋)将死'), ('meat', '肉', '肉', 'n.. 肉, 餐, 食物'), ('tame', '驯服的', '驯服的', 'a.. 驯服的, 柔顺的, 被开垦的, 顺从的, 乏味的, 平淡的'), ('team', '队', '队', 'n.. 队, 组')],
   note='四个词字母完全相同（m-a-t-e 重排）：mate"配偶、搭档"、meat"肉"、tame"驯服的"、team"队、协作"。',
   tip='m**a**te 配→配偶；m**e**at 肉→肉；t**a**me 驯→驯服的；t**e**am 队→队。',
   egs=['The **mate** of the swan stayed close.', 'Do you eat **meat**?', 'The bird is quite **tame**.', 'Our **team** won the game.']),
 dict(type=T, src=SRC, rows=[('least', '最少', '最少', 'n.. 最少, 最小, 最小限度'), ('slate', '板岩', '板岩', 'n.. 板岩；石板 /', 1), ('stale', '陈旧的', '陈旧的', 'n.. 尿'), ('steal', '偷窃', '偷窃', 'vt.. 剽窃；偷偷地做；偷窃；vi. 窃取；偷偷地行动；[棒球]偷垒；n. [口]偷窃；便宜货；偷垒；[篮球]断球')],
   note='四个词字母完全相同（l-e-a-s-t 重排）：least"最少"、slate"石板"、stale"陈旧的"、steal"偷窃"。',
   tip='l**ea**st 少→最少；sl**a**te 岩→板岩；st**a**le 陈→陈旧的；st**ea**l 偷→偷窃。',
   egs=['Choose the **least** expensive one.', 'The roof is made of **slate**.', 'The bread went **stale**.', 'Someone tried to **steal** my bag.']),
 dict(type=T, src=SRC, rows=[('dare', '敢', '敢', 'n.. 挑战, 挑动, 大胆'), ('dear', '亲爱的', '亲爱的', 'n.. 亲爱的人'), ('read', '读', '读', 'v.. 读, 阅读, 理解')],
   note='三个词字母完全相同（d-a-r-e 重排）：dare"敢"、dear"亲爱的、昂贵的"、read"读"。',
   tip='d**a**re 敢→敢；d**ea**r 爱→亲爱的；r**ea**d 读→读。',
   egs=['I **dare** not jump.', 'She is a **dear** friend.', 'I **read** before bed.']),
 dict(type=T, src=SRC, rows=[('diet', '日常饮食', '日常饮食', 'n.. 日常饮食, 议会'), ('edit', '编辑', '编辑', 'vt.. 编辑, 编校, 修订, 剪辑'), ('tide', '潮汐', '潮汐', 'n.. 潮, 潮汐, 趋势, 潮流, 涨潮, 高潮')],
   note='三个词字母完全相同（d-i-e-t 重排）：diet"日常饮食、节食"、edit"编辑"、tide"潮汐、潮流"。',
   tip='d**i**et 食→日常饮食；**e**dit 编→编辑；t**i**de 潮→潮汐。',
   egs=['A balanced **diet** keeps you fit.', 'Please **edit** this photo.', 'The **tide** is coming in.']),
 dict(type=T, src=SRC, rows=[('emit', '发出', '发出', 'vt.. 发出, 放射, 发表(意见等), 散发, 发行'), ('item', '项目', '项目', 'n.. 项目, 条款, 一则, 项'), ('mite', '螨虫', '螨虫', 'n.. 螨虫，小虫， 极小量，小孩', 1), ('time', '时间', '时间', 'n.. 时间, 时侯, 时机, 时期, 期限, 次数, 节拍, 暂停, 规定时间')],
   note='四个词字母完全相同（i-t-e-m 重排）：emit"发出、放射"、item"项目、条款"、mite"小虫、螨"、time"时间"。',
   tip='**e**mit 发→发出；**i**tem 项→项目；m**i**te 虫→螨虫；t**i**me 时→时间。',
   egs=['The lamp **emits** warm light.', 'The first **item** on the list.', 'Dust **mites** cause allergies.', '**Time** flies.']),
 dict(type=T, src=SRC, rows=[('enlist', '征募', '征募', 'vt.. 征募, 参与, 谋取'), ('listen', '听', '听', 'vi.. 听, 倾听, 听从'), ('silent', '沉默的', '沉默的', 'a.. 沉默的, 安静的, 无声的, 静止的')],
   note='三个词字母完全相同：enlist"征募、从军"、listen"听"、silent"沉默的"——拼写只看字母顺序。',
   tip='en**list** 募→征募；**listen** 听→听；**silent** 默→沉默的。',
   egs=['He decided to **enlist** in the army.', 'I **listen** to music every day.', 'The classroom went **silent**.']),
 dict(type=T, src=SRC, rows=[('evil', '邪恶', '邪恶', 'n.. 邪恶, 不幸, 罪恶'), ('live', '活的', '活的', 'a.. 活的, 生动的, 精力充沛的, 实况转播的'), ('veil', '面纱', '面纱', 'n.. 面纱, 面罩, 借口, 幕, 帐, 遮蔽物'), ('vile', '卑鄙的', '卑鄙的', 'adj.. 卑鄙的，邪 恶的，糟糕的', 1)],
   note='四个词字母完全相同：evil"邪恶"、live"活的、居住"、veil"面纱、遮蔽"、vile"卑鄙的、恶劣的"。',
   tip='**e**vil 邪→邪恶；l**i**ve 活→活的；v**ei**l 纱→面纱；v**ile** 鄙→卑鄙的。',
   egs=['The fight between good and **evil** never ends.', 'The show will be broadcast **live**.', 'The bride wore a white **veil**.', 'What a **vile** smell!']),
 dict(type=T, src=SRC, rows=[('flow', '流动', '流动', 'n.. 流程, 流动, 流量, 洋溢, 泛滥, 涨潮'), ('fowl', '家禽', '家禽', 'n.. 鸟, 飞禽, 家禽'), ('wolf', '狼', '狼', 'n.. 狼, 残忍贪婪之人, 极度穷困')],
   note='三个词字母完全相同：flow"流动"、fowl"飞禽、家禽"、wolf"狼"——中间字母 f/l/o/w 重排。',
   tip='**fl**ow 流→流动；**f**owl 禽→家禽；**w**olf 狼→狼。',
   egs=['The river **flows** to the sea.', 'They keep chickens and other **fowl**.', 'A **wolf** howled at night.']),
 dict(type=T, src=SRC, rows=[('mane', '鬃毛', '鬃毛', 'n.. 鬃毛，长发', 1), ('mean', '平均的', '平均的', 'a.. 低劣的, 卑贱的, 简陋的, 吝啬的, 惭愧的, 平均的, 中间的, 普通的'), ('name', '名字', '名字', 'n.. 名字, 名称, 姓名, 名义, 名誉, 文件名')],
   note='三个词字母完全相同（m-a-n-e 重排）：mane"鬃毛"、mean"意思是、平均的、吝啬的"、name"名字"。',
   tip='m**a**ne 鬃→鬃毛；m**e**an 意→平均的；n**a**me 名→名字。',
   egs=['The horse has a golden **mane**.', 'What does this word **mean**?', 'Write your **name** here.']),
 dict(type=T, src=SRC, rows=[('angel', '天使', '天使', 'n.. 天使, 守护神, 善人'), ('angle', '角度', '角度', 'n.. 角, 角度, 角落'), ('glean', '收集', '收集', 'v.. 拾穗；', 1)],
   note='三个词字母完全相同：angel"天使"、angle"角、角度、钓鱼"、glean"拾穗、（零散）收集"。',
   tip='**ang**el 天→天使；**angl**e 角→角度；gl**ean** 拾→收集。',
   egs=['She is an **angel** to the children.', 'A right **angle** is ninety degrees.', 'Reporters **glean** facts from many sources.']),
 dict(type=T, src=SRC, rows=[('are', 'be 的现在时复数或第二人称单数形式', 'be 的现在时复数或第二人称单数形式', 'v.. be 的现在时复数或第二人称单数形式'), ('ear', '耳朵', '耳朵', 'n.. 耳朵, 倾听, 听觉, 穗'), ('era', '时代', '时代', 'n.. 时代, 纪元, 时期')],
   note='三个词字母完全相同（a-r-e 重排）：are 是 be 的复数现在时、ear"耳朵"、era"时代、纪元"。',
   tip='**ar**e 是→be 的现在时复数或第二人称单数形式；**e**ar 耳→耳朵；**e**ra 代→时代。',
   egs=['They **are** good friends.', 'An **ear** infection kept him home.', 'A new **era** has begun.']),
 dict(type=T, src=SRC, rows=[('art', '艺术', '艺术', 'n.. 艺术, 人文科学, 技术, 巧妙, 诡计, 美术'), ('rat', '鼠', '鼠', 'n.. 鼠, 卑鄙的人, 破坏者, 变节者'), ('tar', '焦油', '焦油', 'n.. 焦油, 柏油, 水手')],
   note='三个词字母完全相同（a-r-t 重排）：art"艺术、美术"、rat"老鼠"、tar"焦油、柏油"。',
   tip='**a**rt 艺→艺术；r**a**t 鼠→鼠；t**a**r 柏→焦油。',
   egs=['She studies modern **art**.', 'A **rat** ran across the floor.', 'Hot **tar** sealed the road.']),
 dict(type=T, src=SRC, rows=[('apt', '易于的', '易于的', 'a.. 有...倾向的, 易于的, 恰当的, 聪明的'), ('pat', '轻拍', '轻拍', 'n.. 轻拍'), ('tap', '轻打', '轻打', 'n.. 轻打, 水龙头')],
   note='三个词字母完全相同（a-p-t 重排）：apt"易于……的、恰当的"、pat"轻拍"、tap"轻敲、水龙头"。',
   tip='**a**pt 恰→易于的；p**a**t 拍→轻拍；t**a**p 敲→轻打。',
   egs=['That was an **apt** remark.', 'She gave the dog a **pat**.', 'A **tap** at the door woke him.']),
 dict(type=T, src=SRC, rows=[('acre', '英亩', '英亩', 'n.. 英亩'), ('care', '小心', '小心', 'n.. 小心, 照料, 忧虑'), ('race', '赛跑', '赛跑', 'n.. 种族, 人种, 赛跑, 比赛, 急流, 人类, 同道, 姜根')],
   note='三个词字母完全相同（a-c-r-e 重排）：acre"英亩"、care"小心、照料"、race"赛跑、种族"。',
   tip='**a**cre 亩→英亩；c**are** 心→小心；r**ace** 赛→赛跑。',
   egs=['They own ten **acres** of land.', 'Take **care** on the ice.', 'He won the 100-meter **race**.']),
 dict(type=T, src=SRC, rows=[('pare', '削皮', '削皮', 'v.. 削皮；削减； 修剪', 1), ('pear', '梨子', '梨子', 'n.. 梨子, 梨树, 梨木'), ('reap', '收割', '收割', 'vt.. 收割, 收获, 获得')],
   note='三个词字母完全相同（a-p-e-r 重排）：pare"削皮、削减"、pear"梨"、reap"收割、获得"。',
   tip='p**are** 削→削皮；p**ear** 梨→梨子；r**eap** 收→收割。',
   egs=['**Pare** the apple before eating.', 'The **pear** is sweet and juicy.', 'Farmers **reap** the wheat in summer.']),
 dict(type=T, src=SRC, rows=[('ache', '疼痛', '疼痛', 'n.. 疼痛'), ('each', '每个', '每个', 'a.. 每个, 每一')],
   note='两个词字母完全相同（a-c-h-e 重排）：ache"疼痛"、each"每个、各自"。',
   tip='**a**che 疼→疼痛；**e**ach 每→每个。',
   egs=['My head **aches** badly.', '**Each** student got a book.']),
 dict(type=T, src=SRC, rows=[('act', '行动', '行动', 'n.. 行动, 行为, 幕, 法案'), ('cat', '猫', '猫', 'n.. 猫, 恶妇')],
   note='两个词字母完全相同（a-c-t 重排）：act"行动、表演、法案"、cat"猫"。',
   tip='**a**ct 行→行动；c**a**t 猫→猫。',
   egs=['Think before you **act**.', 'The **cat** sleeps all day.']),
 dict(type=T, src=SRC, rows=[('agree', '同意', '同意', 'vi.. 同意, 赞成, 应允, 适合'), ('eager', '热心的', '热心的', 'a.. 热心的, 渴望的, 热望的')],
   note='两个词字母完全相同：agree"同意、赞成"、eager"渴望的、热心的"。',
   tip='**agr**ee 同→同意；**eag**er 热→热心的。',
   egs=['I **agree** with you.', 'The children were **eager** to start.']),
 dict(type=T, src=SRC, rows=[('alloy', '合金', '合金', 'n.. 合金'), ('loyal', '忠诚的', '忠诚的', 'a.. 忠诚的, 忠实的, 忠贞的')],
   note='两个词字母完全相同：alloy"合金"、loyal"忠诚的、忠实的"。',
   tip='**a**lloy 合→合金；l**oyal** 忠→忠诚的。',
   egs=['Brass is an **alloy** of copper and zinc.', 'He stayed **loyal** to his friends.']),
 dict(type=T, src=SRC, rows=[('amid', '在其间', '在其间', 'prep.. 在其间, 在其中'), ('maid', '女仆', '女仆', 'n.. 少女, 未婚女子, 女仆')],
   note='两个词字母完全相同：amid"在其中、在其间"（较正式）、maid"少女、女仆"。',
   tip='**a**mid 间→在其间；m**ai**d 仆→女仆。',
   egs=['Wild flowers grew **amid** the ruins.', 'The hotel **maid** cleaned the room.']),
 dict(type=T, src=SRC, rows=[('ant', '蚂蚁', '蚂蚁', 'n.. 蚂蚁'), ('tan', '黄褐色', '黄褐色', 'n.. 黄褐色, 鞣料, 马戏团')],
   note='两个词字母完全相同（a-n-t 重排）：ant"蚂蚁"、tan"黄褐色、晒黑"。',
   tip='**a**nt 蚁→蚂蚁；t**a**n 褐→黄褐色。',
   egs=['**Ants** got into the sugar.', 'She got a **tan** at the beach.']),
 dict(type=T, src=SRC, rows=[('arc', '弧', '弧', 'n.. 弧, 弧形, 弓形, 弧光'), ('car', '汽车', '汽车', 'n.. 汽车, 客车')],
   note='两个词字母完全相同（a-r-c 重排）：arc"弧、弧形"、car"汽车"。',
   tip='**a**rc 弧→弧；c**a**r 车→汽车。',
   egs=['A rainbow forms a perfect **arc**.', 'He drives an electric **car**.']),
 dict(type=T, src=SRC, rows=[('artist', '艺术家', '艺术家', 'n.. 艺术家, 画家'), ('strait', '海峡', '海峡', 'n.. 海峡, 困境')],
   note='两个词字母完全相同：artist"艺术家、画家"、strait"海峡"（也作形容词"狭窄的、困难的"）。',
   tip='**a**rtist 画→艺术家；str**ait** 峡→海峡。',
   egs=['She is a well-known **artist**.', 'Ships pass through the **strait** every day.']),
 dict(type=T, src=SRC, rows=[('ashore', '在岸上', '在岸上', 'adv.. 向岸, 在岸上'), ('hoarse', '沙哑的', '沙哑的', 'a.. 沙哑的, 嘶哑的')],
   note='两个词字母完全相同：ashore"向岸、在岸上"、hoarse"（嗓音）沙哑的"。',
   tip='**a**shore 岸→在岸上；h**oarse** 哑→沙哑的。',
   egs=['The wave washed them **ashore**.', 'He had a **hoarse** voice from shouting.']),
 dict(type=T, src=SRC, rows=[('auction', '拍卖', '拍卖', 'n.. 拍卖'), ('caution', '小心', '小心', 'n.. 小心, 慎重, 警示')],
   note='两个词字母完全相同：auction"拍卖"、caution"小心、警告"。',
   tip='**au**ction 拍→拍卖；c**au**tion 慎→小心。',
   egs=['The painting was sold at **auction**.', 'Proceed with **caution**.']),
 dict(type=T, src=SRC, rows=[('aunt', '姑妈', '姑妈', 'n.. 阿姨, 姨妈, 舅妈, 姑妈, 伯母'), ('tuna', '金枪鱼', '金枪鱼', 'n.. 金枪鱼, 金枪鱼肉')],
   note='两个词字母完全相同：aunt"姑妈、姨妈"、tuna"金枪鱼"。',
   tip='**a**unt 姑→姑妈；t**u**na 鱼→金枪鱼。',
   egs=['My **aunt** lives in Beijing.', 'I had a **tuna** sandwich.']),
 dict(type=T, src=SRC, rows=[('baker', '面包师', '面包师', 'n.. 面包师', 1), ('brake', '刹车', '刹车', 'n.. 刹车, 阻碍, 丛林'), ('break', '打破', '打破', 'n.. 休息, 中断, 破裂处, 绝交, 破晓, 突变')],
   note='三个词字母完全相同：baker"面包师"、brake"刹车"、break"打破、休息"。',
   tip='b**a**ker 包→面包师；br**a**ke 刹→刹车；br**ea**k 破→打破。',
   egs=['The **baker** gets up at five.', 'He hit the **brake** hard.', 'Be careful not to **break** the glass.']),
 dict(type=T, src=SRC, rows=[('beard', '胡须', '胡须', 'n.. 胡须'), ('bread', '面包', '面包', 'n.. 面包, 生计, 食物')],
   note='两个词字母完全相同：beard"胡须"、bread"面包、生计"。',
   tip='b**ea**rd 胡→胡须；br**ea**d 包→面包。',
   egs=['The old man has a long **beard**.', 'He earns his daily **bread**.']),
 dict(type=T, src=SRC, rows=[('below', '在下面', '在下面', 'prep.. 在下面'), ('bowel', '肠', '肠', 'n.. 肠, 内脏, 内部'), ('elbow', '手肘', '手肘', 'n.. 手肘, 弯头, 扶手')],
   note='三个词字母完全相同：below"在下面"、bowel"肠"、elbow"手肘、弯头"。',
   tip='b**e**low 下→在下面；b**ow**el 肠→肠；**el**bow 肘→手肘。',
   egs=['The kitchen is directly **below**.', '**Bowel** habits change with diet.', 'He hurt his **elbow** playing tennis.']),
 dict(type=T, src=SRC, rows=[('blow', '吹', '吹', 'n.. 吹, 打击, 殴打, 花开'), ('bowl', '碗', '碗', 'n.. 碗, 木球, 大酒杯')],
   note='两个词字母完全相同（b-l-o-w 重排）：blow"吹、打击"、bowl"碗、木球"。',
   tip='bl**o**w 吹→吹；b**ow**l 碗→碗。',
   egs=['The wind **blows** from the north.', 'A **bowl** of rice, please.']),
]

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    process(G, apply)
