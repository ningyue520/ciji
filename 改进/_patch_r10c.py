# -*- coding: utf-8 -*-
"""r10c：抽 revealMean、卡片详情接线、翻面样式、演示队列、toast 瘦身"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# ------------------------------------------------ 1) 抽 revealMean
rep(u"""    else if(act==="mask"){
      pop();
      speakWord(w);           /* 展开释义同时朗读单词（记意思也记发音） */
      const mean=card.querySelector(".mean");
      mean.innerHTML=(w.meanings||[]).map(m=>'<div class="sense">'+(m.pos?'<span class="pos">'+m.pos+'</span>':'')+keyFirstHtml(m.text)+'</div>').join("");
      mean.dataset.act="speak";
      mean.scrollTop=0;
      /* 单义项：放大字号（B 方案），短释义再放大一档 */
      const _ms=(w.meanings||[]);
      const _single=_ms.length===1;
      mean.classList.toggle("single", _single);
      mean.classList.toggle("single-big", _single && String(_ms[0].text||"").length<=8);
      layoutCards();          /* 卡变高，下方卡片平滑下移 */
      fitMeanBox(mean, card);  /* 按行数自适应，尽量一屏放完整行 */
    }""",
u"""    else if(act==="mask"){
      pop();
      speakWord(w);           /* 展开释义同时朗读单词（记意思也记发音） */
      revealMean(card, w);
    }""", "抽出 revealMean")

rep(u"""/* ===== 释义框：按内容量自适应，尽量「一行不多」=====""",
u"""/* 展开释义（点遮罩 / 从详情翻回正面时恢复现场，都走这里） */
function revealMean(card, w){
  const mean=card.querySelector(".mean");
  if(!mean) return;
  mean.innerHTML=(w.meanings||[]).map(m=>'<div class="sense">'+(m.pos?'<span class="pos">'+m.pos+'</span>':'')+keyFirstHtml(m.text)+'</div>').join("");
  mean.dataset.act="speak";
  mean.scrollTop=0;
  /* 单义项：放大字号（B 方案），短释义再放大一档 */
  const _ms=(w.meanings||[]);
  const _single=_ms.length===1;
  mean.classList.toggle("single", _single);
  mean.classList.toggle("single-big", _single && String(_ms[0].text||"").length<=8);
  layoutCards();          /* 卡变高，下方卡片平滑下移 */
  fitMeanBox(mean, card);  /* 按行数自适应，尽量一屏放完整行 */
}

/* ===== 释义框：按内容量自适应，尽量「一行不多」=====""", "revealMean 定义")

# ------------------------------------------------ 2) 卡片里的「详情」改成翻面
rep(u"""    else if(act==="detail"){
      openDetail(id);
    }
  });
  /* 屏幕旋转 / 窗口尺寸变化：卡高按舞台重新钉一遍（一屏一张依赖固定高度） */""",
u"""    else if(act==="detail"){
      openCardDetail(card, w);   /* 整张卡翻到背面看详情（不再跳独立页面） */
    }
  });
  /* 屏幕旋转 / 窗口尺寸变化：卡高按舞台重新钉一遍（一屏一张依赖固定高度） */""",
"详情改为翻面")

# ------------------------------------------------ 3) toast 瘦身：认识后不再弹
rep(u"""    w.nextReviewAt=now+INTERVALS[0];
    toast("认识 \u00b7 下轮 1小时 后复习");
  } else if(w.stage < MAX_STAGE){""",
u"""    w.nextReviewAt=now+INTERVALS[0];
    /* 不再弹「认识 · 下轮 X 后复习」：进度条和右上角计数已经把结果说清楚了，
       每答一个词弹一次、还会叠加，纯干扰（用户 2026-10-23 反馈） */
  } else if(w.stage < MAX_STAGE){""", "去掉首次认识 toast")

rep(u"""    if(w.stage>=MAX_STAGE) toast("记忆巅峰 \u00b7 60 天后继续复习");
    else toast("认识 \u00b7 下轮 "+INTERVAL_NAMES[w.stage]+" 后复习");""",
u"""    if(w.stage>=MAX_STAGE) toast("\u8bb0\u5fc6\u5dc5\u5cf0 \u00b7 60 \u5929\u540e\u7ee7\u7eed\u590d\u4e60");""",
"去掉逐词认识 toast")

rep(u"""  } else {
    /* L7 最高等级：答对保持 L7，60 天循环，不毕业消失 */
    w.nextReviewAt=now+INTERVALS[MAX_STAGE];
    toast("记忆稳定 \u00b7 60 天后继续复习");
  }""",
u"""  } else {
    /* L7 最高等级：答对保持 L7，60 天循环，不毕业消失 */
    w.nextReviewAt=now+INTERVALS[MAX_STAGE];
  }""", "去掉 L7 toast")

# toast 同时只留一条，避免叠加
rep(u"""function toast(msg){
  const wrap=document.getElementById("toastWrap");
  const el=document.createElement("div");
  el.className="toast"; el.textContent=msg;
  wrap.appendChild(el);""",
u"""function toast(msg){
  const wrap=document.getElementById("toastWrap");
  /* 同时只留一条：连着答词时旧的还没消失，新的又叠上来，屏幕上会糊一片 */
  wrap.innerHTML="";
  const el=document.createElement("div");
  el.className="toast"; el.textContent=msg;
  wrap.appendChild(el);""", "toast 不叠加")

# ------------------------------------------------ 4) 调试版把 10 个带数据的词排到队首
rep(u"""  const session=buildSession();
  if(!session.length){""",
u"""  let session=buildSession();
  /* 调试版：把带完整词条数据的 10 个词排到队首，方便直接翻详情看效果。
     正式版（__WN_DEBUG=false）不插队。 */
  if(window.__WN_DEBUG && typeof WN_DETAIL_WORDS!=="undefined"){
    const demo=WN_DETAIL_WORDS.map(k=>words.find(w=>String(w.word).toLowerCase()===k)).filter(Boolean);
    const seen=new Set(demo.map(w=>String(w.id)));
    session=demo.concat(session.filter(w=>!seen.has(String(w.id))));
  }
  if(!session.length){""", "演示队列")

io.open(P, "w", encoding="utf-8").write(s)
print("完成")
