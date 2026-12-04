# -*- coding: utf-8 -*-
"""点若干次「认识」，截顶栏进度条真正在走的图。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

OUT = r"D:/软件实现/单词记忆软件/改进/_shots"
c = C()
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.6)
c.eval("document.body.classList.remove('theme-dark','theme-navy');document.body.classList.add('theme-light')")

for i in range(14):
    c.eval("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return;
      const b=card.querySelector('[data-act="next"]'); if(b) b.click();
    })()""")
    time.sleep(0.55)

time.sleep(0.8)
print("顶栏:", c.eval("document.getElementById('mhProg').textContent.replace(/\\s+/g,' ').trim()"))
c.shot(OUT + "/验收_顶栏进度在走_浅色.png")
c.eval("document.body.classList.remove('theme-light');document.body.classList.add('theme-dark')")
time.sleep(0.9)
c.shot(OUT + "/验收_顶栏进度在走_深色.png")
print("深色 top bar 色:", c.eval("getComputedStyle(document.getElementById('mhBar')).backgroundColor"))
c.close()
