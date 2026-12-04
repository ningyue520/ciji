/* 规则验收调试台面板（2026-11-28）
   独立于主程序运行：复用主程序的真实调度函数，只把 words 换成测试词。
   面板自己画表、自己记结果，不碰主程序视图，也不写真实存档
   （配合 _build_debug_console.py 注入的内存版 localStorage）。
   期望值来源：window.__DBG_CASES（按 规则_三套方法整理版 生成）。 */
(function () {
  'use strict';

  var BASE = window.__DBG_BASE || Date.now();
  var CASES = (window.__DBG_CASES || []).filter(function (c) { return !c.disabled; });
  var ALL = window.__DBG_CASES || [];
  var state = {};          /* i -> {done, pass, bad, act, after} */

  /* ---------- 时间 ---------- */
  var __T = BASE;
  Date.now = function () { return __T; };

  function today0() {
    var d = new Date(__T);
    if (d.getHours() < 4) d.setDate(d.getDate() - 1);
    d.setHours(0, 0, 0, 0);
    return d.getTime();
  }

  function fmtDue(ts) {
    if (ts === null || ts === undefined) return '—';
    var dm = Math.round((ts - BASE) / 60e3), a = Math.abs(dm);
    if (a < 90) return (dm < 0 ? '-' : '+') + a + '分';
    if (a < 1440) return (dm < 0 ? '-' : '+') + (Math.round(a / 6) / 10) + '时';
    return (dm < 0 ? '-' : '+') + (Math.round(a / 144) / 10) + '天';
  }

  function mkWord(c) {
    return {
      id: 'dbg_' + c.i, bookIds: ['cet6'], word: c.label, phonetic: '',
      meanings: [{ pos: 'n.', text: '验收用例' }], freq: 0, mark: 0,
      stage: c.stage | 0, nextReviewAt: c.nextReviewAt,
      reviewCount: 0, lapseStreak: 0, okAt: null,
      lapseTotal: 0, lastResultAt: c.lastResultAt,
      markAt: null, archived: false, learnedAt: c.learnedAt,
      l1Miss: c.l1Miss0 || 0, inspBase: 0, inspFail: 0, createdAt: 0
    };
  }

  function only(c) {
    words.length = 0;
    var w = mkWord(c);
    words.push(w);
    try { settings.studyMode = 'word'; settings.reviewTip = false; } catch (e) {}
    return w;
  }

  function resetAll() {
    words.length = 0;
    CASES.forEach(function (c) { words.push(mkWord(c)); });
    try { settings.resetDay = ''; settings.dailyQuota = { d: '', used: 0 }; } catch (e) {}
  }

  /* ---------- 状态读取 ---------- */
  function actual(w) {
    var b = '';
    try { b = dueBucket(w, __T, today0()); } catch (e) { b = 'ERR'; }
    var inQueue = '';
    try {
      var g = sessionGroups(__T, today0(), null, [w]).g;
      ['carry', 'fresh', 'r1', 'seg1', 'r5', 'seg2', 'seg3'].forEach(function (k) {
        if (g[k] && g[k].length) inQueue = k;
      });
    } catch (e) {}
    return {
      level: 'L' + (typeof levelOf === 'function' ? levelOf(w) : (w.stage | 0)),
      stage: w.stage | 0,
      due: (w.nextReviewAt === null || w.nextReviewAt === undefined) ? null : w.nextReviewAt,
      dueTxt: fmtDue(w.nextReviewAt),
      bucket: b, inQueue: inQueue,
      lapseTotal: w.lapseTotal || 0,
      l1Miss: w.l1Miss || 0,
      learnedAt: w.learnedAt,
      lastResult: w.lastResultAt
    };
  }

  /* ---------- 判定 ---------- */
  function judge(c, w) {
    var a = actual(w), bad = [];
    if (c.expLevel && a.level !== c.expLevel) bad.push('档位 ' + a.level + '≠' + c.expLevel);
    if (c.expDueMin !== null && c.expDueMin !== undefined) {
      var dm = a.due === null ? null : Math.round((a.due - BASE) / 60e3);
      if (dm === null || Math.abs(dm - c.expDueMin) > 1) bad.push('到期 ' + (dm === null ? '—' : dm + '分') + '≠' + c.expDueMin + '分');
    }
    if (c.expBucket !== null && c.expBucket !== undefined && a.bucket !== c.expBucket) {
      bad.push('落桶 ' + (a.bucket || '无') + '≠' + (c.expBucket || '无'));
    }
    if (c.expLearnedToday && a.learnedAt !== today0()) bad.push('learnedAt 没改成今天');
    if (c.expLastResultNull && a.lastResult) bad.push('lastResultAt 没清空');
    if (c.expLapseInc && a.lapseTotal < 1) bad.push('回炉次数没 +1');
    if (c.expL1Miss !== null && c.expL1Miss !== undefined && a.l1Miss !== c.expL1Miss) {
      bad.push('连续中断计数 ' + a.l1Miss + '≠' + c.expL1Miss);
    }
    return { pass: bad.length === 0, bad: bad, a: a };
  }

  /* ---------- 动作 ---------- */
  function doAct(idx, act) {
    var c = CASES.find(function(x){return x.i===idx;}), w = only(c), err = '';
    var oldNR = (typeof mobileNoRender !== 'undefined') ? mobileNoRender : false;
    try { mobileNoRender = true; } catch (e) {}
    try {
      if (act === 'know') knowWord(w.id); else forgetWord(w.id);
    } catch (e) { err = String((e && e.message) || e); }
    try { mobileNoRender = oldNR; } catch (e) {}
    var j = judge(c, w);
    if (err) { j.pass = false; j.bad.push('报错 ' + err); }
    state[c.i] = { done: true, pass: j.pass, bad: j.bad, act: act, after: j.a };
    render();
  }

  function doJudge(idx) {
    var c = CASES.find(function(x){return x.i===idx;}), err = '';
    if (c.special === 'rollover') {
      var w = only(c);
      try { settings.resetDay = ''; } catch (e) {}
      try { rolloverL1Reset(today0()); } catch (e) { err = String((e && e.message) || e); }
      var j = judge(c, w);
      if (err) { j.pass = false; j.bad.push('报错 ' + err); }
      state[c.i] = { done: true, pass: j.pass, bad: j.bad, act: 'judge', after: j.a };
    } else if (c.special === 'gate') {
      /* 门控：临时放一个「今天发了没答」的词，让第一段门关着，再看这个到期词落哪 */
      words.length = 0;
      var blocker = mkWord({
        i: 900, label: '占位新词', stage: 0, nextReviewAt: BASE, lastResultAt: null,
        learnedAt: BASE, l1Miss0: 0
      });
      blocker.learnedAt = today0();          /* 今天发放，未答 → s1 关 */
      var w2 = mkWord(c);
      words.push(blocker); words.push(w2);
      var a2 = actual(w2);
      var bad = [];
      if (c.expBucket !== null && c.expBucket !== undefined && a2.bucket !== c.expBucket) {
        bad.push('落桶 ' + (a2.bucket || '无') + '≠' + (c.expBucket || '无'));
      }
      if (c.special === 'gate' && c.expBucket === undefined) {
        /* 到期但门没开：应当是「算数字、但不在任何执行队列」 */
        if (a2.inQueue) bad.push('进了 ' + a2.inQueue + '（门关着却进队了）');
      }
      state[c.i] = { done: true, pass: bad.length === 0, bad: bad, act: 'judge', after: a2 };
    } else {
      /* 纯看当前落桶（新词类） */
      var w3 = only(c);
      var j3 = judge(c, w3);
      state[c.i] = { done: true, pass: j3.pass, bad: j3.bad, act: 'judge', after: j3.a };
    }
    render();
  }

  /* ---------- 渲染 ---------- */
  function el(id) { return document.getElementById(id); }

  function render() {
    var pass = 0, fail = 0, todo = 0;
    var rows = ALL.map(function (c, k) {
      var s = state[c.i];
      var cls = c.disabled ? 'off' : (!s ? 'todo' : (s.pass ? 'ok' : 'ng'));
      var res;
      if (c.disabled) res = '<span class="muted">待检验机制实现后启用</span>';
      else if (!s) res = '<span class="muted">未测</span>';
      else if (s.pass) res = '<span class="ok-t">通过</span>';
      else res = '<span class="ng-t">不通过：' + s.bad.join('；') + '</span>';

      var now = '';
      if (s && s.after) now = s.after.level + ' · ' + s.after.dueTxt + (s.after.bucket ? ' · ' + s.after.bucket : '');
      if (!c.disabled) { if (!s) todo++; else if (s.pass) pass++; else fail++; }

      var btns;
      if (c.disabled) btns = '<button disabled>—</button>';
      else if (c.act === 'judge') btns = '<button data-i="' + c.i + '" data-a="judge">重新判定</button>';
      else btns = '<button data-i="' + c.i + '" data-a="know">认识</button><button data-i="' + c.i + '" data-a="forget">回炉</button>';

      return '<tr class="' + cls + '">'
        + '<td class="n">' + c.i + '</td>'
        + '<td class="lb">' + c.label + (c.note ? '<i>' + c.note + '</i>' : '') + '</td>'
        + '<td class="ex">' + (c.expText || '') + '</td>'
        + '<td class="ac">' + (now || '—') + '</td>'
        + '<td class="bt">' + btns + '</td>'
        + '<td class="rs">' + res + '</td>'
        + '</tr>';
    }).join('');

    var body = el('dbgBody');
    if (body) body.innerHTML = rows;
    var sum = el('dbgSum');
    if (sum) sum.textContent = '通过 ' + pass + ' · 不通过 ' + fail + ' · 未测 ' + todo + '   （共 ' + CASES.length + ' 个可测用例）';
    var t = el('dbgTime');
    if (t) {
      var d = new Date(__T);
      t.textContent = '模拟时间 ' + (d.getMonth() + 1) + '/' + d.getDate() + ' ' + ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
    }
  }

  /* ---------- 导出 ---------- */
  function exportText() {
    var d = new Date(__T), pass = 0, fail = 0, todo = 0, lines = [];
    lines.push('=== 词记规则验收结果 ===');
    lines.push('模拟时间 ' + (d.getMonth() + 1) + '/' + d.getDate() + ' ' + ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2));
    lines.push('');
    ALL.forEach(function (c) {
      var s = state[c.i];
      if (c.disabled) { lines.push('#' + ('0' + c.i).slice(-2) + ' ' + c.label + ' | 未启用'); return; }
      if (!s) { todo++; lines.push('#' + ('0' + c.i).slice(-2) + ' ' + c.label + ' | 未测'); return; }
      if (s.pass) pass++; else fail++;
      lines.push('#' + ('0' + c.i).slice(-2) + ' ' + c.label
        + ' | ' + (s.act === 'know' ? '认识' : s.act === 'forget' ? '回炉' : '判定')
        + ' | 期望 ' + (c.expText || '')
        + ' | 实际 ' + s.after.level + '/' + s.after.dueTxt + '/' + (s.after.bucket || '无桶')
        + ' | ' + (s.pass ? 'PASS' : 'FAIL：' + s.bad.join('；')));
    });
    lines.push('');
    lines.push('汇总：通过 ' + pass + ' · 不通过 ' + fail + ' · 未测 ' + todo);
    return lines.join('\n');
  }

  function copyAll() {
    var txt = exportText(), out = el('dbgOut');
    if (out) { out.style.display = 'block'; out.value = txt; out.select(); }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () { flash('已复制，直接发给我'); },
          function () { flash('已生成，请手动全选复制'); });
      } else { flash('已生成，请手动全选复制'); }
    } catch (e) { flash('已生成，请手动全选复制'); }
  }
  function flash(m) {
    var s = el('dbgTip'); if (!s) return;
    s.textContent = m; s.style.opacity = '1';
    setTimeout(function () { s.style.opacity = '0'; }, 2000);
  }

  /* ---------- 面板 ---------- */
  function buildPanel() {
    var css = ''
      + '#dbgRoot{position:fixed;inset:0;z-index:99999;background:#F7F4EC;color:#2B2B2B;'
      + 'font:13px/1.5 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;overflow:auto;padding-bottom:40px;}'
      + '#dbgRoot .hd{position:sticky;top:0;z-index:3;background:#FBF8F0;border-bottom:2px solid #D9CDB2;padding:10px 14px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;}'
      + '#dbgRoot .hd b{font-size:15px;} #dbgRoot .hd .sp{flex:1}'
      + '#dbgRoot button{font:inherit;padding:4px 10px;border:1px solid #C9BBA0;background:#fff;border-radius:6px;cursor:pointer;}'
      + '#dbgRoot button:hover:not([disabled]){background:#F0E8D6;}'
      + '#dbgRoot button[disabled]{opacity:.45;cursor:default;}'
      + '#dbgRoot .sum{padding:8px 14px;font-weight:700;color:#5C4A2A;background:#F3ECDA;}'
      + '#dbgRoot table{width:100%;border-collapse:collapse;}'
      + '#dbgRoot th,#dbgRoot td{border-bottom:1px solid #E8DFC9;padding:6px 8px;text-align:left;vertical-align:top;}'
      + '#dbgRoot th{background:#F1EAD8;position:sticky;top:52px;z-index:2;font-size:12px;color:#6B5B3E;}'
      + '#dbgRoot td.n{width:36px;color:#8A8374;}'
      + '#dbgRoot td.lb{width:150px;font-weight:600;}'
      + '#dbgRoot td.lb i{display:block;font-weight:400;font-style:normal;color:#8A8374;font-size:12px;}'
      + '#dbgRoot td.ex{width:220px;color:#5C4A2A;font-size:12px;}'
      + '#dbgRoot td.ac{width:150px;font-size:12px;color:#3A6EA5;}'
      + '#dbgRoot td.bt{width:130px;}'
      + '#dbgRoot td.bt button{margin:0 4px 2px 0;padding:3px 8px;}'
      + '#dbgRoot tr.ok{background:#EEF7EC;} #dbgRoot tr.ng{background:#FDEDEA;} #dbgRoot tr.off{opacity:.55;}'
      + '#dbgRoot .ok-t{color:#2E7D32;font-weight:600;} #dbgRoot .ng-t{color:#C62828;font-weight:600;}'
      + '#dbgRoot .muted{color:#A9A296;}'
      + '#dbgRoot #dbgOut{display:none;width:calc(100% - 28px);margin:10px 14px;height:240px;font:12px/1.5 Consolas,monospace;border:1px solid #C9BBA0;border-radius:8px;padding:8px;background:#fff;}'
      + '#dbgRoot #dbgTip{position:fixed;right:20px;bottom:20px;background:#2B2B2B;color:#fff;padding:8px 14px;border-radius:8px;opacity:0;transition:opacity .25s;}';
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

    var root = document.createElement('div');
    root.id = 'dbgRoot';
    root.innerHTML = ''
      + '<div class="hd"><b>规则验收调试台</b><span id="dbgTime"></span><span class="sp"></span>'
      + '<button data-dbg="copy">复制结果</button><button data-dbg="reset">全部重置</button></div>'
      + '<div class="sum" id="dbgSum"></div>'
      + '<table><thead><tr><th>#</th><th>用例</th><th>规则期望</th><th>动作后状态</th><th>操作</th><th>结果</th></tr></thead>'
      + '<tbody id="dbgBody"></tbody></table>'
      + '<textarea id="dbgOut" readonly></textarea><div id="dbgTip"></div>';
    document.body.appendChild(root);

    root.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.dataset.dbg === 'copy') return copyAll();
      if (b.dataset.dbg === 'reset') { state = {}; resetAll(); render(); return flash('已重置'); }
      var i = Number(b.dataset.i), a = b.dataset.a;
      if (a === 'judge') doJudge(i); else doAct(i, a);
    });
  }

  function boot() {
    try { hideHelpTip(); cancelTipPending(); _tipShownThisSession = true; } catch (e) {}
    try { saveData = function () {}; } catch (e) {}
    try { toast = function () {}; } catch (e) {}
    resetAll();
    buildPanel();
    render();
  }

  if (document.readyState === 'complete') setTimeout(boot, 700);
  else window.addEventListener('load', function () { setTimeout(boot, 700); });
})();
