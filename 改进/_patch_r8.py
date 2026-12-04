# -*- coding: utf-8 -*-
"""r8：详情页照 Demo 重做 + 释义框按行数自适应（不再出现半截行）

1) 详情页：单词+音标同排（点词发音，去掉单独朗读键）、右上角圆形图标、
   胶囊元信息、分区标题带渐隐横线、义项左侧竖条 + 例句、
   常用搭配 / 近义词辨析 / 易混提醒。数据没有的分区自动不渲染。
2) 释义框：五档内边距/行距/字号，能放下就停；放不下才滚动，
   底部给渐隐 + 淡色小箭头提示「下面还有」。
"""
import io, re, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()
orig = s

def rep(old, new, tag):
    global s
    if old not in s:
        print("!! 未找到锚点:", tag); sys.exit(1)
    if s.count(old) != 1:
        print("!! 锚点不唯一(%d):" % s.count(old), tag); sys.exit(1)
    s = s.replace(old, new, 1)
    print("ok:", tag)

# ---------------------------------------------------------------- 1. 详情页 CSS
old_css = u"""/* ================= 单词详情 ================= */
.dt-head{text-align:center;padding:8px 0 2px;}
.dt-word{font-size:32px;font-weight:700;letter-spacing:-.4px;line-height:1.15;word-break:break-word;}
.dt-phon{font-size:13px;color:var(--ink-soft);margin-top:3px;letter-spacing:.3px;}
.dt-means{margin-top:16px;background:var(--paper);border:1px solid var(--paper-line);border-radius:12px;padding:6px 14px;}
.dt-mean{font-size:14.5px;line-height:1.62;padding:8px 0;border-bottom:1px dashed var(--paper-line);}
.dt-mean:last-child{border-bottom:none;}
.dt-mean .pos{color:#B9812F;font-weight:800;margin-right:6px;font-size:11.5px;}
.dt-meta{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px;justify-content:center;}
.dt-tag{font-size:10.5px;color:var(--ink-soft);border:1px solid var(--paper-line);border-radius:999px;padding:3px 9px;}
.dt-acts{display:flex;gap:8px;margin-top:18px;}
.dt-acts .btn{flex:1;height:42px;display:flex;align-items:center;justify-content:center;}
/* 底部返回：顶栏已有 ‹ 箭头，这里退成弱化文字链，避免两个「返回」打架 */
.dt-foot{text-align:center;margin-top:18px;}
.dt-link{padding:8px 14px;font-size:12px;color:var(--ink-soft);background:transparent;border:none;cursor:pointer;letter-spacing:.3px;}
.dt-link:active{opacity:.55;}"""

new_css = u"""/* ================= 单词详情 v2（照 Demo 版式，2026-10-23） =================
   和旧版最大的区别：旧版是「居中的单词 + 一个灰框 + 底部一排按钮」，
   信息密度低、看着像表单；新版把义项、例句、搭配、近义词、易混按区排开，
   每个区给一条渐隐横线分隔，读起来像一页词条而不是一个弹窗。
   ⚠ 不放单独的「朗读」键：直接点单词/音标发音（词条页点词就发音是直觉操作）。 */
#detailWrap{
  /* 详情页的一整套配色都收在这几个变量里，深浅三套主题各自覆盖，后面不用写三遍 */
  --dt-def:#2E2922; --dt-soft:#847B69; --dt-line:#E2D6B8;
  --dt-hl:#A8352B;  --dt-bar:#D6C39A;
  --dt-chipbg:#FAF4E4; --dt-chipbd:#E2D6B8; --dt-chipfg:#8D7E5A;
  --dt-lvbg:#FCF2DC;  --dt-lvbd:#E6CB96;   --dt-lvfg:#A87A24;
  padding:0 0 14px;
}
body.theme-dark #detailWrap{
  --dt-def:#EDEFF3; --dt-soft:#8E96A3; --dt-line:#2A2F39;
  --dt-hl:#F09A8C;  --dt-bar:#4C4632;
  --dt-chipbg:#171B21; --dt-chipbd:#2A3039; --dt-chipfg:#98A0AE;
  --dt-lvbg:#2A2412;   --dt-lvbd:#5A4520;   --dt-lvfg:#F0B44C;
}
body.theme-navy #detailWrap{
  --dt-def:#E7EEF6; --dt-soft:#8FA3BA; --dt-line:#24384F;
  --dt-hl:#F09A8C;  --dt-bar:#3E4A33;
  --dt-chipbg:#122436; --dt-chipbd:#24384F; --dt-chipfg:#93A7BE;
  --dt-lvbg:#23301B;   --dt-lvbd:#4A5A2A;   --dt-lvfg:#E8B95A;
}
.dt2-top{display:flex;align-items:center;gap:7px;padding:2px 0 0;}
.dt2-head{flex:1;min-width:0;display:flex;align-items:baseline;gap:9px;flex-wrap:wrap;}
/* 单词沿用衬线体，跟卡片上的字形保持一致 */
.dt2-word{
  font-family:Georgia,"Times New Roman",serif;
  font-size:30px;font-weight:700;letter-spacing:-.6px;line-height:1.2;
  color:var(--dt-def);cursor:pointer;word-break:break-word;
}
.dt2-word:active{color:var(--dt-hl);}
.dt2-phon{font-size:13px;color:var(--dt-soft);letter-spacing:.2px;cursor:pointer;}
.dt2-x{
  flex:none;width:34px;height:34px;display:flex;align-items:center;justify-content:center;
  border:1.5px solid var(--dt-line);border-radius:11px;
  background:var(--dt-chipbg);color:var(--dt-soft);cursor:pointer;
  transition:background .15s,color .15s,border-color .15s;
}
.dt2-x:active{transform:scale(.94);}
.dt2-x.on{color:var(--dt-lvfg);border-color:var(--dt-lvbd);background:var(--dt-lvbg);}

.dt2-chips{display:flex;flex-wrap:wrap;gap:7px;margin-top:14px;}
.dt2-chip{
  font-size:11.5px;line-height:1;padding:6px 10px;border-radius:999px;
  border:1px solid var(--dt-chipbd);background:var(--dt-chipbg);color:var(--dt-chipfg);
  letter-spacing:.2px;white-space:nowrap;
}
.dt2-chip.lv{background:var(--dt-lvbg);border-color:var(--dt-lvbd);color:var(--dt-lvfg);font-weight:700;}
.dt2-chip.due{background:#FBF1EF;border-color:#E8C9C4;color:#A4443C;}

.dt2-sec{margin-top:24px;}
.dt2-h{
  display:flex;align-items:center;gap:10px;
  font-size:11.5px;font-weight:600;letter-spacing:1.6px;color:var(--dt-soft);
}
/* 标题右边那条渐隐的细线：不用画满，读到一半自然消失，不会把视线拉到右边缘 */
.dt2-h::after{
  content:"";flex:1;height:1px;
  background:linear-gradient(to right,var(--dt-line),transparent);
}

/* 义项块：左边一条 2.5px 竖线把「释义 + 例句」圈成一组，比加边框轻 */
.dt2-sense{position:relative;margin-top:15px;padding-left:12px;}
.dt2-sense::before{
  content:"";position:absolute;left:0;top:4px;bottom:4px;width:2.5px;border-radius:2px;
  background:var(--dt-bar);
}
.dt2-sense + .dt2-sense{margin-top:22px;}
.dt2-def{font-size:15.5px;font-weight:700;line-height:1.55;color:var(--dt-def);letter-spacing:.1px;}
.dt2-def .pos{font-weight:800;color:var(--dt-def);margin-right:2px;}
.dt2-freq{
  display:inline-block;margin-left:7px;padding:2px 6px;border-radius:5px;
  background:var(--dt-chipbg);border:1px solid var(--dt-chipbd);color:var(--dt-chipfg);
  font-size:10px;font-style:normal;font-weight:600;vertical-align:2px;letter-spacing:.3px;
}
.dt2-ex{margin-top:9px;}
.dt2-ex:first-of-type{margin-top:11px;}
.dt2-en{
  font-family:Georgia,"Times New Roman",serif;
  font-size:14px;line-height:1.62;color:#4A4238;letter-spacing:.1px;
}
.dt2-cn{font-size:12.5px;line-height:1.6;color:var(--dt-soft);margin-top:2px;}
/* 例句里的这个词本身标红加粗（Demo 的做法），中文里对应的义项同样标出来 */
.dt2-en .hl,.dt2-cn .hl{color:var(--dt-hl);font-weight:700;font-style:normal;}
body.theme-dark .dt2-en{color:#CFD4DD;}
body.theme-navy .dt2-en{color:#CFDAE7;}

.dt2-phrase{display:flex;align-items:baseline;gap:9px;margin-top:12px;flex-wrap:wrap;}
.dt2-phrase .en{font-family:Georgia,"Times New Roman",serif;font-size:14px;color:var(--dt-def);}
.dt2-phrase .cn{font-size:12.5px;color:var(--dt-soft);}
.dt2-syn{margin-top:15px;font-size:13px;line-height:1.75;color:#5F584A;}
.dt2-syn .w{font-family:Georgia,"Times New Roman",serif;font-size:14.5px;font-weight:700;color:var(--dt-def);}
.dt2-syn .c{color:var(--dt-soft);}
.dt2-conf{margin-top:13px;font-size:13px;line-height:1.8;color:#5F584A;}
.dt2-conf .w{font-family:Georgia,"Times New Roman",serif;font-weight:700;color:var(--dt-def);margin-right:8px;}
body.theme-dark .dt2-syn,body.theme-dark .dt2-conf{color:#AAB2BF;}
body.theme-navy .dt2-syn,body.theme-navy .dt2-conf{color:#A6B6C8;}
.dt2-empty{margin-top:15px;font-size:12.5px;line-height:1.85;color:var(--dt-soft);}"""

rep(old_css, new_css, "详情页 CSS")

# ------------------------------------------------- 2. 释义框：内边距/行距/字号改用变量
rep(u""".card .mean{
  margin:0;padding:var(--cd-mean-pad);
  height:var(--cd-mean-mh);flex:0 1 var(--cd-mean-mh);min-height:88px;""",
    u""".card .mean{
  margin:0;padding:var(--mt-pad,var(--cd-mean-pad));
  /* position:relative 是给底部「下面还有」箭头做定位基准的（sticky 需要） */
  position:relative;
  --mean-bg:#F1EAD5;
  height:var(--cd-mean-mh);flex:0 1 var(--cd-mean-mh);min-height:88px;""",
    "mean 内边距变量")

rep(u""".card .mean>:first-child{margin-top:auto;}
.card .mean>:last-child{margin-bottom:auto;}""",
    u"""/* 首尾 auto 外边距让内容少时垂直居中。
   ⚠ 用 div:*-of-type 而不是 :first-child / :last-child ——
   底部那个「下面还有」的箭头是 <span>，用 :last-child 会把 auto 边距抢走，
   内容就贴到底部去了。 */
.card .mean>div:first-of-type{margin-top:auto;}
.card .mean>div:last-of-type{margin-bottom:auto;}""",
    "mean 居中改为 of-type")

rep(u"""/* 内容超出框高时改贴顶：justify-content:center 在溢出状态下会把顶部内容
   居中裁掉且滚不上来（老 bug：第一行只剩半截）。CSS 的 safe center 在本机
   WebView 里只被接受、不生效，所以由 JS 判定后挂这个 class 兜底。
   同时上下内边距收到 20px —— 框被内容挤矮时 29px 太奢侈，可见行数会掉到 2 行 */
.card .mean.is-overflow{
  justify-content:flex-start;
  padding-top:min(20px,var(--cd-mean-pad));
  padding-bottom:min(20px,var(--cd-mean-pad));
}""",
    u"""/* 内容超出框高时改贴顶：justify-content:center 在溢出状态下会把顶部内容
   居中裁掉且滚不上来（老 bug：第一行只剩半截）。CSS 的 safe center 在本机
   WebView 里只被接受、不生效，所以由 JS 判定后挂这个 class 兜底。
   内边距不在这里改 —— 现在由 fitMeanBox() 的分档统一给（见 --mt-pad）。 */
.card .mean.is-overflow{
  justify-content:flex-start;
}""",
    "is-overflow 去掉 padding 覆盖")

rep(u""".card .mean .sense{
  display:block;
  font-size:var(--cd-mean-fs);line-height:1.62;padding:2px 0;
  word-break:keep-all;overflow-wrap:break-word;
}
.card .mean .sense + .sense{border-top:1px dashed #D0C3A3;margin-top:8px;padding-top:8px;}""",
    u""".card .mean .sense{
  display:block;
  font-size:var(--mt-fs,var(--cd-mean-fs));
  line-height:var(--mt-lh,1.62);
  padding:var(--mt-sp,2px) 0;
  word-break:keep-all;overflow-wrap:break-word;
}
/* 行距由 --mt-gap 统一控制（+1px 是虚线自己的高度，补回来间距才均匀） */
.card .mean .sense + .sense{
  border-top:1px dashed #D0C3A3;
  margin-top:var(--mt-gap,8px);
  padding-top:calc(var(--mt-gap,8px) + 1px);
}

/* ---- 底部「下面还有」提示 ----
   以前义项多的时候，最后一行永远被截掉一半，得先拖一下才知道后面还有。
   sticky + bottom:0 让它一直贴在可视区底边（不随内容滚走），
   height:0 不占位置；上面压一层纸色渐隐，把那半截行糊掉，
   视觉上就只看见完整的 4 行 + 一个小箭头。滚到底自动淡出。 */
.card .mean .mean-more{
  position:sticky;bottom:0;flex:0 0 auto;
  display:none;width:100%;height:0;margin:0;
  pointer-events:none;z-index:2;
}
.card .mean.has-more .mean-more{display:block;}
.card .mean .mean-more::before{
  content:"";position:absolute;left:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));right:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));
  bottom:0;height:32px;
  background:linear-gradient(to bottom,rgba(241,234,213,0),rgba(241,234,213,.97));
}
.card .mean .mean-more::after{
  content:"";position:absolute;left:50%;bottom:6px;width:7px;height:7px;
  border-right:1.6px solid #BCAE8E;border-bottom:1.6px solid #BCAE8E;
  border-radius:1px;
  transform:translateX(-50%) rotate(45deg);
  animation:moreHint 1.9s ease-in-out infinite;
}
@keyframes moreHint{
  0%,100%{transform:translateX(-50%) translateY(-1.5px) rotate(45deg);opacity:.5;}
  50%    {transform:translateX(-50%) translateY(1.5px)  rotate(45deg);opacity:.95;}
}
.card .mean.at-end .mean-more{opacity:0;transition:opacity .2s;}""",
    "sense 变量 + 滚动提示")

# 深色/深蓝主题的释义框底色变量
rep(u"body.theme-dark .card .mean{background:#101318;border-color:#252932;}",
    u"""body.theme-dark .card .mean{background:#101318;border-color:#252932;--mean-bg:#101318;}
body.theme-dark .card .mean .mean-more::before{
  background:linear-gradient(to bottom,rgba(16,19,24,0),rgba(16,19,24,.97));
}
body.theme-dark .card .mean .mean-more::after{border-color:#5C6472;}""",
    "深色释义框底色")

rep(u"body.theme-navy .card .mean{background:#0E1F33;border-color:#24384F;}",
    u"""body.theme-navy .card .mean{background:#0E1F33;border-color:#24384F;--mean-bg:#0E1F33;}
body.theme-navy .card .mean .mean-more::before{
  background:linear-gradient(to bottom,rgba(14,31,51,0),rgba(14,31,51,.97));
}
body.theme-navy .card .mean .mean-more::after{border-color:#54697F;}""",
    "深蓝释义框底色")

io.open(P, "w", encoding="utf-8").write(s)
print("CSS 部分完成，长度 %d -> %d" % (len(orig), len(s)))
