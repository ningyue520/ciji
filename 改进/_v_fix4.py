# -*- coding: utf-8 -*-
"""验证 C：列宽（全部单词/生词本）+ 顶栏进度跟手 + 亮色手抄色。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()

def measure(page_css_sel, list_sel, label):
    c.eval("location.hash='%s'" % page_css_sel)
    time.sleep(1.2)
    r = c.eval("""(()=>{
      const list=document.querySelector('%s');
      if(!list) return '没有列表容器';
      const host=list.firstElementChild?list.firstElementChild.parentElement:null;
      const rows=[...list.querySelectorAll('.word-row.simple')];
      if(!rows.length) return '列表为空';
      const wc=getComputedStyle(rows[0].parentElement).getPropertyValue('--wc').trim();
      let worst=null, cut=0;
      rows.slice(0,120).forEach(r=>{
        const en=r.querySelector('.word-en'); if(!en) return;
        const over=en.scrollWidth-en.clientWidth;
        if(over>1) cut++;
        const fs=parseFloat(getComputedStyle(en).fontSize);
        if(!worst || fs<worst.fs) worst={fs:fs, t:en.textContent};
      });
      const g=rows.find(r=>/government/i.test(r.textContent));
      let gs='本页没有 government';
      if(g){ const en=g.querySelector('.word-en');
        gs='字号 '+getComputedStyle(en).fontSize+' · 宽 '+en.clientWidth+'/'+en.scrollWidth
           +' · 截断='+(en.scrollWidth>en.clientWidth+1); }
      return '--wc='+wc+' | 行数 '+rows.length+' | 截断 '+cut+' 个 | 最小字号 '
             +worst.fs+'px('+worst.t+') | government: '+gs;
    })()""" % list_sel)
    print("  [%s] %s" % (label, r))

print("【列表列宽】")
measure("#/all", "#allList", "全部单词")
measure("#/wrong", "#wrongList", "生词本")

print("\n【顶栏进度跟手】")
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.6)
print("  会话总数 mSessionTotal =", c.eval("mSessionTotal"), " 队列 =", c.eval("mQueue.length"))
for i in range(4):
    got = c.eval("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return 'no card';
      const b=card.querySelector('[data-act="next"]');
      if(!b) return 'no btn';
      b.click(); return 'ok';
    })()""")
    time.sleep(0.85)
    print("  第%d次 %s → 顶栏 %s / %s / %s  条宽 %s" % (
        i+1, got,
        c.eval("mLearned"),
        c.eval("(document.getElementById('mhLearned')||{}).textContent"),
        c.eval("(document.getElementById('mhDaily')||{}).textContent"),
        c.eval("(document.getElementById('mhBar')||{style:{}}).style.width")))
    print("        百分比文字 =", c.eval("(document.getElementById('mhPct')||{}).textContent"))

print("\n【亮色手抄色】")
c.eval("document.body.classList.remove('theme-dark','theme-navy');document.body.classList.add('theme-light')")
time.sleep(0.4)
r = c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return '没有卡片';
  const id=card.dataset.id;
  const w=findWord(id);
  if(!w) return '找不到词';
  toggleHandwrite(id,true);
  refreshCardDetail(card,w);
  const d=card.querySelector('.tool.done');
  if(!d) return '加了手抄但找不到 .tool.done（词='+w.word+'）';
  const s=getComputedStyle(d);
  return '词='+w.word+' 手抄图标色 '+s.color+' 底 '+s.backgroundColor;
})()""")
print("  ", r)
c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(card){ const w=findWord(card.dataset.id); if(w) cycleMark(card.dataset.id,true),refreshCardDetail(card,w); }
})()""")
time.sleep(0.4)
print("  收藏图标色:", c.eval("""(()=>{
  const k=document.querySelector('#deckArea .card:not(.fly-out) .tool.saved');
  if(!k) return '没有已收藏的卡';
  const s=getComputedStyle(k); return s.color+' / 底 '+s.backgroundColor;
})()"""))
c.close()
