"""验收：档位条细长化 / 释义扫光动画 / 发音按钮去掉男女。"""
import sys, time, json, base64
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

# 回到干净的开始面板
if ev("!!document.querySelector('#deckArea .card.is-detail')") or ev('location.hash') != '#/home':
    ev("location.hash='#/home'; location.reload()")
    time.sleep(4)

print('=== 1. 顶栏发音按钮 ===')
print('  文案:', ev("document.getElementById('mhVoice').textContent"))
print('  title:', ev("document.getElementById('mhVoice').title"))
print('  点一下前 accent:', ev('settings.accent'))
ev("document.getElementById('mhVoice').click()", g=True)
time.sleep(0.4)
print('  点一下后 accent:', ev('settings.accent'), ' 文案:', ev("document.getElementById('mhVoice').textContent"))
print('  nopack 类:', ev("document.getElementById('mhVoice').classList.contains('nopack')"))
ev("document.getElementById('mhVoice').click()", g=True)
time.sleep(0.4)
print('  再点回来:', ev('settings.accent'), ' 文案:', ev("document.getElementById('mhVoice').textContent"))

print('=== 2. 进入会话 ===')
if ev("!!document.getElementById('spStart')"):
    ev("document.getElementById('spStart').click()", g=True)
    time.sleep(2.2)

print('=== 3. 档位条尺寸（对比 demo：padding 4/8 · gap 4 · dot 高 6）===')
print(ev("""(()=>{
  const b=document.querySelector('#deckArea .card .track-box');
  if(!b) return 'no track-box';
  const s=getComputedStyle(b), r=b.getBoundingClientRect();
  const d=b.querySelector('.dot'), ds=getComputedStyle(d), dr=d.getBoundingClientRect();
  return 'box h='+r.height.toFixed(1)+' pad='+s.paddingTop+'/'+s.paddingLeft
        +' gap='+s.gap+' border='+s.borderTopWidth
        +' | dot h='+dr.height.toFixed(1)+' w='+dr.width.toFixed(1)
        +' | 7格总宽='+(b.querySelectorAll('.dot')[6].getBoundingClientRect().right - b.querySelectorAll('.dot')[0].getBoundingClientRect().left).toFixed(1);
})()"""))
print(ev("""(()=>{
  const bs=document.querySelectorAll('#deckArea .card .track-box .dot');
  return '点亮格数='+document.querySelectorAll('#deckArea .card .track-box .dot.on').length
    +' / 总格数='+bs.length;
})()"""))
print(c.shot(OUT + '/验收_档位条细长_深色.png') or '  截图 ok')

print('=== 4. 释义扫光动画 ===')
print('  卡片是新词吗:', ev("(()=>{const ws=(mQueue||[])[mCursor]; if(!ws) return 'no word'; return ws.word+' stage='+ws.stage+' lastResultAt='+(ws.lastResultAt||'null');})()"))
# 装一个探针：抓 reveal-scan 出现与 animate 调用
ev("""(()=>{
  window.__scanSeen=0; window.__anims=0;
  const mo=new MutationObserver(muts=>{
    muts.forEach(m=>m.addedNodes.forEach(n=>{
      if(n.classList && n.classList.contains('reveal-scan')) window.__scanSeen++;
    }));
  });
  const mean=document.querySelector('#deckArea .card .mean');
  if(mean) mo.observe(mean,{childList:true});
  const oa=Element.prototype.animate;
  Element.prototype.animate=function(){ window.__anims++; return oa.apply(this,arguments); };
})()""")
# 真手势点释义
box = ev("""(()=>{const c=document.querySelector('#deckArea .card:not(.fly-out):not(.is-detail)');
  const el=c&&c.querySelector('.mean'); if(!el) return null;
  const r=el.getBoundingClientRect(); return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2)};})()""")
print('  释义框位置:', box)
if box:
    for t in ('mousePressed', 'mouseReleased'):
        c.cmd('Input.dispatchMouseEvent', type=t, x=box['x'], y=box['y'], button='left', clickCount=1)
    time.sleep(0.12)
    print('  点击 120ms 后 reveal-scan 数:', ev("document.querySelectorAll('.reveal-scan').length"))
    open(OUT + '/验收_释义扫光_深色.png', 'wb').write(base64.b64decode(c.cmd('Page.captureScreenshot', format='png')['result']['data']))
    time.sleep(0.6)
    print('  800ms 后 reveal-scan 数（应为 0，已自动移除）:', ev("document.querySelectorAll('.reveal-scan').length"))
    print('  animate 调用次数:', ev('window.__anims'))
    print('  释义已显示:', ev("(()=>{const m=document.querySelector('#deckArea .card .mean'); return m?m.textContent.slice(0,40):'-';})()"))
c.close()
