# -*- coding: utf-8 -*-
"""详情页验收：强调色（浅色砖红 / 深色青绿）+ 例句默认 1 条可展开"""
import sys, time, json, base64, os
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
c = C()


def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True,
              awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:220]
    return res.get('result', {}).get('value')


def shot(name):
    r = c.cmd('Page.captureScreenshot', format='png')
    data = r.get('result', {}).get('data') or r.get('data')
    open(os.path.join(OUT, name), 'wb').write(base64.b64decode(data))
    print('  截图', name)


def theme(name):
    return ev("""(()=>{
      document.body.classList.remove('theme-dark','theme-navy','theme-light');
      document.body.classList.add('%s');
      return document.body.className;
    })()""" % name)


# 回到卡片正面
ev("location.hash='#/home'; location.reload()")
time.sleep(4)
print('hash:', ev('location.hash'), ' 开始面板:', ev("!!document.getElementById('spStart')"))
if ev("!!document.getElementById('spStart')"):
    ev("document.getElementById('spStart').click()", g=True)
    time.sleep(2.5)
print('卡片:', ev("(()=>{const d=document.getElementById('deckArea');return d?[...d.children].map(x=>x.className).join(' | '):'-';})()"))

# 点「详情」
print('详情按钮:', ev("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.is-detail)');
  if(!card) return 'no card';
  const t=[...card.querySelectorAll('[data-act]')].map(x=>x.dataset.act);
  return t.join(',');
})()"""))
ev("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.is-detail)');
  const b=card&&card.querySelector('[data-act="detail"]');
  if(b) b.click();
  return !!b;
})()""", g=True)
time.sleep(1.6)
print('is-detail:', ev("!!document.querySelector('#deckArea .card.is-detail')"))
print('单词:', ev("(()=>{const w=document.querySelector('.dt2-word');return w?w.textContent:'-';})()"))

# 强调色
print('== 强调色 ==')
for t, label in [('theme-light', '浅色'), ('theme-dark', '深色'), ('theme-navy', '浅蓝')]:
    theme(t)
    time.sleep(0.5)
    info = ev("""(()=>{
      const root=document.querySelector('.card.is-detail')||document.getElementById('detailWrap');
      const s=getComputedStyle(root);
      const bar=getComputedStyle(document.querySelector('.dt2-sense'),'::before').backgroundColor;
      const hl=document.querySelector('.dt2-en .hl');
      return 'accent='+s.getPropertyValue('--dt-accent').trim()
        +' 竖条='+bar+' 例句高亮='+(hl?getComputedStyle(hl).color:'-')
        +' 卡片底='+getComputedStyle(root).backgroundColor;
    })()""")
    print('  %-4s %s' % (label, info))

# ---- 例句折叠：浅色 ----
theme('theme-light')
time.sleep(0.4)
print('== 例句折叠 ==')
print('  义项数:', ev("document.querySelectorAll('.dt2-sense').length"))
print('  可见例句数 / 折叠区例句数 / 按钮数:', ev("""(()=>{
  const vis=[...document.querySelectorAll('.dt2-sense .dt2-ex')].filter(e=>!e.closest('.dt2-ex-rest')).length;
  const rest=document.querySelectorAll('.dt2-ex-rest .dt2-ex').length;
  const btn=document.querySelectorAll('[data-exmore]').length;
  return vis+' / '+rest+' / '+btn;
})()"""))
print('  第1个按钮文案:', ev("(()=>{const b=document.querySelector('[data-exmore]');return b?b.textContent:'无';})()"))
shot('验收_详情页_例句折叠前_浅色.png')

# 展开
ev("(()=>{const b=document.querySelector('[data-exmore]');if(b)b.click();return true;})()", g=True)
time.sleep(0.7)
print('  展开后 折叠区隐藏?', ev("(()=>{const r=document.querySelector('.dt2-ex-rest');return r?r.hasAttribute('hidden'):'-';})()"))
print('  按钮文案:', ev("(()=>{const b=document.querySelector('[data-exmore]');return b?b.textContent:'无';})()"))
shot('验收_详情页_例句展开后_浅色.png')

# 再收起
ev("(()=>{const b=document.querySelector('[data-exmore]');if(b)b.click();return true;})()", g=True)
time.sleep(0.6)
print('  再收起后 隐藏?', ev("(()=>{const r=document.querySelector('.dt2-ex-rest');return r?r.hasAttribute('hidden'):'-';})()"))

# 深色整页
theme('theme-dark')
time.sleep(0.6)
shot('验收_详情页_深色.png')
theme('theme-light')
time.sleep(0.5)
shot('验收_详情页_浅色.png')
c.close()
