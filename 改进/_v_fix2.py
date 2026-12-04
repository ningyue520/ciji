# -*- coding: utf-8 -*-
"""验证 A：列宽 / 顶栏实时刷新 / 卡片详情里点收藏不跳回。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()

# ---------- 1. 列表列宽 ----------
c.eval("location.hash='#/all'")
time.sleep(1.8)
print("【列表列宽】--wc =", c.eval("""(()=>{
  const h=document.querySelector('.word-row.simple');
  if(!h) return '无列表行';
  return h.parentElement.style.getPropertyValue('--wc')+' / 实际 '+Math.round(h.children[0].getBoundingClientRect().width);
})()"""))
print("  government:", c.eval("""(()=>{
  const rows=[...document.querySelectorAll('.word-row.simple')];
  for(const r of rows){
    const en=r.querySelector('.word-en');
    if(en && en.textContent.trim().toLowerCase()==='government'){
      return '字号 '+getComputedStyle(en).fontSize+' · 宽 '+en.clientWidth+'/'+en.scrollWidth+' · 截断='+(en.scrollWidth>en.clientWidth+1);
    }
  }
  return '本页无此词（'+rows.length+' 行）';
})()"""))
print("  前 80 行截断数:", c.eval("""(()=>{
  const rows=[...document.querySelectorAll('.word-row.simple')].slice(0,80);
  let bad=[];
  rows.forEach(r=>{ const e=r.querySelector('.word-en'); if(e && e.scrollWidth>e.clientWidth+1) bad.push(e.textContent.trim()); });
  return bad.length+' 个'+(bad.length?' → '+bad.slice(0,6).join(','):'');
})()"""))
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/fix_list_width.png")

# ---------- 2. 顶栏实时刷新 ----------
c.eval("location.hash='#/home'")
time.sleep(1.2)
print("\n【顶栏刷新】进入会话前 mhLearned =", c.eval("document.getElementById('mhLearned').textContent"))
c.eval("startSession()")
time.sleep(1.5)
print("  会话中 队列长度 =", c.eval("typeof mQueue!=='undefined'?mQueue.length:'?'"))
before = c.eval("document.getElementById('mhLearned').textContent")
print("  点卡前 =", before)
r = c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return '没有卡片';
  const b=card.querySelector('[data-act="next"]');
  if(!b) return '没有「认识」按钮';
  b.click();
  return '已点认识';
})()""")
print("  操作:", r)
time.sleep(0.9)
print("  点卡后 =", c.eval("document.getElementById('mhLearned').textContent"), "（应比点前大 1）")
print("  mLearned 变量 =", c.eval("typeof mLearned!=='undefined'?mLearned:'?'"))

# ---------- 3. 卡片详情里点收藏不跳回 ----------
c.eval("startSession()")
time.sleep(1.6)
opened = c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return '没有卡片';
  const w=findWord(card.dataset.id);
  openCardDetail(card, w);
  return '已开详情 id='+card.dataset.id;
})()""")
print("\n【详情页收藏】", opened)
time.sleep(0.7)
print("  开详情后 is-detail =", c.eval("!!document.querySelector('#deckArea .card.is-detail')"))
c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card.is-detail');
  if(!card) return 0;
  const b=card.querySelector('[data-dact="fav"]');
  if(b) b.click();
  return 1;
})()""")
time.sleep(0.8)
print("  点收藏后 is-detail =", c.eval("!!document.querySelector('#deckArea .card.is-detail')"), "（应为 true，说明没跳回）")
print("  toast:", c.eval("(document.querySelector('.toast')||{}).textContent||''"))
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/fix_fav_stay.png")
c.close()
