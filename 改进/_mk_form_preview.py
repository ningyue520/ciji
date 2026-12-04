# -*- coding: utf-8 -*-
"""造一个「词形家族」预览页（只给截图验收用，不是产物）。

把词记主程序.html 里的 <style> 全量搬过来，保证配色/字号跟 App 里一致；
body 的 class 用 URL 参数 ?t=light|dark|navy|ice 切换，一次生成四张截图。
"""
import re, os, sys

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "下方中文释义版/源码/词记主程序.html")
FORMJS = os.path.join(ROOT, "下方中文释义版/源码/wordnote_form.js")
OUT = os.path.join(ROOT, "改进/_preview_form.html")

html = open(SRC, encoding="utf-8").read()
css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S))

page = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=360">
<title>词形家族预览</title>
<style>%s</style>
<style>
  body{margin:0;background:var(--paper,#FBF7EC);}
  .pv-wrap{width:360px;padding:10px 16px 20px;}
  .pv-t{font-size:12px;color:#888;margin:6px 0 2px;font-family:sans-serif;}
</style>
</head><body>
<script>
(function(){
  var t=(new URLSearchParams(location.search).get('t')||'light');
  document.body.className = t==='navy' ? 'mobile-mode theme-dark theme-navy'
                          : t==='ice'  ? 'mobile-mode theme-light theme-ice'
                          : 'mobile-mode theme-'+t;
})();
</script>
<script src="../下方中文释义版/源码/wordnote_form.js"></script>
<div class="pv-wrap"><div id="detailWrap"><div id="pv"></div></div></div>
<script>
function escHtml(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
function dtSection(title, inner){
  if(!inner) return "";
  return '<section class="dt2-sec"><h4 class="dt2-h">'+title+'</h4>'+inner+'</section>';
}
const FORM_GRP=["名词","动词","形容词","副词","否定 · 反义"];
const FORM_INF_TITLE=["动词三态","名词复数","比较级 · 最高级"];
function dtFormHtml(w){
  if(typeof WN_FORM==="undefined") return "";
  const f=WN_FORM[String(w||"").toLowerCase()];
  if(!f) return "";
  let html="";
  (f.i||[]).forEach(t=>{
    const irr=(t[t.length-1]===1);
    let rows="";
    if(t[0]===0){
      rows=[["过去式",t[2]],["过去分词",t[3]],["现在分词",t[4]],["三单",t[5]]]
        .map(x=>'<span class="dt2-fi-kv"><b>'+x[0]+'</b>'+escHtml(x[1])+'</span>').join("");
    }else if(t[0]===1){
      rows='<span class="dt2-fi-kv"><b>复数</b>'+escHtml(t[2])+'</span>';
    }else if(t[0]===2){
      rows='<span class="dt2-fi-kv"><b>比较级</b>'+escHtml(t[2])+'</span>'
          +'<span class="dt2-fi-kv"><b>最高级</b>'+escHtml(t[3])+'</span>';
    }
    if(!rows) return;
    html+='<div class="dt2-fi">'
        +'<div class="dt2-fi-h">'+FORM_INF_TITLE[t[0]]
          +'<i class="dt2-tag'+(irr?" irr":"")+'">'+(irr?"不规则":"规则")+'</i></div>'
        +'<div class="dt2-fi-rows">'+rows+'</div></div>';
  });
  const byGrp={};
  (f.d||[]).forEach(r=>{ (byGrp[r[0]]=byGrp[r[0]]||[]).push(r); });
  Object.keys(byGrp).sort().forEach(g=>{
    const gi=+g;
    if(!(gi>=0 && gi<=4)) return;
    const rows=byGrp[g].map(r=>
      '<div class="dt2-frow"><span class="fw">'+escHtml(r[1])+'</span>'
      +(r[3]?'<span class="fcn">'+escHtml(r[3])+'</span>':'')
      +(r[4]?'<i class="frel">'+escHtml(r[4])+'</i>':'')
      +'</div>');
    const SHOW=6;
    const inner=rows.length>SHOW
      ? rows.slice(0,SHOW).join("")
        +'<div class="dt2-form-rest" hidden>'+rows.slice(SHOW).join("")+'</div>'
        +'<button class="dt2-more" data-formmore="'+rows.length+'">展开其余 '+(rows.length-SHOW)+' 条<i>▾</i></button>'
      : rows.join("");
    html+='<div class="dt2-fgrp"><div class="dt2-fgrp-h">'+FORM_GRP[gi]+'</div>'+inner+'</div>';
  });
  return html;
}
window.addEventListener('load',function(){
  const words=['act','run','good','beautiful','work'];
  document.getElementById('pv').innerHTML=words.map(function(w){
    return '<div class="pv-t">'+w+'</div>'+dtSection('词形家族', dtFormHtml(w));
  }).join('');
});
</script>
</body></html>
""" % css

open(OUT, "w", encoding="utf-8").write(page)
print("已生成", OUT, os.path.getsize(OUT), "字节")
