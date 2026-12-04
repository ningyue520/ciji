# -*- coding: utf-8 -*-
"""r10a：** 高亮 + 10 词真实词条数据 + 近义词互换标记 + 易混助记行"""
import io, json, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
D = r"D:\软件实现\单词记忆软件\改进\_detail10.json"
s = io.open(P, encoding="utf-8").read()
data = io.open(D, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# ------------------------------------------------ 1) ** 标记 -> 高亮
rep(u"""function dtEnHtml(text, word){
  const esc=escHtml(String(text||""));
  if(!word) return esc;""",
u"""/* 拓展词条数据里用 **词** 标出了要强调的部分（中英都有），
   先整体转义再把 ** 换成高亮，比按词形正则猜更准 */
function mdHl(text){
  const esc=escHtml(String(text||""));
  if(esc.indexOf("**")<0) return null;
  return esc.replace(/\\*\\*([^*]+)\\*\\*/g,'<b class="hl">$1</b>');
}
function dtEnHtml(text, word){
  const h=mdHl(text);
  if(h!==null) return h;
  const esc=escHtml(String(text||""));
  if(!word) return esc;""", "dtEnHtml 支持 **")

rep(u"""function dtCnHtml(text, def){
  const esc=escHtml(String(text||""));
  const cands=String(def||"").split(""",
u"""function dtCnHtml(text, def){
  const h=mdHl(text);
  if(h!==null) return h;
  const esc=escHtml(String(text||""));
  const cands=String(def||"").split(""", "dtCnHtml 支持 **")

# 搭配里的短语也支持 **
rep(u"""  const ph=(d.phrases||d.collocations||[]).map(p=>
    '<div class="dt2-phrase"><span class="en">'+escHtml(p.en||p.phrase||"")+'</span>'
    +'<span class="cn">'+escHtml(p.cn||p.text||"")+'</span></div>').join("");""",
u"""  const ph=(d.phrases||d.collocations||[]).map(p=>
    '<div class="dt2-phrase"><span class="en">'+dtEnHtml(p.en||p.phrase||"", w.word)+'</span>'
    +'<span class="cn">'+escHtml(p.cn||p.text||"")+'</span></div>').join("");""", "搭配高亮")

# ------------------------------------------------ 2) 近义词：加 ≈ / ≠ 标记
rep(u"""  const syn=(d.synonyms||d.syn||[]).map(p=>
    '<div class="dt2-syn"><span class="w">'+escHtml(p.word||"")+'</span>'
    +(p.cn?' <span class="c">'+escHtml(p.cn)+'</span>':'')
    +(p.note?'<span class="c"> \u2014\u2014 '+escHtml(p.note)+'</span>':'')
    +'</div>').join("");""",
u"""  /* swap 来自词条数据：≈ 可替换 / ≈? 部分可换 / ≠ 意思不同不能换。
     用一个小符号标出来，比只看文字说明快。 */
  const swMark=v=>{
    if(!v) return "";
    const cls = v.indexOf("\u2260")>=0 ? "no" : (v.indexOf("?")>=0 ? "part" : "yes");
    return '<i class="sw '+cls+'">'+escHtml(v)+'</i>';
  };
  const syn=(d.synonyms||d.syn||[]).map(p=>
    '<div class="dt2-syn">'+swMark(p.swap)+'<span class="w">'+escHtml(p.word||"")+'</span>'
    +(p.cn?' <span class="c">'+escHtml(p.cn)+'</span>':'')
    +(p.note?'<span class="c"> \u2014\u2014 '+escHtml(p.note)+'</span>':'')
    +'</div>').join("");""", "近义词互换标记")

# ------------------------------------------------ 3) 易混提醒：key + 助记 tip
rep(u"""  const conf=(d.confuse||d.confusables||[]).map(p=>
    '<div class="dt2-conf"><b class="w">'+escHtml(p.words||p.word||"")+'</b>'
    +escHtml(p.note||p.text||'')+'</div>').join("");""",
u"""  /* 一条易混 = 词组 + 区别说明 + 助记（tip 是词条数据里另给的一句口诀，单独一行更轻） */
  const conf=(d.confuse||d.confusables||[]).map(p=>
    '<div class="dt2-conf"><b class="w">'+escHtml(p.words||p.word||"")+'</b>'
    +escHtml(p.note||p.text||'')
    +(p.tip?'<span class="dt2-tip">'+dtEnHtml(p.tip, w.word)+'</span>':'')
    +'</div>').join("");""", "易混助记")

# ------------------------------------------------ 4) 词条数据 + 挂载
anchor = u"/* ================= 单词详情 ================= */"
payload = u"""/* ================= 词条扩展数据（10 词试做） =================
   来源：拓展/08_第一梯队_971词/05_json/第一批971_汇总.json（968 词已整批完工）
   这里先塞 10 个词的成品，用来验证详情页版式；跑通之后再整批迁移。
   结构：{ 单词: {senses:[{pos,def,freq,ex:[{en,zh}]}], phrases:[{en,cn}],
                  synonyms:[{word,cn,note,swap}], confuse:[{words,note,tip}]} }
   ⚠ 文案里的 **xx** 是要高亮的部分（中英都有），由 mdHl() 转换。 */
const WN_DETAILS=""" + data + u""";
const WN_DETAIL_WORDS=""" + json.dumps(json.loads(data) and list(json.loads(data).keys()), ensure_ascii=False) + u""";

/* ================= 单词详情 ================= */"""
rep(anchor, payload, "插入词条数据")

# 挂到单词对象上（rebuildWords 里，导入/重置后也会重新挂）
rep(u"""  if(progress){
    const pmap=new Map(progress.map(p=>[p.id,p]));
    words.forEach(w=>{ const p=pmap.get(w.id); if(p) Object.assign(w,p); });
  }
  return words;""",
u"""  if(progress){
    const pmap=new Map(progress.map(p=>[p.id,p]));
    words.forEach(w=>{ const p=pmap.get(w.id); if(p) Object.assign(w,p); });
  }
  /* 挂词条扩展数据（例句/搭配/近义词/易混）。没有的词保持 undefined，详情页自动降级成只有义项。 */
  if(typeof WN_DETAILS!=="undefined"){
    words.forEach(w=>{
      const d=WN_DETAILS[String(w.word).toLowerCase()];
      if(d) w.detail=d;
    });
  }
  return words;""", "rebuildWords 挂数据")

io.open(P, "w", encoding="utf-8").write(s)
print("完成，长度 %d" % len(s))
