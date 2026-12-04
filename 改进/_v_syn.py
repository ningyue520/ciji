# -*- coding: utf-8 -*-
"""App 端近义词档次数据回归：WN_SYN 是否加载、详情页标签是否渲染。"""
import sys, time, json
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()
print("URL:", c.eval("location.href"))
print("视口:", c.eval("innerWidth+'x'+innerHeight"))

print("WN_SYN:", c.eval("typeof WN_SYN!=='undefined' ? Object.keys(WN_SYN).length+' 主词' : '未加载'"))
print("总条数:", c.eval("typeof WN_SYN!=='undefined' ? Object.values(WN_SYN).reduce((a,b)=>a+b.length,0) : 0"))
print("books:", c.eval("Object.keys(window.WORD_BOOKS||{}).join(',')"))

# 当前书里有多少词命中近义词
print("当前书覆盖率:", c.eval("""(()=>{
  try{
    const bk = (typeof currentBook!=='undefined') ? currentBook : '?';
    let arr = (window.WORD_BOOKS && window.WORD_BOOKS[bk]);
    if(!arr){ arr=[]; Object.values(window.WORD_BOOKS).forEach(v=>arr=arr.concat(v)); }
    let hit=0; const tot=arr.length;
    arr.forEach(w=>{ if(window.WN_SYN && WN_SYN[String(w.word||'').toLowerCase()]) hit++; });
    return hit+'/'+tot+' = '+(100*hit/Math.max(1,tot)).toFixed(0)+'%  (书:'+bk+')';
  }catch(e){ return 'ERR '+e.message; }
})()"""))

# 打开有数据的词
c.eval("openDetail('state')")
time.sleep(1.2)
info = c.eval("""(()=>{
  const rows=[...document.querySelectorAll('.dt2-syn')];
  return JSON.stringify({ n:rows.length, rows:rows.slice(0,12).map(r=>{
    const m=r.querySelector('.sw');
    return (m?m.textContent.trim():'?')+' | '+r.textContent.trim().replace(/\\s+/g,' ').slice(0,42);
  })});
})()""")
print("state 近义词行:", info)

# 章节标题
print("分区:", c.eval("[...document.querySelectorAll('.dt2-h,.dt2-sec h3,.dt2-title')].map(e=>e.textContent.trim()).join(' / ')"))

# 纯文本快照（截断，避免控制字符）
# 页面片段（截断，避免控制字符）
snip = c.eval("""(()=>{
  const a=document.querySelector('.dt2-syn');
  if(!a) return 'none';
  return a.parentElement.textContent.replace(/\\s+/g,' ').slice(0,300);
})()""")
print("页面片段:", snip)


c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/syn_v2_light.png")
print("截图已存 syn_v2_light.png")

# 深色
c.eval("document.body.className='theme-dark mobile-mode'")
time.sleep(0.5)
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/syn_v2_dark.png")
# 取三色对比
print("深色配色:", c.eval("""(()=>{
  const out={};
  document.querySelectorAll('.dt2-syn').forEach(r=>{
    const t=r.querySelector('.sw');
    if(!t) return;
    const k=t.textContent.trim();
    if(out[k]) return;
    const s=getComputedStyle(t), p=getComputedStyle(r);
    out[k]=s.color+' on '+s.backgroundColor+' (行底 '+p.backgroundColor+')';
  });
  return JSON.stringify(out);
})()"""))

# 浅色配色
c.eval("document.body.className='theme-light mobile-mode'")
time.sleep(0.4)
print("浅色配色:", c.eval("""(()=>{
  const out={};
  document.querySelectorAll('.dt2-syn').forEach(r=>{
    const t=r.querySelector('.sw');
    if(!t) return;
    const k=t.textContent.trim();
    if(out[k]) return;
    const s=getComputedStyle(t);
    out[k]=s.color+' on '+s.backgroundColor;
  });
  return JSON.stringify(out);
})()"""))
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/syn_v2_light.png")
c.close()
