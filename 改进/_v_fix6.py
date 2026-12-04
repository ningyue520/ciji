# -*- coding: utf-8 -*-
"""验证 E2：近义词 >5 条折叠（页面版详情）。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

OUT = r"D:/软件实现/单词记忆软件/改进/_shots"
c = C()

def state(tag):
    print("  [%s] 总条数 %s | 折叠区 %s 条 | 隐藏 %s | 高度 %s | 按钮「%s」" % (
        tag,
        c.eval("document.querySelectorAll('.dt2-syn').length"),
        c.eval("(document.querySelector('.dt2-syn-rest')||{children:[]}).children.length"),
        c.eval("(document.querySelector('.dt2-syn-rest')||{hasAttribute:()=>'无'}).hasAttribute('hidden')"),
        c.eval("(()=>{const b=document.querySelector('.dt2-syn-rest');return b?Math.round(b.getBoundingClientRect().height):'无';})()"),
        c.eval("(document.querySelector('[data-synmore]')||{}).textContent")))

c.eval("document.body.classList.remove('theme-dark','theme-navy');document.body.classList.add('theme-light')")
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.6)
print(c.eval("""(()=>{
  let best=null;
  mQueue.forEach(w=>{
    const lw=String(w.word).toLowerCase();
    const n=(WN_SYN[lw]||[]).length;
    if(!best || n>best.n) best={id:w.id, n:n, word:w.word};
  });
  openDetail(best.id);
  return '打开 '+best.word+'（'+best.n+' 条近义词）';
})()"""))
time.sleep(1.5)
state("折叠态")
c.shot(OUT + "/验收_近义词折叠前.png")

c.eval("document.querySelector('[data-synmore]').click()")
time.sleep(0.9)
state("展开后")
c.shot(OUT + "/验收_近义词展开后.png")

c.eval("document.querySelector('[data-synmore]').click()")
time.sleep(0.8)
state("再收起")
c.close()
