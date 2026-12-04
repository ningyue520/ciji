# -*- coding: utf-8 -*-
"""验证 B：顶栏实时刷新 / 回炉无停顿 / 撤回 / 刷新退出会话 / 音效弹窗不跳顶 / 亮色手抄色。"""
import sys, time
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()

# ---------- 顶栏实时刷新：连点 3 次 ----------
c.eval("location.hash='#/home'")
time.sleep(1.0)
c.eval("startSession()")
time.sleep(1.6)
print("【顶栏实时刷新】会话队列 =", c.eval("mQueue.length"))
for i in range(3):
    before = c.eval("mLearned+' | 顶栏 '+document.getElementById('mhLearned').textContent+' | 条宽 '+document.getElementById('mhBar').style.width")
    got = c.eval("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return 'no card';
      const b=card.querySelector('[data-act="next"]');
      if(!b) return 'no btn';
      b.click(); return 'clicked';
    })()""")
    time.sleep(0.75)
    after = c.eval("mLearned+' | 顶栏 '+document.getElementById('mhLearned').textContent+' | 条宽 '+document.getElementById('mhBar').style.width")
    print("  第%d次 点前[%s]  点后[%s]  %s" % (i+1, before, after, got))

# ---------- 回炉无停顿 ----------
print("\n【回炉无停顿】")
r = c.eval("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return '没有卡片';
  const id=card.dataset.id;
  const b=card.querySelector('[data-act="forget"]');
  if(!b) return '没有回炉按钮';
  b.click();
  /* 同步检查：如果是 1 秒停留期，这一刻卡片还没飞走 */
  return '点击后立刻: fly-out='+card.classList.contains('fly-out')+' stage='+card.dataset.stage+' 词='+id;
})()""")
print(" ", r)
time.sleep(0.6)
print("  0.6 秒后队列长度 =", c.eval("mQueue.length"), " 撤回栈 =", c.eval("undoStack.length"))

# ---------- 撤回 ----------
print("\n【撤回上一步】")
print("  撤回按钮置灰 =", c.eval("document.getElementById('mhUndo').classList.contains('off')"), "（应为 false）")
len_before = c.eval("mQueue.length")
got = c.eval("(function(){ var r=undoLastStep(); return String(r); })()")
time.sleep(0.9)
print("  undoLastStep 返回", got)
print("  队列 %s → %s" % (len_before, c.eval("mQueue.length")))
print("  toast:", c.eval("(document.querySelector('.toast')||{}).textContent||''"))
print("  卡片回来 =", c.eval("!!document.querySelector('#deckArea .card:not(.fly-out)')"))

# ---------- 刷新退出会话 ----------
print("\n【刷新后退出会话】")
print("  刷新前 mSessionActive =", c.eval("mSessionActive"))
c.eval("refreshToday()")
time.sleep(0.8)
print("  刷新后 mSessionActive =", c.eval("mSessionActive"), "（应为 false）")
c.eval("location.hash='#/settings'"); time.sleep(0.6)
c.eval("location.hash='#/home'"); time.sleep(0.9)
print("  切走再切回，是否进了记单词页 =",
      c.eval("!!document.querySelector('#deckArea .card')"), "（应为 false，说明停在开始面板）")
print("  当前显示开始按钮 =", c.eval("!!document.getElementById('spStart')"))

# ---------- 音效弹窗保持滚动 ----------
print("\n【音效弹窗不跳顶】")
c.eval("openSfxModal()")
time.sleep(0.6)
c.eval("document.getElementById('wnModalBody').scrollTop=120")
time.sleep(0.3)
print("  先滚到", c.eval("document.getElementById('wnModalBody').scrollTop"))
c.eval("pickSfx('no','B5')")
time.sleep(0.6)
print("  选完仍是", c.eval("document.getElementById('wnModalBody').scrollTop"), "（应仍为 120 左右，不是 0）")
c.eval("closeModal()")

# ---------- tickOpen + 亮色手抄色 ----------
print("\n【释义音效 & 亮色手抄色】")
print("  tickOpen =", c.eval("typeof tickOpen"))
c.eval("document.body.className='theme-light mobile-mode'")
time.sleep(0.5)
print("  亮色 .tool.done 颜色 =", c.eval("""(()=>{
  const k=document.querySelector('.card .tool.done');
  if(!k) return '当前没有已手抄的卡';
  const s=getComputedStyle(k);
  return s.color+' / 底 '+s.backgroundColor;
})()"""))
print("  亮色 .tool.saved 颜色 =", c.eval("""(()=>{
  const k=document.querySelector('.card .tool.saved');
  if(!k) return '当前没有已收藏的卡';
  const s=getComputedStyle(k);
  return s.color+' / 底 '+s.backgroundColor;
})()"""))
c.close()
