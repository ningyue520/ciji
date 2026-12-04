# -*- coding: utf-8 -*-
"""档位条逐格色阶验收：
   1) 浅色主题下 1~7 关各截一条档位条，纵向拼成一张对比图
   2) 深色 / 浅蓝各截一张整卡（7 关全亮）
   3) 顺带记录卡片实际背景色，确认已不再随档位变
"""
import sys, time, json, base64, os
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C
from PIL import Image

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
os.makedirs(OUT, exist_ok=True)
c = C()


def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True,
              awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:220]
    return res.get('result', {}).get('value')


def clip_shot(x, y, w, h, path, scale=2):
    r = c.cmd('Page.captureScreenshot', format='png',
              clip={'x': x, 'y': y, 'width': w, 'height': h, 'scale': scale})
    data = r.get('result', {}).get('data') or r.get('data')
    if not data:
        print('  截图失败', json.dumps(r)[:200])
        return False
    open(path, 'wb').write(base64.b64decode(data))
    return True


def set_theme(name):
    return ev("""(()=>{
      document.body.classList.remove('theme-dark','theme-navy','theme-light');
      %s
      return document.body.className;
    })()""" % ("if('%s')document.body.classList.add('%s');" % (name, name) if name else ""))


def set_level(n):
    """让第 1 张卡的档位条亮 n 格，并同步右侧文字"""
    return ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return 'no card';
      const dots=[...card.querySelectorAll('.track-box .dot')];
      dots.forEach((d,i)=>d.classList.toggle('on', i<%d));
      const lb=card.querySelector('.track-box .lbl');
      if(lb) lb.textContent='第%d关 · 轮次%d/7';
      return dots.map(d=>d.classList.contains('on')?'1':'0').join('');
    })()""" % (n, n, n))


def track_rect():
    return ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return null;
      const b=card.querySelector('.track-box');
      if(!b) return null;
      const r=b.getBoundingClientRect();
      return {x:Math.round(r.left)-2, y:Math.round(r.top)-2,
              w:Math.round(r.width)+4, h:Math.round(r.height)+4};
    })()""")


print('== 起点 ==')
print('  hash:', ev('location.hash'))
print('  开始面板:', ev("!!document.getElementById('spStart')"))

# 进记忆会话
if ev("!!document.getElementById('spStart')"):
    ev("document.getElementById('spStart').click()", g=True)
    time.sleep(2.5)
print('  卡片数:', ev("document.querySelectorAll('#deckArea .card').length"))

# ---------- 浅色：1~7 关 ----------
set_theme('')
time.sleep(0.4)
print('== 浅色 7 档（逐格色阶）==')
shots = []
for n in range(1, 8):
    on = set_level(n)
    time.sleep(0.25)
    r = track_rect()
    p = os.path.join(OUT, '_lv_%d.png' % n)
    ok = clip_shot(r['x'], r['y'], r['w'], r['h'], p) if r else False
    print('  第%d关 on=%s rect=%s 图=%s' % (n, on, r, ok))
    if ok:
        shots.append(p)

if len(shots) == 7:
    ims = [Image.open(p) for p in shots]
    w = max(i.width for i in ims)
    gap = 10
    H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    canvas = Image.new('RGB', (w, H), (255, 255, 255))
    y = 0
    for i in ims:
        canvas.paste(i, (0, y))
        y += i.height + gap
    dst = os.path.join(OUT, '验收_档位条7档递进_浅色.png')
    canvas.save(dst)
    print('  拼图:', dst, canvas.size)

# ---------- 卡片底色 ----------
print('== 卡片底色（应三主题各一个固定值）==')
for t in ['', 'theme-dark', 'theme-navy']:
    set_theme(t)
    time.sleep(0.4)
    set_level(7)
    bg = ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      return card?getComputedStyle(card).backgroundColor:'no card';
    })()""")
    print('  %-12s 7关: %s' % (t or '浅色', bg))
    # 降到 1 关，底色应当一模一样
    set_level(1)
    time.sleep(0.2)
    bg1 = ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      return card?getComputedStyle(card).backgroundColor:'no card';
    })()""")
    print('  %-12s 1关: %s  -> %s' % (t or '浅色', bg1, '一致 ✓' if bg == bg1 else '不一致 ✗'))

# ---------- 深色 / 浅蓝整卡 ----------
set_level(7)
for t, fname in [('theme-dark', '验收_档位条7关_深色.png'),
                 ('theme-navy', '验收_档位条7关_浅蓝.png'),
                 ('', '验收_档位条7关_浅色.png')]:
    set_theme(t)
    time.sleep(0.5)
    set_level(7)
    time.sleep(0.3)
    r = c.cmd('Page.captureScreenshot', format='png')
    data = r.get('result', {}).get('data') or r.get('data')
    if data:
        open(os.path.join(OUT, fname), 'wb').write(base64.b64decode(data))
        print('  整卡:', fname)

# 恢复浅色，落到 4 关看中间档
set_theme('')
set_level(4)
time.sleep(0.4)
r = c.cmd('Page.captureScreenshot', format='png')
data = r.get('result', {}).get('data') or r.get('data')
if data:
    open(os.path.join(OUT, '验收_档位条4关_浅色.png'), 'wb').write(base64.b64decode(data))
    print('  整卡: 验收_档位条4关_浅色.png')

c.close()
