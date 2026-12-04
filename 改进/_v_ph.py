# -*- coding: utf-8 -*-
"""短语「点开看例句」回归：折叠状态、点击后展开、例句文本。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()
c.eval("openDetail('state')")
time.sleep(1.0)

print("短语条目:", c.eval("document.querySelectorAll('.dt2-ph').length"))
print("可展开(openable):", c.eval("document.querySelectorAll('.dt2-ph.openable').length"))
print("初始已展开:", c.eval("document.querySelectorAll('.dt2-ph.open').length"))
print("初始可见例句:", c.eval("document.querySelectorAll('.dt2-ph.open .dt2-ph-eg').length"))

# 点第一个短语
print("点击:", c.eval("""(()=>{
  const p=document.querySelector('.dt2-ph.openable');
  if(!p) return '没有可展开短语';
  const row=p.querySelector('.dt2-ph-row');
  row.click();
  return '已点 '+row.textContent.replace(/\\s+/g,' ').slice(0,30);
})()"""))
time.sleep(0.5)

print("点击后已展开:", c.eval("document.querySelectorAll('.dt2-ph.open').length"))
eg = c.eval("""(()=>{
  const e=document.querySelector('.dt2-ph.open .dt2-ph-eg');
  return e ? e.textContent.replace(/\\s+/g,' ').trim().slice(0,90) : 'none';
})()""")
print("例句:", eg)

# 再点一次应收起
c.eval("""(()=>{
  const p=document.querySelector('.dt2-ph.open .dt2-ph-row');
  if(p) p.click();
})()""")
time.sleep(0.4)
print("再点收起后已展开:", c.eval("document.querySelectorAll('.dt2-ph.open').length"))

# 滚动到短语区截图
c.eval("""(()=>{
  const a=document.querySelector('.dt2-ph');
  if(a){ a.scrollIntoView(); }
})()""")
time.sleep(0.5)
c.eval("document.body.className='theme-light mobile-mode'")
time.sleep(0.3)
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/ph_collapsed.png")
# 展开两个
c.eval("""(()=>{
  const ps=[...document.querySelectorAll('.dt2-ph.openable')].slice(0,2);
  ps.forEach(p=>{ if(!p.classList.contains('open')) p.querySelector('.dt2-ph-row').click(); });
})()""")
time.sleep(0.5)
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/ph_open.png")
print("截图已存")
c.close()
