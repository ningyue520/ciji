# -*- coding: utf-8 -*-
"""开屏 demo 的采样音效包 → 改进/音效素材/demo_pack.js

为什么要有这个脚本（2026-10-28 夜，用户第二轮定音效）
-------------------------------------------------------
用户听完 20 条候选后拍了三条：
  · 竹门（浅色）＝ A7「被风吹开的门」#1163，并要「加一丢丢音量」；
  · 机甲（深色）＝ 锁盘那套合成音**保留**，扭完锁之后的门声换成
    B4 工业滑门 #200（滑动/平移那段）→ B5 液压门 #2709（到位后泄气）。
所以 demo 里要放三段真实录音。**不能 fetch**：双击打开时 file:// 的 fetch 会被
CORS 拦死（试听页当年就踩过），所以改成 `<script src>` 加载一个「预先把 mp3
转成 base64」的 js —— 经典 script 标签在 file:// 下是允许的，fetch 不是。
（另一个办法是 base64 直接内联进 HTML，但那会让 demo 里多出三条 20 万字符的长行，
以后 Read/grep 这个文件就没法看了。）

增益不是拍脑袋的：下面 META 里的 rms/peak 是用
`改进/_probe_seg.js`（headless 里 decodeAudioData 后逐窗算 RMS）
在**实际要用的那一段**上量出来的，gain 由「目标 RMS − 实测 RMS」算得。

用法：python 改进/_build_demo_audio.py
      产物 改进/音效素材/demo_pack.js 已在 .gitignore 里（mp3 转的，不入库）。
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '音效素材', 'mixkit')
OUT = os.path.join(HERE, '音效素材', 'demo_pack.js')

# id  : (中文名, 出处编号, 实测 RMS dB, 实测峰值, 目标 RMS dB)
#       目标值 = 这一段在整条混音里应该占的位置，不是"越响越好"。
META = {
    '1163': ('竹门吱呀', 'mixkit #1163 Door creak opened by the wind',
             -16.9, 0.933, -16.9),
    # ↑ 用户要「加一丢丢音量」。试听页那版是按 -20dB 归一化的，这里 −16.9 = unity，
    #   已经比试听页高 3.1dB（听感上「一丢丢」就是 3dB 上下）。再往上源文件就削顶了
    #   （它自己 peak 已经 0.933），所以目标值就定在 unity，靠压缩器兜峰值。
    '200':  ('工业滑门', 'mixkit #200 Industrial metal sliding door',
             -14.0, 1.000, -18.0),      # 源文件自己已经削顶（peak=1.0），压低才不炸
    '2709': ('液压门泄气', 'mixkit #2709 Hydraulic bus door',
             -15.1, 0.707, -18.5),
}


def gain_for(rms_db, peak, target_db):
    g = 10 ** ((target_db - rms_db) / 20.0)
    # 峰值保护：留 0.9 的头，剩下交给 demo 里的压缩器
    g = min(g, 0.94 / peak)
    return round(g, 2)


def main():
    missing = [i for i in META if not os.path.exists(os.path.join(SRC, i + '.mp3'))]
    if missing:
        print('缺素材：', missing)
        print('（mp3 不入库，换机器或重新 clone 后要先把 20 条 mixkit 素材放回 改进/音效素材/mixkit/）')
        return 1

    lines = [
        '/* 开屏 demo 采样音效包 —— 由 改进/_build_demo_audio.py 生成，不要手改。',
        '   来源：Mixkit Free License（App 内可免费商用，不得把原始音频单独再分发）',
        '   https://mixkit.co/free-sound-effects/',
        '   mp3 → base64 内嵌：这样双击 HTML 也能解码，不会被 file:// 的 CORS 拦。',
        '   ⚠ 接进 App 时改成 assets/sfx/*.mp3，不用这个文件。 */',
        'window.SFX_DEMO = {',
    ]
    total = 0
    for sid, (cn, src, rms, peak, target) in META.items():
        raw = open(os.path.join(SRC, sid + '.mp3'), 'rb').read()
        total += len(raw)
        g = gain_for(rms, peak, target)
        b64 = base64.b64encode(raw).decode()
        lines.append('  "%s": {"cn": %s, "src": %s, "gain": %.2f, "rmsDB": %.1f, "peak": %.3f, "b64": "%s"},'
                     % (sid, json.dumps(cn, ensure_ascii=False), json.dumps(src, ensure_ascii=False),
                        g, rms, peak, b64))
        print('  %-6s %-12s %6.0f KB  gain %.2f  (%.1f → %.1f dB)' % (sid, cn, len(raw) / 1024, g, rms, target))
    lines.append('};')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('原始 mp3 %.0f KB → %s %.0f KB' % (total / 1024, os.path.basename(OUT), os.path.getsize(OUT) / 1024))
    return 0


if __name__ == '__main__':
    sys.exit(main())
