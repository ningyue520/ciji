# -*- coding: utf-8 -*-
"""首页开始面板细节打磨：日期 eyebrow、类目配色条、垂直位置、底部一周小结。"""
p = r'D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html'
s = open(p, encoding='utf-8').read()

# 1) 面板位置：不要贴着顶栏，给一点呼吸；宽度也收一点
a = """.sp2{
  margin:14px 12px 18px;padding:16px 16px 12px;"""
b = """.sp2{
  margin:7vh 14px 0;padding:18px 17px 13px;"""
assert a in s; s = s.replace(a, b, 1)

# 2) 条形按类目上色（三行同时出现时能一眼分清）
a = """.sp2-bar{flex:1;height:4px;border-radius:99px;background:#EFE6D0;overflow:hidden;margin-left:6px;}
.sp2-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#E8B45C,#D9882A);}"""
b = """.sp2-bar{flex:1;height:4px;border-radius:99px;background:#EFE6D0;overflow:hidden;margin-left:8px;}
.sp2-bar i{display:block;height:100%;border-radius:99px;min-width:6px;background:#D9AE55;}
.sp2-bar.b1 i{background:#7C98AB;}
.sp2-bar.b2 i{background:#D9AE55;}
.sp2-bar.b3 i{background:#D98A5C;}"""
assert a in s; s = s.replace(a, b, 1)

# 3) 底部一周小结样式
a = """.sp2-rest{"""
b = """.sp2-week{
  margin:14px 20px 0;text-align:center;font-size:11px;line-height:1.7;
  color:#A2947B;letter-spacing:.3px;
}
.sp2-week b{color:#8A6D2E;font-weight:700;font-variant-numeric:tabular-nums;}
body.theme-dark .sp2-week{color:#6C7482;}
body.theme-dark .sp2-week b{color:#E3AC4C;}
body.theme-navy .sp2-week{color:#7E93AB;}
body.theme-navy .sp2-week b{color:#F5C445;}
.sp2-rest{"""
assert a in s; s = s.replace(a, b, 1)

# 4) eyebrow 改成日期 + bar 配色类
a = """        '<div class="sp2-top"><div class="sp2-eyebrow">今日学习</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="按当前词书与筛选重排">'+ICO_REFRESH+'重新排</button></div>'+
        '<div class="sp2-rest">今天没有需要学习的单词。<br>想多背就点右上角「重新排」，或去设置里加每日新词数。</div>'+
        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>';"""
b = """        '<div class="sp2-top"><div class="sp2-eyebrow">'+todayLabel()+'</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="按当前词书与筛选重排">'+ICO_REFRESH+'重新排</button></div>'+
        '<div class="sp2-rest">今天没有需要学习的单词。<br>想多背就点右上角「重新排」，或去设置里加每日新词数。</div>'+
        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>'+
      weekLine();"""
assert a in s; s = s.replace(a, b, 1)

a = """        '<div class="sp2-top"><div class="sp2-eyebrow">今日学习</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="改过词书或筛选后，按新范围重排今天要背的词（已学过的保留）">'+ICO_REFRESH+'重新排</button></div>'+"""
b = """        '<div class="sp2-top"><div class="sp2-eyebrow">'+todayLabel()+'</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="改过词书或筛选后，按新范围重排今天要背的词（已学过的保留）">'+ICO_REFRESH+'重新排</button></div>'+"""
assert a in s; s = s.replace(a, b, 1)

a = """        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>';
  }
  const b=document.getElementById("spStart");"""
b = """        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>'+
      weekLine();
  }
  const b=document.getElementById("spStart");"""
assert a in s; s = s.replace(a, b, 1)

a = """    const row=(cls,label,n,pri)=>n
      ? '<div class="sp2-item"><span class="sp2-k"><i class="'+cls+'"></i>'+label+
        (pri?'<span class="sp2-pri">优先</span>':'')+'</span>'+
        '<span class="sp2-v">'+n+'</span>'+
        '<span class="sp2-bar"><i style="width:'+pct(n)+'%"></i></span></div>'
      : '';"""
b = """    const row=(cls,label,n,pri)=>n
      ? '<div class="sp2-item"><span class="sp2-k"><i class="'+cls+'"></i>'+label+
        (pri?'<span class="sp2-pri">优先</span>':'')+'</span>'+
        '<span class="sp2-v">'+n+'</span>'+
        '<span class="sp2-bar b'+cls.slice(1)+'"><i style="width:'+pct(n)+'%"></i></span></div>'
      : '';"""
assert a in s; s = s.replace(a, b, 1)

# 5) 两个辅助函数
a = "function renderStartPanel(){"
b = """/* 顶栏已经写了「今日学习」，面板里再写一遍就重复了。
   换成日期更有「今天」的实感，也不用维护两套文案。 */
function todayLabel(){
  const d=new Date();
  const wk="日一二三四五六"[d.getDay()];
  return (d.getMonth()+1)+" 月 "+d.getDate()+" 日 · 周"+wk;
}
/* 一周小结：只在有记录时出现，给面板底部一个落点，不至于整个人悬在空白里 */
function weekLine(){
  try{
    const w=statSum(lastDays(7));
    if(!w.total) return "";
    let streak=0;
    for(let i=0;i<400;i++){
      const dt=new Date(); dt.setHours(0,0,0,0); dt.setDate(dt.getDate()-i);
      const d=statGet(dayKey(dt.getTime()));
      if(d.ok+d.ng>0) streak++; else if(i===0) continue; else break;
    }
    return '<div class="sp2-week">最近 7 天答了 <b>'+w.total+'</b> 次'+(streak>1?' · 连续 <b>'+streak+'</b> 天':'')+'</div>';
  }catch(e){ return ""; }
}
function renderStartPanel(){"""
assert a in s; s = s.replace(a, b, 1)

open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s))
