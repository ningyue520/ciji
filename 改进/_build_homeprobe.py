# -*- coding: utf-8 -*-
"""生成「真实首页」取证页：主程序 + 一份可控的种子数据（无开屏层）。

  为什么单独做一个：开屏试验.html 前面有 3 秒动画，量版式要等它跑完，
  而且它把主题写死成 light。这个只做一件事 —— 打开就是首页，
  行数 / 主题 / 视口都能用 URL 参数指定：

      ../../源码/首页试验.html?theme=dark&rows=3
      rows=2（不带「昨日遗留」）/ rows=3（三档齐全）

  产出：下方中文释义版/源码/首页试验.html（已 gitignore）
"""
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APP = os.path.join(ROOT, '下方中文释义版', '源码', '词记主程序.html')
OUT = os.path.join(ROOT, '下方中文释义版', '源码', '首页试验.html')

GLUE = r'''
/* ================================================================
   首页取证：可控种子数据（不进正式包）
   ================================================================ */
(function(){
  var qs = new URLSearchParams(location.search);
  var rows = parseInt(qs.get('rows') || '3', 10);
  var th = qs.get('theme') || 'dark';
  try{
    settings.theme = th;
    applyTheme();
  }catch(e){}

  function seed(){
    try{
      if(typeof words === 'undefined' || !words || !words.length) return;
      var now = Date.now(), t0 = todayStart(), D = 86400000;
      var pool = words.filter(function(w){ return w && w.word && !w.archived && !w.learnedAt; });
      var p = 0;
      function take(n, patch){
        for(var k = 0; k < n && p < pool.length; k++, p++) Object.assign(pool[p], patch);
      }
      if(rows === 3) take(14, {learnedAt: t0 - D, nextReviewAt: now - 3600000, stage: 1, reviewCount: 2, lastResultAt: t0 - D + 60000});
      take(22, {learnedAt: t0, nextReviewAt: now - 60000, stage: 0, reviewCount: 0});
      take(19, {learnedAt: t0 - 6 * D, nextReviewAt: now - 7200000, stage: 3, reviewCount: 6, lastResultAt: t0 - D});
      /* 未来才到期的词：让首页底部那行「下一轮复习 16 分 43 秒」出现（截图里的状态）。
         ?cd=0 关掉。 */
      if(qs.get('cd') !== '0') take(6, {learnedAt: t0, nextReviewAt: now + 1003000, stage: 2, reviewCount: 1});
      studyStats.days = studyStats.days || {};
      var hist = [58, 64, 71, 49, 82, 66, 83];
      for(var d = 0; d < 7; d++){
        var dt = new Date(); dt.setHours(0, 0, 0, 0); dt.setDate(dt.getDate() - (6 - d));
        var ok = Math.round(hist[d] * 0.82);
        studyStats.days[dayKey(dt.getTime())] = {ok: ok, ng: hist[d] - ok, nw: 0};
      }
    }catch(e){}
  }
  seed();
  try{ renderHome(); }catch(e){ console.log('renderHome: ' + e.message); }
})();
'''

app = io.open(APP, encoding='utf-8').read()
k = app.rindex('</body>')
app = app[:k] + '<script>\n' + GLUE + '\n</script>\n' + app[k:]
io.open(OUT, 'w', encoding='utf-8').write(app)
print('built:', OUT, '%.1f KB' % (len(app.encode('utf-8')) / 1024))
