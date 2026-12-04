/* 详情翻面「卡顿」成本基线探针（2026-11-08）
   量：① 第一次点详情时注入 4 个拓展 js 的耗时；② 拼一篇详情 HTML 的耗时；
       ③ 把 HTML 解析进 DOM 的耗时。这三项如果发生在翻面动画中途，就会掉帧。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html>" 360 800 x.png 1 - - _probe_flip_cost.js 4500
*/
(async function(){
  var o={};
  var w=(typeof words!=='undefined' && words.length) ? words[0] : null;
  if(!w){ o.error='词库还没准备好'; return o; }
  o.word=w.word;
  var t0=performance.now();
  ensureExtData(function(){ window.__extDoneAt=performance.now(); });
  var injected=performance.now()-t0;
  o.injectMs=+injected.toFixed(1);
  /* 等到 4 个脚本都解析完（最多 8 秒） */
  var t1=performance.now();
  for(var i=0;i<80 && (typeof _extLoaded==='undefined' || _extLoaded!==2);i++){
    await new Promise(function(r){setTimeout(r,100);});
  }
  o.extParseMs=+(performance.now()-t1).toFixed(1);
  o.extState=(typeof _extLoaded!=='undefined')?_extLoaded:'n/a';
  /* 拼 HTML */
  var t2=performance.now();
  var html=detailCardHtml(w);
  o.buildHtmlMs=+(performance.now()-t2).toFixed(1);
  o.htmlChars=html.length;
  /* 解析进离屏节点 */
  var t3=performance.now();
  var holder=document.createElement('div'); holder.innerHTML=html;
  o.parseHtmlMs=+(performance.now()-t3).toFixed(1);
  /* 再拼一次（数据已到货）看差异 */
  var t4=performance.now();
  var html2=detailCardHtml(w);
  o.buildHtmlMsAfter=+(performance.now()-t4).toFixed(1);
  o.htmlCharsAfter=html2.length;
  /* 抽样 200 个词，找内容最长的那篇：确认「拼 HTML」不是瓶颈 */
  var maxLen=0,maxWord='',maxMs=0;
  for(var k=0;k<200 && k<words.length;k++){
    var ts=performance.now();
    var hh=detailCardHtml(words[k]);
    var dt=performance.now()-ts;
    if(hh.length>maxLen){ maxLen=hh.length; maxWord=words[k].word; maxMs=dt; }
  }
  o.longest={word:maxWord,chars:maxLen,buildMs:+maxMs.toFixed(2)};
  return o;
})()
