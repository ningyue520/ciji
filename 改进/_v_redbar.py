# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C

c = C()


def ev(e):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:200]
    return res.get('result', {}).get('value')


ev("document.body.className='mobile-mode theme-light'")
time.sleep(0.5)
print('主题:', ev('document.body.className'))
print('左侧竖条候选:')
print(ev("""(() => {
  const out = [];
  document.querySelectorAll('*').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.left < 12 && r.width > 0 && r.width < 24 && r.height > 80) {
      const s = getComputedStyle(e);
      out.push(e.tagName + '.' + e.className + ' | ' + Math.round(r.left) + ',' + Math.round(r.top)
        + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)
        + ' bg=' + s.backgroundColor + ' img=' + (s.backgroundImage || '-').slice(0, 30));
    }
  });
  return out.join(' ;; ');
})()"""))
print('body bg:', ev("getComputedStyle(document.body).backgroundColor + ' / ' + getComputedStyle(document.body).backgroundImage.slice(0,60)"))
# 卡片左边距
print('卡片 rect:', ev("""(() => {
  const c = document.querySelector('#deckArea .card:not(.is-detail)');
  const r = c.getBoundingClientRect();
  const p = c.parentElement;
  return Math.round(r.left) + '..' + Math.round(r.right) + ' , parent=' + p.tagName + '.' + p.className + ' bg=' + getComputedStyle(p).backgroundColor;
})()"""))
c.close()
