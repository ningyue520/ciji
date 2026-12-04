# -*- coding: utf-8 -*-
"""截三张验收图：全部单词列表 / 卡片顶栏（撤回箭头+进度）/ 浅色卡片两按钮同橙。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

OUT = r"D:/软件实现/单词记忆软件/改进/_shots"
c = C()

# 1) 全部单词（含 government）
c.eval("document.body.classList.remove('theme-dark','theme-navy');document.body.classList.add('theme-light')")
c.eval("location.hash='#/all'"); time.sleep(1.4)
c.eval("""(()=>{
  const list=document.getElementById('allList');
  const g=[...list.querySelectorAll('.word-row')].find(r=>/government/i.test(r.textContent));
  if(g) g.scrollIntoView({block:'center'});
})()""")
time.sleep(0.8)
c.shot(OUT + "/验收_列宽1.3倍_全部单词.png")
print("列表截图 ok, 滚动位置=", c.eval("document.getElementById('allList').scrollTop"))

# 2) 卡片页顶栏
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.8)
c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return;
  const h=card.querySelector('.tool.hand'), f=card.querySelector('.tool.fav');
  if(h && !h.classList.contains('done')) h.click();
  if(f && !f.classList.contains('saved')) f.click();
})()""")
time.sleep(1.2)
c.shot(OUT + "/验收_顶栏撤回+进度_浅色.png")

# 3) 深色卡片
c.eval("document.body.classList.remove('theme-light','theme-navy');document.body.classList.add('theme-dark')")
time.sleep(0.9)
c.shot(OUT + "/验收_顶栏撤回+进度_深色.png")

print("顶栏:", c.eval("document.getElementById('mhProg').textContent.trim()"))
c.close()
