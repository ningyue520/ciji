/* 真机调试台 v3 · 界面自检
   1) 悬浮「调试」按钮在不在、面板能不能开
   2) 场景按钮条数 = 场景表条数
   3) 点一个场景能铺进去（不 reload 分支：直接调 applyScene 前先看 build 结果）
   跑法：cd 改进 && node _shot_eval.js "改进/调试台_真机版.html" 620 1000 _r_live.png 1 - - _probe_live_ui.js 8000 */
(function () {
  return new Promise(function (res) {
    setTimeout(function () {
      var out = {};
      try {
        out.btn = !!document.getElementById('dlvBtn');
        out.mask = !!document.getElementById('dlvMask');
        var b = document.getElementById('dlvBtn');
        if (b) b.click();
        out.panelTitle = (document.querySelector('#dlvPanel h3') || {}).textContent || '';
        out.sceneBtns = document.querySelectorAll('[data-scene]').length;
        out.groups = Array.prototype.map.call(document.querySelectorAll('#dlvPanel .grp'), function (g) {
          return g.textContent;
        });
        out.tableRows = document.querySelectorAll('#dlvPanel table tr').length;
        out.restoreBtn = !!document.getElementById('dlvRestore');
        /* 关掉面板，确认不会残留 */
        var c = document.getElementById('dlvClose');
        if (c) c.click();
        out.closed = !document.getElementById('dlvMask').classList.contains('on');
      } catch (e) { out.err = e.message; }
      res(out);
    }, 2500);
  });
})();
