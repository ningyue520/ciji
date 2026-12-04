# -*- coding: utf-8 -*-
"""整卡验收：三主题各一张（7 关），浅色再补一张 4 关看中间过渡"""
import sys, time, json, base64, os, io
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C
from PIL import Image

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
c = C()


def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True,
              awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:200]
    return res.get('result', {}).get('value')


def shot(path):
    r = c.cmd('Page.captureScreenshot', format='png')
    data = r.get('result', {}).get('data') or r.get('data')
    open(path, 'wb').write(base64.b64decode(data))
    return path


def set_theme(name):
    return ev("""(()=>{
      document.body.classList.remove('theme-dark','theme-navy','theme-light');
      document.body.classList.add('%s');
      return document.body.className;
    })()""" % name)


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


# 回到干净状态
ev("location.hash='#/home'; location.reload()")
time.sleep(4)
print('hash:', ev('location.hash'), ' 开始面板:', ev("!!document.getElementById('spStart')"))
if ev("!!document.getElementById('spStart')"):
    ev("document.getElementById('spStart').click()", g=True)
    time.sleep(2.5)
print('卡片:', ev("(()=>{const d=document.getElementById('deckArea');return d?[...d.children].map(x=>x.className).join(' | '):'-';})()"))

for theme, lv, fname in [('theme-light', 7, '验收_档位条7关_浅色.png'),
                         ('theme-light', 4, '验收_档位条4关_浅色.png'),
                         ('theme-dark', 7, '验收_档位条7关_深色.png'),
                         ('theme-navy', 7, '验收_档位条7关_浅蓝.png')]:
    set_theme(theme)
    time.sleep(0.5)
    on = set_level(lv)
    time.sleep(0.7)
    bg = ev("(()=>{const c=document.querySelector('#deckArea .card:not(.fly-out):not(.is-detail)');return c?getComputedStyle(c).backgroundColor:'-';})()")
    shot(os.path.join(OUT, fname))
    print('  %-22s on=%s 卡片底=%s' % (fname, on, bg))

# 三主题下 7 档的颜色都记一遍，确认色阶生效（不只看图）
print('== 格子的计算样式（第1/3/5/7 格）==')
for theme in ['theme-light', 'theme-dark', 'theme-navy']:
    set_theme(theme)
    set_level(7)
    time.sleep(0.4)
    row = ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out):not(.is-detail)');
      const d=[...card.querySelectorAll('.track-box .dot')];
      return d.map(x=>getComputedStyle(x).backgroundImage.replace(/linear-gradient\\(|\\)/g,'').split(',').slice(0,2).join('→')).join(' | ');
    })()""")
    print('  %-12s %s' % (theme.replace('theme-', ''), row))

set_theme('theme-light')
set_level(7)
c.close()
