# -*- coding: utf-8 -*-
"""逐条验证本轮 7 项改动。"""
import sys, time, json
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()
print("URL:", c.eval("location.href"))
print("视口:", c.eval("innerWidth+'x'+innerHeight"))

# ---- 0. 基本加载 / JS 是否报错 ----
print("WN_SYN:", c.eval("typeof WN_SYN!=='undefined'?Object.keys(WN_SYN).length:0"))
print("新函数:", c.eval("[typeof undoLastStep,typeof tickOpen,typeof syncUndoBtns].join(',')"))
print("撤回按钮:", c.eval("!!document.getElementById('mhUndo')"))

# ---- 1. 列表列宽 ----
c.eval("location.hash='#/all'")
time.sleep(1.6)
print("--wc:", c.eval("""(()=>{
  const h=document.querySelector('.word-row.simple');
  if(!h) return '没有列表行';
  const host=h.parentElement;
  return (host.style.getPropertyValue('--wc')||'未写入')+' | 实际列宽 '+Math.round(h.children[0].getBoundingClientRect().width);
})()"""))
print("government 是否完整:", c.eval("""(()=>{
  const rows=[...document.querySelectorAll('.word-row.simple')];
  for(const r of rows){
    const en=r.querySelector('.word-en');
    if(en && en.textContent.trim().toLowerCase()==='government'){
      const clipped = en.scrollWidth > en.clientWidth + 1;
      return 'clientWidth='+en.clientWidth+' scrollWidth='+en.scrollWidth+' 截断='+clipped
        +' 字号='+getComputedStyle(en).fontSize;
    }
  }
  return '当前页没有 government（共 '+rows.length+' 行）';
})()"""))
print("最长词抽查:", c.eval("""(()=>{
  const rows=[...document.querySelectorAll('.word-row.simple')].slice(0,60);
  let bad=[];
  rows.forEach(r=>{
    const en=r.querySelector('.word-en');
    if(!en) return;
    if(en.scrollWidth > en.clientWidth + 1) bad.push(en.textContent.trim()+'('+en.clientWidth+'/'+en.scrollWidth+')');
  });
  return bad.length? '仍被截断 '+bad.length+' 个: '+bad.slice(0,5).join(', ') : '前 60 行全部完整';
})()"""))
c.shot(r"D:/软件实现/单词记忆软件/改进/_shots/fix_list_width.png")
c.close()
