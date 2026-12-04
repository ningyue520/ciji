# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C
from PIL import Image
import io, base64

c = C()


def ev(e):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:200]
    return res.get('result', {}).get('value')


def screen():
    r = c.cmd('Page.captureScreenshot', format='png')
    return Image.open(io.BytesIO(base64.b64decode(r['result']['data']))).convert('RGB')


ev("document.body.className='mobile-mode theme-light'")
time.sleep(0.6)
im = screen()
print('截图尺寸:', im.size, 'dpr:', ev('devicePixelRatio'))
for x in (1, 4, 8, 14, 30):
    print('  x=%2d  y=400 色值=%s' % (x, im.getpixel((x * 3, 1200))))
print('元素栈 @(4,400):', ev("""(() => {
  return document.elementsFromPoint(4,400).map(e =>
    e.tagName + '.' + (e.className || '-') + '[' + getComputedStyle(e).backgroundColor + ']').join(' > ');
})()"""))
print('body/html border:', ev("""(() => {
  const b = getComputedStyle(document.body), h = getComputedStyle(document.documentElement);
  return 'body L=' + b.borderLeftWidth + ' ' + b.borderLeftColor + ' / html L=' + h.borderLeftWidth + ' ' + h.borderLeftColor;
})()"""))
print('伪元素 before:', ev("""(() => {
  const out = [];
  [document.body, document.documentElement].forEach(e => {
    const s = getComputedStyle(e, '::before');
    out.push(e.tagName + ' before: w=' + s.width + ' bg=' + s.backgroundColor + ' content=' + s.content);
  });
  return out.join(' ;; ');
})()"""))
im.save(r'D:/软件实现/单词记忆软件/改进/_shots/_tmp_light_full.png')
c.close()
