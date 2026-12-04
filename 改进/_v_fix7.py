"""验收：列表不再弱化归档词 / 档次标签配色 / 点句子读 / 易混音标归位。"""
import sys, time, base64
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
c = C()

def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:200]
    return res.get('result', {}).get('value')

print('=== 1. 列表：归档词不再变灰 ===')
ev("location.hash='#/all'")
time.sleep(1.6)
print('  stage-done 元素数:', ev("document.querySelectorAll('.word-row.stage-done').length"), '（应为 0）')
print('  含 archived 的行:', ev("""(()=>{
  let n=0; document.querySelectorAll('.word-row.simple').forEach(r=>{
    const w=findWord(r.dataset.id); if(w&&w.archived) n++;
  }); return n;})()"""))
print('  归档行透明度:', ev("""(()=>{
  for(const r of document.querySelectorAll('.word-row.simple')){
    const w=findWord(r.dataset.id);
    if(w&&w.archived) return getComputedStyle(r).opacity;
  } return '（本页没有归档词）';})()"""))

print('=== 2. 近义词档次标签配色 ===')
ev("location.hash='#/detail?id=attack'")
time.sleep(1.8)
print(ev("""(()=>{
  const out=[];
  [['t','同'],['g','高'],['j','基'],['x','反']].forEach(([k,label])=>{
    const e=document.querySelector('#detailWrap .dt2-syn .sw.'+k);
    if(!e) return;
    const s=getComputedStyle(e);
    out.push(label+' 字'+s.color+' 底'+s.backgroundColor+' 边'+s.borderTopColor);
  });
  return out.join('  |  ') || '没找到标签';
})()"""))
print('  各档次出现次数:', ev("""(()=>{
  const o={}; document.querySelectorAll('#detailWrap .dt2-syn .sw').forEach(e=>{
    o[e.textContent]=(o[e.textContent]||0)+1; }); return JSON.stringify(o);})()"""))

print('=== 3. 点英文是否触发 TTS ===')
print('  装探针:', ev("""(()=>{
  window.__tts=[]; window.__real=[];
  if(window.AndroidTTS){ const o=window.AndroidTTS.speak.bind(window.AndroidTTS);
    window.AndroidTTS.speak=function(t,a,g){ window.__tts.push(t); return o(t,a,g); }; }
  const sr=window.speakReal;
  window.speakReal=function(t){ window.__real.push(t); return sr.apply(this,arguments); };
  return 'ok, AndroidTTS='+(!!window.AndroidTTS);
})()"""))
for sel, label in [('#detailWrap .dt2-en', '例句'), ('#detailWrap .dt2-ph-row .en', '短语'),
                   ('#detailWrap .dt2-syn .w', '近义词'), ('#detailWrap .dt2-conf-egs div', '易混例句')]:
    box = ev("""(()=>{const e=document.querySelector('%s'); if(!e) return null;
      e.scrollIntoView({block:'center'});
      const r=e.getBoundingClientRect(); return {x:Math.round(r.left+30),y:Math.round(r.top+r.height/2),t:e.textContent.slice(0,40)};})()""" % sel)
    if not box:
        print('  %s: 页面上没有' % label); continue
    time.sleep(0.35)
    box = ev("""(()=>{const e=document.querySelector('%s'); const r=e.getBoundingClientRect();
      return {x:Math.round(r.left+30),y:Math.round(r.top+r.height/2)};})()""" % sel)
    for t in ('mousePressed', 'mouseReleased'):
        c.cmd('Input.dispatchMouseEvent', type=t, x=box['x'], y=box['y'], button='left', clickCount=1)
    time.sleep(0.5)
    print('  点%s → TTS收到=%s | 离线链收到=%s' % (
        label, ev('JSON.stringify(window.__tts)'), ev('JSON.stringify(window.__real)')))

print('=== 4. 易混词组：音标在词下方 ===')
print(ev("""(()=>{
  const r=document.querySelector('#detailWrap .dt2-conf-row');
  if(!r) return '没有易混组';
  const cw=r.querySelector('.cw'), ph=r.querySelector('.cph');
  if(!ph) return '这一行没拆出音标：'+r.innerText.replace(/\\n/g,' / ');
  return '词='+cw.childNodes[0].textContent.trim()+' 音标='+ph.textContent
    +' | 音标 top='+Math.round(ph.getBoundingClientRect().top)
    +' 词 top='+Math.round(cw.getBoundingClientRect().top)
    +' | 第三列='+r.querySelector('.cd').textContent.slice(0,26);
})()"""))
ev("""(()=>{const s=[...document.querySelectorAll('#detailWrap .dt2-sec')].pop(); if(s) s.scrollIntoView({block:'start'});})()""")
time.sleep(0.6)
open(OUT + '/验收_易混音标归位.png', 'wb').write(
    base64.b64decode(c.cmd('Page.captureScreenshot', format='png')['result']['data']))
# 近义词标签截图
ev("""(()=>{const s=[...document.querySelectorAll('#detailWrap .dt2-sec')][2]; if(s) s.scrollIntoView({block:'start'});})()""")
time.sleep(0.6)
open(OUT + '/验收_档次标签新配色.png', 'wb').write(
    base64.b64decode(c.cmd('Page.captureScreenshot', format='png')['result']['data']))
print('  截图 ok')
c.close()
