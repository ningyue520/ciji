# -*- coding: utf-8 -*-
"""第三轮：
1) 顶栏刷新按钮改圆 + 图标换成单弧圆角
2) 首页「开始今日记忆」面板重新设计（左对齐、层级、进度条、底部信息条）
"""
import io

p = r'D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html'
s = open(p, encoding='utf-8').read()

# ---------- 1. 刷新按钮图标 ----------
old_btn = ('<button id="mhRefresh" onclick="refreshToday()" title="刷新今日计划（按当前每日数量与筛选重新对齐今日新词）">'
           '<svg viewBox="0 0 24 24" width="12" height="12"><path d="M23 4v6h-6M1 20v-6h6" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 0 1 3.51 15" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></button>')
new_btn = ('<button id="mhRefresh" onclick="refreshToday()" title="重新排今天要背的词（按当前词书与筛选）">'
           '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M20.4 12a8.4 8.4 0 1 1-2.5-5.9"/>'
           '<path d="M20.7 3.3v4.7h-4.7"/></svg></button>')
assert old_btn in s, 'mhRefresh 结构变了'
s = s.replace(old_btn, new_btn, 1)

# 顶栏三个圆形按钮：改成正圆
old_css = """#mhRefresh,#mhTheme{
  display:flex;align-items:center;justify-content:center;flex:none;
  width:28px;height:26px;padding:0;color:#7D642B;background:#F6EFDD;
  border:1.5px solid #DFCC9D;border-radius:999px;cursor:pointer;user-select:none;
}"""
new_css = """#mhRefresh,#mhTheme{
  display:flex;align-items:center;justify-content:center;flex:none;
  width:27px;height:27px;padding:0;color:#7D642B;background:#F6EFDD;
  border:1.5px solid #DFCC9D;border-radius:50%;cursor:pointer;user-select:none;
}"""
assert old_css in s, 'mhRefresh CSS 变了'
s = s.replace(old_css, new_css, 1)

# ---------- 2. 首页开始面板 ----------
start = s.index('/* 首页“开始今日记忆”面板 */')
end = s.index('/* 复习额度开关 + 数量步进 */')
panel_css = r'''/* 首页「今日学习」面板
   旧版问题：全部居中堆叠、22px 粗标题、三种风格的按钮抢眼、把开发备注直接写在界面上，
   读起来像一张传单。新版按「一个数字 + 一张清单 + 一个主键 + 一条底栏」排，
   左对齐、字号分层、进度条量化，按钮只留一个主色。 */
.sp2{
  margin:14px 12px 18px;padding:16px 16px 12px;
  background:#FFFCF4;border:1px solid #E6DAC0;border-radius:15px;
  box-shadow:0 1px 2px rgba(90,70,40,.05);
  text-align:left;
}
.sp2-top{display:flex;align-items:center;justify-content:space-between;gap:10px;}
.sp2-eyebrow{font-size:11px;letter-spacing:2.2px;color:#A2947B;font-weight:600;}
.sp2-refresh{
  display:flex;align-items:center;gap:4px;padding:4px 8px 4px 6px;
  font-size:11px;color:#9C8B6C;background:transparent;border:none;
  border-radius:999px;cursor:pointer;
}
.sp2-refresh:active{background:#F2E9D4;color:#7D642B;}
.sp2-refresh svg{width:12px;height:12px;}

.sp2-hero{display:flex;align-items:baseline;gap:7px;margin:10px 0 2px;}
.sp2-num{
  font-size:46px;line-height:1;font-weight:700;color:#3F3527;letter-spacing:-2px;
  font-variant-numeric:tabular-nums;
}
.sp2-unit{font-size:12px;color:#9C917E;}
.sp2-sub{font-size:12px;color:#9C917E;margin-bottom:14px;}

.sp2-list{margin:0 0 16px;}
.sp2-item{display:flex;align-items:center;gap:8px;padding:7px 0;}
.sp2-item + .sp2-item{border-top:1px dashed #EDE3CC;}
.sp2-k{display:flex;align-items:center;gap:7px;font-size:13px;color:#5F5443;flex:none;min-width:86px;}
.sp2-k i{width:7px;height:7px;border-radius:50%;flex:none;}
.sp2-k i.d1{background:#7C98AB;}
.sp2-k i.d2{background:#D9AE55;}
.sp2-k i.d3{background:#D98A5C;}
.sp2-v{font-size:15px;font-weight:700;color:#3F3527;font-variant-numeric:tabular-nums;flex:none;min-width:34px;text-align:right;}
.sp2-bar{flex:1;height:4px;border-radius:99px;background:#EFE6D0;overflow:hidden;margin-left:6px;}
.sp2-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#E8B45C,#D9882A);}
.sp2-pri{font-size:10px;color:#B0763A;background:#F8EED8;border-radius:5px;padding:2px 5px;flex:none;}

.sp2-start{
  display:flex;align-items:center;justify-content:center;gap:8px;width:100%;
  height:48px;font-size:15.5px;font-weight:700;letter-spacing:.5px;color:#fff;
  background:linear-gradient(135deg,#E9A63E,#D2832A);
  border:none;border-radius:13px;cursor:pointer;
  box-shadow:0 4px 12px rgba(190,120,40,.28);
  transition:transform .12s ease, box-shadow .12s ease;
}
.sp2-start:active{transform:translateY(1px);box-shadow:0 2px 6px rgba(190,120,40,.24);}
.sp2-start svg{width:15px;height:15px;}
.sp2-early{
  display:block;width:100%;margin-top:9px;padding:8px 0;font-size:12px;font-weight:600;
  color:#9A7B45;background:transparent;border:none;cursor:pointer;
  text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px;
}
.sp2-early:active{color:#7D642B;}
.sp2-foot{
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  margin-top:14px;padding-top:11px;border-top:1px dashed #EDE3CC;
}
.sp2-foot:empty{display:none;}
.sp2-cd{font-size:12px;color:#9C917E;}
.sp2-cd b{color:#B0763A;font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:.3px;}
.sp2-remind{
  flex:none;padding:6px 12px;font-size:11.5px;font-weight:600;color:#8A6D2E;
  background:#F7EFDA;border:1px solid #E2D2AC;border-radius:999px;cursor:pointer;
}
.sp2-remind:active{background:#EDE0BE;}
.sp2-rest{
  margin:18px 0 6px;text-align:center;font-size:12.5px;color:#9C917E;line-height:1.8;
}
/* 深色 / 深蓝 */
body.theme-dark .sp2{background:#14171C;border-color:#252932;box-shadow:none;}
body.theme-dark .sp2-eyebrow{color:#7C8492;}
body.theme-dark .sp2-refresh{color:#8A93A1;}
body.theme-dark .sp2-refresh:active{background:#1E232B;color:#F5C445;}
body.theme-dark .sp2-num{color:#EDEFF3;}
body.theme-dark .sp2-unit,
body.theme-dark .sp2-sub,
body.theme-dark .sp2-cd{color:#878D9A;}
body.theme-dark .sp2-item + .sp2-item,
body.theme-dark .sp2-foot{border-top-color:#242A33;}
body.theme-dark .sp2-k{color:#C8CEDA;}
body.theme-dark .sp2-v{color:#EDEFF3;}
body.theme-dark .sp2-bar{background:#222831;}
body.theme-dark .sp2-pri{background:#2A2412;color:#E3AC4C;}
body.theme-dark .sp2-cd b{color:#F5C445;}
body.theme-dark .sp2-remind{background:#1A1E26;border-color:#2A2F39;color:#F5C445;}
body.theme-dark .sp2-rest{color:#878D9A;}
body.theme-navy .sp2{background:#132539;border-color:#24384F;}
body.theme-navy .sp2-eyebrow{color:#7E93AB;}
body.theme-navy .sp2-refresh{color:#8CA0B8;}
body.theme-navy .sp2-refresh:active{background:#1C3049;color:#F5C445;}
body.theme-navy .sp2-num,
body.theme-navy .sp2-v{color:#E6EEF9;}
body.theme-navy .sp2-unit,
body.theme-navy .sp2-sub,
body.theme-navy .sp2-cd{color:#8CA0B8;}
body.theme-navy .sp2-item + .sp2-item,
body.theme-navy .sp2-foot{border-top-color:#22374E;}
body.theme-navy .sp2-k{color:#C3D3E6;}
body.theme-navy .sp2-bar{background:#1F344B;}
body.theme-navy .sp2-remind{background:#1A2E45;border-color:#2B4058;color:#F5C445;}
body.theme-navy .sp2-rest{color:#8CA0B8;}
'''
s = s[:start] + panel_css + s[end:]

# ---------- 3. renderStartPanel 重写 ----------
old_start = s.index("  const area=document.getElementById(\"deckArea\");\n  area.innerHTML=\n    '<div class=\"start-panel\">'")
old_end = s.index("  updateMobileHeader(mLearned);\n}", old_start)
new_js = r'''  const area=document.getElementById("deckArea");
  if(!total){
    area.innerHTML=
      '<div class="sp2">'+
        '<div class="sp2-top"><div class="sp2-eyebrow">今日学习</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="按当前词书与筛选重排">'+ICO_REFRESH+'重新排</button></div>'+
        '<div class="sp2-rest">今天没有需要学习的单词。<br>想多背就点右上角「重新排」，或去设置里加每日新词数。</div>'+
        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>';
  }else{
    const pct=n=>Math.round(n/Math.max(1,total)*100);
    const row=(cls,label,n,pri)=>n
      ? '<div class="sp2-item"><span class="sp2-k"><i class="'+cls+'"></i>'+label+
        (pri?'<span class="sp2-pri">优先</span>':'')+'</span>'+
        '<span class="sp2-v">'+n+'</span>'+
        '<span class="sp2-bar"><i style="width:'+pct(n)+'%"></i></span></div>'
      : '';
    area.innerHTML=
      '<div class="sp2">'+
        '<div class="sp2-top"><div class="sp2-eyebrow">今日学习</div>'+
          '<button class="sp2-refresh" id="spRefresh" title="改过词书或筛选后，按新范围重排今天要背的词（已学过的保留）">'+ICO_REFRESH+'重新排</button></div>'+
        '<div class="sp2-hero"><div class="sp2-num">'+total+'</div><div class="sp2-unit">个词待处理</div></div>'+
        '<div class="sp2-sub">约 '+Math.max(1,Math.round(total*0.18))+' 分钟</div>'+
        '<div class="sp2-list">'+
          row("d1","昨日遗留",carryL1,true)+
          row("d2","今日新词",todayNew,false)+
          row("d3","到期复习",dueLong,false)+
        '</div>'+
        '<button class="sp2-start" id="spStart">开始今日记忆'+ICO_ARROW+'</button>'+
        (earlyN>0?'<button class="sp2-early" id="spEarly">提前复习 '+earlyN+' 个未到点的词</button>':'')+
        '<div class="sp2-foot" id="sp2Foot"></div>'+
      '</div>';
  }
  const b=document.getElementById("spStart");
  if(b) b.onclick=startSession;
  const se=document.getElementById("spEarly");
  if(se) se.onclick=startEarlySession;
  const rf=document.getElementById("spRefresh");
  if(rf) rf.onclick=refreshToday;
  /* 今日任务已清空时：显示下一轮复习倒计时 + 提醒按钮（仅 UI，不改任何学习数据） */
  const leftR=nextReviewIn();
  if(leftR!=null){
    if(cdTimer){ clearInterval(cdTimer); cdTimer=null; }
    const endR=Date.now()+leftR;
    const updR=()=>{
      const el=document.getElementById("cdTxt");
      if(!el) return;
      const ms=endR-Date.now();
      if(ms<=0){ el.textContent="时间到，可以开始复习了"; clearInterval(cdTimer); cdTimer=null; return; }
      el.textContent=fmtCountdown(ms);
    };
    updR();
    cdTimer=setInterval(updR,1000);
    const foot=document.getElementById("sp2Foot");
    if(foot){
      foot.innerHTML='<div class="sp2-cd">下一轮复习 <b id="cdTxt">'+fmtCountdown(leftR)+'</b></div>'+
        '<button class="sp2-remind" id="remindBtn">提醒我</button>';
      mountRemindBtn(document.getElementById("remindBtn"), leftR, "复习时间到，该复习这轮单词了", "提醒我");
    }
  }
'''
s = s[:old_start] + new_js + s[old_end:]

# 图标常量
s = s.replace('let mSessionActive=false;   /* 当前是否处于“点击开始后”的记忆会话 */',
              'let mSessionActive=false;   /* 当前是否处于“点击开始后”的记忆会话 */\n'
              'const ICO_REFRESH=\'<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20.4 12a8.4 8.4 0 1 1-2.5-5.9"/><path d="M20.7 3.3v4.7h-4.7"/></svg>\';\n'
              'const ICO_ARROW=\'<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12h14.5"/><path d="M13.2 6.2L19.5 12l-6.3 5.8"/></svg>\';', 1)

open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s))
