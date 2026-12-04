# -*- coding: utf-8 -*-
"""开屏音效试听页的数据包生成器

原始 mp3 在 改进/音效素材/mixkit/（按 Mixkit 的 sfx id 命名）。
仓库里 *.mp3 是不入库的，所以 sfx_pack.js 也不入库（它是派生产物）。
换机器后先跑这个脚本，试听页才能用：

    python 改进/_build_sfx_pack.py

META 里每一行 = (sfx id, 中文名, 英文原名, head 起点秒, 建议长度秒, 响度补偿增益, 备注)
head / len / gain 是 2026-10-28 用改进/_probe_sfx.js 在真视口里量的：
  head = 开头静音长度（播放时跳过）
  len  = 去掉首尾静音后的有效长度（超过开屏时长由页面按 CUT=2.25s 再裁）
  gain = min(10^((-20-rmsDB)/20), 0.94/peak)，把每条拉到同一个听感水平
换素材必须重新量，不能拍脑袋填。

来源：Mixkit Free License，可在 App 内免费商用，不得把音频文件本身单独再分发。
"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '音效素材', 'mixkit')
OUT = os.path.join(HERE, '音效素材', 'sfx_pack.js')

GROUPS = {
    'ink':  ['195', '199', '190', '193', '189', '203', '1163', '3157', '188', '1924'],
    'tech': ['2527', '183', '1534', '200', '2709', '201', '2856', '2858', '1637', '187'],
}

META = {
    # id:  (中文名, 英文原名, head, len, gain, 备注)
    '195':  ('经典吱呀',   'Creaky door open',              0.11, 1.98, 0.98, '一扇旧木门被推开，最标准的一声吱呀。'),
    '199':  ('开+关整套',  'Creaking door open and close',  0.09, 2.40, 0.96, '开门接关门，开屏只用前半段。'),
    '190':  ('阴森木门',   'Scary wooden door opening',     0.12, 3.18, 1.60, '带一点低频压迫感，气场最足。'),
    '193':  ('古寺大门',   'Old church door open',          0.13, 1.70, 1.33, '厚重还有回声，最贴书院竹门。'),
    '189':  ('木门关上',   'Creaky closing wood door',      0.10, 2.23, 0.74, '吱呀收在尾部，像门合上的最后一下。'),
    '203':  ('轻旧木门',   'Creaking public toilet door',   0.01, 3.20, 0.95, '轻一点的旧门，不吵。'),
    '1163': ('被风吹开',   'Door creak opened by the wind', 0.11, 3.63, 1.01, '慢悠悠，像风把门推开了。'),
    '3157': ('木头干刮',   'Creaky wooden scrap',           0.41, 1.36, 1.21, '干的木料刮擦，短、不黏。'),
    '188':  ('木滑门',     'Wooden sliding door',           0.10, 2.61, 1.25, '不是吱呀，是推拉——另一种味道。'),
    '1924': ('门闩咔',     'Gate latch click',              0.13, 0.30, 2.83, '只有 0.3 秒的一声咔，最干脆。'),

    '2527': ('科幻气闸',   'Sci fi futuristic door open',   0.98, 1.17, 3.73, '最科幻的一声，像空间站气闸。'),
    '183':  ('未来门',     'Futuristic door open',          0.05, 0.77, 1.29, '短促电子，开门即走。'),
    '1534': ('金属滑门',   'Metallic door sliding',         0.02, 2.56, 0.79, '轨道上滑过去，机械感强。'),
    '200':  ('工业滑门',   'Industrial metal sliding door', 0.00, 2.45, 0.57, '更重更粗糙的厂房门。'),
    '2709': ('液压门',     'Hydraulic bus door',            0.10, 1.53, 0.64, '液压顶开的味道，一声到位。'),
    '201':  ('铁门砸上',   'Prison metal door close',       0.00, 1.50, 1.04, '硬、短、有金属余振。'),
    '2856': ('齿轮锁',     'Gear lock sound',               0.04, 0.54, 1.00, '锁舌咬合，短脆。'),
    '2858': ('金属锁扣',   'Gear metallic lock sound',      0.01, 0.31, 1.05, '极短的一下锁扣。'),
    '1637': ('高铁门开',   'Train door open',               0.12, 2.32, 1.64, '气动+机械，现代门。'),
    '187':  ('木门铁锁',   'Old medieval door lock',        0.13, 3.21, 1.57, '吱呀里带着铁锁扣，古味最重。'),
}

HEAD = '''/* 开屏音效素材包 —— 试听页专用（派生产物，不入库）
  由 改进/_build_sfx_pack.py 生成，别手改。
  原始 mp3 在 改进/音效素材/mixkit/，来源 Mixkit Free License
  （App 内免费商用可以，不得把音频文件本身单独再分发）。
  这里把 mp3 转成 base64 内嵌，双击 HTML 就能解码，不会被 file:// 的 CORS 拦。
  真正接进 App 时改成 assets 里的 mp3 文件，不要用这段。 */
window.SFX_PACK = {
'''

def main():
    ids = GROUPS['ink'] + GROUPS['tech']
    missing = [i for i in ids if not os.path.exists(os.path.join(SRC, i + '.mp3'))]
    if missing:
        print('缺 mp3：' + ', '.join(missing))
        print('  目录：' + SRC)
        return 1

    lines, total = [HEAD], 0
    for sid in ids:
        cn, en, head, ln, gain, note = META[sid]
        raw = open(os.path.join(SRC, sid + '.mp3'), 'rb').read()
        total += len(raw)
        lines.append('"%s": {"cn":%s,"en":%s,"head":%s,"len":%s,"gain":%s,"note":%s,"b64":"%s"},'
                     % (sid, json.dumps(cn, ensure_ascii=False), json.dumps(en),
                        head, ln, gain, json.dumps(note, ensure_ascii=False),
                        base64.b64encode(raw).decode()))
    lines.append('};')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
    print('原始 mp3 合计 %.0f KB' % (total / 1024.0))
    print('写出 %s  %.0f KB' % (OUT, os.path.getsize(OUT) / 1024.0))
    print('条目 %d（竹门 %d + 机甲 %d）' % (len(ids), len(GROUPS['ink']), len(GROUPS['tech'])))
    return 0

if __name__ == '__main__':
    sys.exit(main())
