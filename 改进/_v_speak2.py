# -*- coding: utf-8 -*-
"""验证发音：真手势点单词 / 点释义，应当直接播内置美音文件，不再走在线源。"""
import sys, time, json
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()

def ev(e, g=False):
    r = c.cmd("Runtime.evaluate", expression=e, returnByValue=True, awaitPromise=True, userGesture=g)
    res = r.get("result", {})
    if "exceptionDetails" in res:
        return "EXC " + json.dumps(res["exceptionDetails"], ensure_ascii=False)[:300]
    return res.get("result", {}).get("value")

c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.8)

print("设置:", ev("[settings.accent, settings.voiceGender, settings.voiceSource]"))
print("埋点:", ev("""(()=>{
  window.__log=[]; window.__sfx=[];
  if(window.__hooked) { window.__log=[]; window.__sfx=[]; return '重置'; }
  window.__hooked=true;
  const op=HTMLAudioElement.prototype.play;
  HTMLAudioElement.prototype.play=function(){
    const rec={src:(this.src||'').slice(-42)};
    window.__log.push(rec);
    const p=op.apply(this,arguments);
    if(p&&p.catch) p.catch(e=>{rec.err=e.name;});
    return p;
  };
  const ost=window.sfxTone;
  if(ost) window.sfxTone=function(o){ window.__sfx.push(JSON.stringify(o)); return ost.apply(this,arguments); };
  return 'ok';
})()"""))

def click_sel(sel):
    box = ev("""(()=>{
      const card=document.querySelector('#deckArea .card:not(.fly-out)');
      if(!card) return null;
      const el=card.querySelector('%s');
      if(!el) return null;
      const r=el.getBoundingClientRect();
      return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2), txt:(el.textContent||'').slice(0,20)};
    })()""" % sel)
    if not box: return None
    for t in ("mousePressed", "mouseReleased"):
        c.cmd("Input.dispatchMouseEvent", type=t, x=box["x"], y=box["y"], button="left", clickCount=1)
    return box

b = click_sel(".word")
print("\n【点单词】", b)
time.sleep(2.0)
print("  Audio 调用 =", json.dumps(ev("window.__log"), ensure_ascii=False))
print("  音效调用 =", json.dumps(ev("window.__sfx"), ensure_ascii=False))
ev("window.__log=[];window.__sfx=[]")

b2 = click_sel(".mean")
print("\n【点释义】", b2)
time.sleep(2.2)
print("  Audio 调用 =", json.dumps(ev("window.__log"), ensure_ascii=False))
print("  音效调用 =", json.dumps(ev("window.__sfx"), ensure_ascii=False), "（应为空：不再有点击音）")
print("  释义已展开 =", ev("!!document.querySelector('#deckArea .card:not(.fly-out) .mean .sense')"))

# 再来一次，点已展开的释义（应只朗读）
ev("window.__log=[];window.__sfx=[]")
b3 = click_sel(".mean")
time.sleep(2.0)
print("\n【再点已展开的释义】Audio =", json.dumps(ev("window.__log"), ensure_ascii=False))
print("  toast =", ev("(document.querySelector('.toast')||{}).textContent||'（无）'"))
c.close()
