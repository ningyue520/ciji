# -*- coding: utf-8 -*-
"""验证发音 v2：大小写词命中、覆盖率、点单词/点释义仍正常。"""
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

print("大写词现在能命中吗：")
for wd in ["I", "God", "London", "ID", "state"]:
    print("  %-8s -> %s" % (wd, ev('localAudioUrl(%s,"us")' % json.dumps(wd))))

print("\n抽样覆盖率（前 1200 个词，按当前音色 uk）：")
print(" ", ev("""(()=>{
  const sample=words.filter(w=>!w.archived).slice(0,1200);
  let hit=0, miss=[];
  sample.forEach(w=>{
    if(localAudioUrl(w.word, settings.accent)) hit++; else miss.push(w.word);
  });
  return hit+'/'+sample.length+' 命中本地包（'+(hit/sample.length*100).toFixed(1)+'%），缺的样本: '+miss.slice(0,10).join(', ');
})()"""))

print("\n【点单词】")
c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.6)
ev("""(()=>{ window.__log=[];
  if(!window.__hooked){ window.__hooked=true;
    const op=HTMLAudioElement.prototype.play;
    HTMLAudioElement.prototype.play=function(){
      const rec={src:(this.src||'').slice(-40)}; window.__log.push(rec);
      const p=op.apply(this,arguments); if(p&&p.catch) p.catch(e=>{rec.err=e.name;}); return p; };
  } })()""")
box = ev("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  const el=card&&card.querySelector('.word'); if(!el) return null;
  const r=el.getBoundingClientRect();
  return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2), w:el.textContent};
})()""")
for t in ("mousePressed", "mouseReleased"):
    c.cmd("Input.dispatchMouseEvent", type=t, x=box["x"], y=box["y"], button="left", clickCount=1)
time.sleep(2.0)
print("  词:", box["w"], "Audio =", json.dumps(ev("window.__log"), ensure_ascii=False))
print("  播完 =", ev("({dur:lastRealAudio&&lastRealAudio.duration, t:lastRealAudio&&lastRealAudio.currentTime})"))
c.close()
