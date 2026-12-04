# -*- coding: utf-8 -*-
"""查「点单词 / 点释义 没声音」：在真手势下点卡片，记录 Audio 播放与 TTS 调用。"""
import sys, time, json
sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
from cdp2 import C

c = C()

def ev(e, gesture=False):
    r = c.cmd("Runtime.evaluate", expression=e, returnByValue=True, awaitPromise=True, userGesture=gesture)
    res = r.get("result", {})
    if "exceptionDetails" in res:
        return "EXC " + json.dumps(res["exceptionDetails"], ensure_ascii=False)[:300]
    return res.get("result", {}).get("value")

c.eval("location.hash='#/home'"); time.sleep(1.0)
c.eval("startSession()"); time.sleep(1.8)

# 1) 埋探针：记录每次 Audio.play / speak / TTS 调用
print("埋点:", ev("""(()=>{
  window.__log=[];
  if(window.__hooked) return '已埋过';
  window.__hooked=true;
  const op=HTMLAudioElement.prototype.play;
  HTMLAudioElement.prototype.play=function(){
    const url=this.src||'';
    const rec={src:url.slice(-60)};
    window.__log.push(rec);
    const p=op.apply(this,arguments);
    if(p&&p.catch) p.catch(e=>{rec.err=e.name+':'+e.message;});
    return p;
  };
  const sp=window.speechSynthesis;
  window.__origTts=window.AndroidTTS && window.AndroidTTS.speak;
  if(window.AndroidTTS){
    window.AndroidTTS.speak=function(t,a,g){ window.__log.push({bridge:'AndroidTTS',t:t,a:a,g:g}); };
  }
  window.__realSpeakText=speakText;
  speakText=function(t){ window.__log.push({speakText:t}); return window.__realSpeakText(t); };
  return 'ok';
})()"""))

# 2) 用真实鼠标事件点「单词」
box = ev("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return null;
  const el=card.querySelector('.word');
  if(!el) return null;
  const r=el.getBoundingClientRect();
  return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2), word:el.textContent};
})()""")
print("单词位置:", box)

def real_click(x, y):
    c.cmd("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", clickCount=1)
    c.cmd("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)

if box:
    real_click(box["x"], box["y"])
    time.sleep(3.5)
    print("点单词后 log =", json.dumps(ev("window.__log"), ensure_ascii=False))
    ev("window.__log=[]")

# 3) 点中文释义区
box2 = ev("""(()=>{
  const card=document.querySelector('#deckArea .card:not(.fly-out)');
  if(!card) return null;
  const el=card.querySelector('.mean');
  if(!el) return null;
  const r=el.getBoundingClientRect();
  return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2)};
})()""")
print("释义区位置:", box2)
if box2:
    real_click(box2["x"], box2["y"])
    time.sleep(3.5)
    print("点释义后 log =", json.dumps(ev("window.__log"), ensure_ascii=False))

print("当前 voiceSource =", ev("settings.voiceSource"))
print("AndroidTTS 原始 speak 存在 =", ev("typeof window.__origTts"))
print("toast 文案 =", ev("(document.querySelector('.toast')||{}).textContent||'（无）'"))
c.close()
