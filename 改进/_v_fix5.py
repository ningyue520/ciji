# -*- coding: utf-8 -*-
"""验证 D：亮色/深色下卡片「已收藏」「已手抄」按钮配色（走真实点击）。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.6)

PROBE = """(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return '没有卡片';
  const w=findWord(card.dataset.id);
  const out=[];
  const read=(sel)=>{
    const k=card.querySelector(sel);
    if(!k) return '无';
    const s=getComputedStyle(k);
    return s.color+' / 底 '+s.backgroundColor+' / 字 '+(k.querySelector('span')||{}).textContent;
  };
  out.push('词='+w.word);
  out.push('手抄态 '+read('.tool.hand'));
  out.push('收藏态 '+read('.tool.fav'));
  return out.join(' | ');
})()"""

for theme in ["浅色", "深色", "浅蓝"]:
    if theme == "浅色":
        c.eval("document.body.classList.remove('theme-dark','theme-navy');document.body.classList.add('theme-light')")
    elif theme == "深色":
        c.eval("document.body.classList.remove('theme-light','theme-navy');document.body.classList.add('theme-dark')")
    else:
        c.eval("document.body.classList.remove('theme-light','theme-dark');document.body.classList.add('theme-navy')")
    time.sleep(0.5)
    # 先把这张卡的收藏/手抄都点上（走真实点击路径）
    c.eval("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return;
      const w=findWord(card.dataset.id);
      const f=card.querySelector('.tool.fav'), h=card.querySelector('.tool.hand');
      if(f && !f.classList.contains('saved')) f.click();
      if(h && !h.classList.contains('done')) h.click();
    })()""")
    time.sleep(0.7)
    print("【%s】%s" % (theme, c.eval(PROBE)))
c.close()
