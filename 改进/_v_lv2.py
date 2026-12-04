# -*- coding: utf-8 -*-
"""档位条逐格色阶验收 v2：整屏截图 + 按 dpr 裁剪，避免 clip/scale 的倍率坑"""
import sys, time, json, base64, os
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C
from PIL import Image
import io

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
c = C()


def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True,
              awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:220]
    return res.get('result', {}).get('value')


def screen():
    r = c.cmd('Page.captureScreenshot', format='png')
    data = r.get('result', {}).get('data') or r.get('data')
    return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')


def set_theme(name):
    return ev("""(()=>{
      document.body.classList.remove('theme-dark','theme-navy');
      %s
      return document.body.className;
    })()""" % ("document.body.classList.add('%s');" % name if name else ""))


def set_level(n):
    return ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out):not(.is-detail)');
      if(!card) return 'no card';
      const dots=[...card.querySelectorAll('.track-box .dot')];
      dots.forEach((d,i)=>d.classList.toggle('on', i<%d));
      const lb=card.querySelector('.track-box .lbl');
      if(lb) lb.textContent='第%d关 · 轮次%d/7';
      return dots.map(d=>d.classList.contains('on')?'1':'0').join('');
    })()""" % (n, n, n))


def track_rect():
    return ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out):not(.is-detail)');
      if(!card) return null;
      const b=card.querySelector('.track-box');
      if(!b) return null;
      const r=b.getBoundingClientRect();
      return {x:r.left, y:r.top, w:r.width, h:r.height};
    })()""")


DPR = ev('window.devicePixelRatio')
print('dpr =', DPR, ' 视口 =', ev('[innerWidth, innerHeight]'))

set_theme('')
time.sleep(0.3)
if ev('location.hash') != '#/home' or ev("!!document.querySelector('#deckArea .card.is-detail')"):
    ev("location.hash='#/home'; location.reload()")
    time.sleep(4)
print('  重载后 hash:', ev('location.hash'), ' 开始面板:', ev("!!document.getElementById('spStart')"))
if ev("!!document.getElementById('spStart')"):
    ev("document.getElementById('spStart').click()", g=True)
    time.sleep(2.5)
print('  卡片:', ev("(()=>{const d=document.getElementById('deckArea');return d?[...d.children].map(x=>x.className).join(' | '):'-';})()"))
r = track_rect()
print('档位条 rect =', r)

ims = []
for n in range(1, 8):
    on = set_level(n)
    time.sleep(0.6)
    r = track_rect()          # 每档都重取一次：deck 会定时重建，位置会飘
    im = screen()
    pad = 4
    box = (int((r['x'] - pad) * DPR), int((r['y'] - pad) * DPR),
           int((r['x'] + r['w'] + pad) * DPR), int((r['y'] + r['h'] + pad) * DPR))
    crop = im.crop(box)
    p = os.path.join(OUT, '_lv_%d.png' % n)
    crop.save(p)
    ims.append(crop)
    print('  第%d关 on=%s  y=%d  裁图=%s' % (n, on, int(r['y']), crop.size))

w = max(i.width for i in ims)
H = sum(i.height for i in ims) + 8 * (len(ims) - 1)
canvas = Image.new('RGB', (w, H), (251, 247, 236))
y = 0
for i in ims:
    canvas.paste(i, (0, y))
    y += i.height + 8
dst = os.path.join(OUT, '验收_档位条7档递进_浅色.png')
canvas.save(dst)
print('拼图:', dst, canvas.size)
c.close()
