/* 词记 · 真机调试台 v3（2026-12-01）
   ------------------------------------------------------------------
   在**真实页面**上测：选一个场景 → 存档被铺成那个样子 → 回首页
   → 你自己点「开始」→ 真实会话里点认识/回炉 → 看它真的变成什么、下一张是什么、结算怎么写。

   跟 v2 卡片台的根本区别：
     · 不隔离存档：写的就是真实存档（调试包独立包名，数据目录跟正式版分开，写坏只坏它自己）
     · 不自己跑流程：走 startSession → 会话页 → settleBatch 那条真链路
     · 不自己判对错：只把「现在这个词是什么档、什么时候回来、检验第几步」摆出来

   ⚠ 关键实现约束（踩过坑）：
     存档里的 words 不是直接存整个数组，而是存 progress（有进度的词），
     重启时 rebuildWords(progress) 从词库重建 —— 所以**不能造虚拟词**，
     只能拿词库里真实存在的词改它的进度，否则 reload 后全部丢失。

   首次点场景会把原进度备份到 localStorage.__dbg_backup，随时可还原。
   跑法：python 改进/_build_dbg_live_html.py
*/
(function () {
  'use strict';
  if (window.__DBG_LIVE_LOADED) return;
  window.__DBG_LIVE_LOADED = true;

  var SCENE_KEY = '__dbg_scene';
  var BACKUP_KEY = '__dbg_backup';
  var LOG_KEY = '__dbg_log';
  var H = 3600e3, D = 86400e3;

  /* ================= 1. 场景表 =================
     每项：items(now,t0) 返回 [{n: 用几个词, o: 要覆盖的字段}]，词从词库里按顺序取。
     hint 里写的是「你点完之后该看到什么」，全部抄自规则 v1.6。 */
  var SCENES = [
    {
      g: '今日新词', id: 'new3', name: '今天的新词 · 3 个',
      hint: '首页「今日新词 3」→ 点开始，第一张就是它们。认识 → L1、+1 小时；回炉 → 也是 L1、+1 小时，还会排到本场队尾再出现一遍。',
      items: function (now, t0) {
        return [{ n: 3, o: { stage: 0, learnedAt: t0 + 2 * H, nextReviewAt: t0 + 2 * H, lastResultAt: null } }];
      }
    },
    {
      g: '今日新词', id: 'yest2', name: '昨天剩的新词 · 2 个',
      hint: '昨天发了没答完 → 今天仍算今日新词、占名额，跟今天发的一模一样（规则 2.5 / 3.1A）。',
      items: function (now, t0) {
        return [{ n: 2, o: { stage: 0, learnedAt: t0 - D + 2 * H, nextReviewAt: t0 - D + 2 * H, lastResultAt: null } }];
      }
    },
    {
      g: '今日新词', id: 'zero1', name: '归零退回的新词 · 1 个',
      hint: '1 小时档整日没做 → 退回重学（规则第 10 章）。三种来源算同一批、只有一个 1 小时起点。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 0, learnedAt: t0 + 2 * H, nextReviewAt: t0 + 2 * H, lastResultAt: null, l1Miss: 1, lapseTotal: 1 } }];
      }
    },
    {
      g: '短档', id: 'r1', name: '1 小时档 · 1 个',
      hint: 'L1 到点。认识 → L2、+5 小时；回炉 → 也是 L2、+5 小时（回炉不等于原地不动，规则 9.1）。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 0, learnedAt: t0 + 2 * H, lastResultAt: now - H, nextReviewAt: now } }];
      }
    },
    {
      g: '短档', id: 'r5', name: '5 小时档 · 1 个',
      hint: 'L2 到点。认识 → L3、明天 04:00；回炉 → L2 不动、进检验第 1 步（明天第 1 场）。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 1, learnedAt: t0 + 2 * H, lastResultAt: now - 5 * H, nextReviewAt: now } }];
      }
    },
    {
      g: '段一', id: 'seg1a', name: '1 天档 · 1 个（L3）',
      hint: '段一第 1 场。认识 → L4、+2 天；回炉 → L3 不动、进检验第 1 步（明天第 1 场），到期不是 +1 小时。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: t0 - 3 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '段一', id: 'seg1b', name: '2 天档 · 1 个（L4）',
      hint: '同段一。认识 → L5、+6 天；回炉 → L4 不动、进检验第 1 步。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 3, learnedAt: t0 - 4 * D, lastResultAt: t0 - 4 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '段二', id: 'seg2a', name: '6 天档 · 1 个（L5）',
      hint: '段二要等 1 小时轮整轮过完才开。今天没有新词 → 三扇门全开，直接就能做。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 4, learnedAt: t0 - 7 * D, lastResultAt: t0 - 7 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '段二', id: 'seg2b', name: '14 天档 · 1 个（L6）',
      hint: '同段二。认识 → L7、+30 天；回炉 → L6 不动、进检验第 1 步。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 5, learnedAt: t0 - 15 * D, lastResultAt: t0 - 15 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '段三', id: 'seg3a', name: '30 天档 · 1 个（L7）',
      hint: '段三。认识 → L8、+60 天；回炉 → L7 不动、进检验第 1 步。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 6, learnedAt: t0 - 31 * D, lastResultAt: t0 - 31 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '段三', id: 'seg3b', name: '60 天档 · 1 个（L8）',
      hint: '最高档不毕业。认识 → 仍 L8、再 +60 天；回炉 → L8 不动、进检验第 1 步。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 7, learnedAt: t0 - 61 * D, lastResultAt: t0 - 61 * D, nextReviewAt: now } }];
      }
    },
    {
      g: '检验', id: 'insp1', name: '检验第 1 步 · 1 个（L3）',
      hint: '第 1 场出现。认识或回炉都只推进到第 2 步，档位不动、不算失败。今天没轮可搭 → 第 2 步自己 +1 小时。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: now - 6 * H, nextReviewAt: dayCutAt(t0), inspBase: 2, inspStep: 0, inspFail: 0 } }];
      }
    },
    {
      g: '检验', id: 'insp2', name: '检验第 2 步 · 1 个（L3）',
      hint: '混在第 2 场的 1 小时轮里。认识/回炉都只推进到第 3 步，档位不动、不算失败。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: now - 6 * H, nextReviewAt: now, inspBase: 2, inspStep: 1, inspFail: 0 } }];
      }
    },
    {
      g: '检验', id: 'insp3', name: '检验第 3 步 · 1 个（失败 0 次）',
      hint: '第 3 场出现。认识 → 检验成功、升一档（L3→L4）+2 天；回炉 → 失败 +1、明天从第 1 步重走。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: now - 6 * H, nextReviewAt: now, inspBase: 2, inspStep: 2, inspFail: 0 } }];
      }
    },
    {
      g: '检验', id: 'insp3f1', name: '检验第 3 步 · 1 个（已失败 1 次）',
      hint: '认识 → 升一档、失败清零；回炉 → 连续两次失败、降一档（L3→L2），检验结束。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: now - 6 * H, nextReviewAt: now, inspBase: 2, inspStep: 2, inspFail: 1 } }];
      }
    },
    {
      g: '遗留', id: 'carry1', name: '昨日遗留 · 5 小时档漏做 · 1 个（L2）',
      hint: '昨天该做 5 小时档没做 → 进遗留、排最前。补做认识 → L3、到期压到今天 04:00，今天还会在 5 小时档再补一遍。',
      items: function (now, t0) {
        return [{ n: 1, o: { stage: 1, learnedAt: t0 - 6 * D, lastResultAt: now - 30 * H, nextReviewAt: dayCutAt(t0) - 6 * H } }];
      }
    },
    {
      g: '混装', id: 'mix', name: '混装：新词 3 + 段一 2 + 检验第 1 步 1',
      hint: '一屏看全：第 1 场先新词、再检验第 1 步、再段一。新词没答完时段一是关着的。',
      items: function (now, t0) {
        return [
          { n: 3, o: { stage: 0, learnedAt: t0 + 2 * H, nextReviewAt: t0 + 2 * H, lastResultAt: null } },
          { n: 2, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: t0 - 3 * D, nextReviewAt: now } },
          { n: 1, o: { stage: 2, learnedAt: t0 - 3 * D, lastResultAt: now - 6 * H, nextReviewAt: dayCutAt(t0), inspBase: 2, inspStep: 0, inspFail: 0 } }
        ];
      }
    }
  ];

  /* ================= 2. 读状态（只读） ================= */
  function lvOf(w) {
    var s = w.stage | 0;
    if (s === 0 && !w.lastResultAt) return 'L0';
    return 'L' + (s + 1);
  }
  function inspOf(w) {
    if (!((w.inspBase | 0) > 0)) return '—';
    return '检验第' + ((w.inspStep | 0) + 1) + '步' + ((w.inspFail | 0) ? ' · 失败' + w.inspFail : '');
  }
  function dueOf(ts) {
    if (ts === null || ts === undefined) return '未排轮';
    var now = Date.now(), t0 = todayStart();
    var d = new Date(ts);
    if (d.getHours() === 4 && d.getMinutes() === 0) {
      var dd = Math.round((dayStartOf(ts) - t0) / D);
      if (dd === 0) return '今天 04:00';
      if (dd === 1) return '明天 04:00';
      return dd + ' 天后 04:00';
    }
    var dm = Math.round((ts - now) / 60000);
    if (dm <= 0) return '已到点';
    if (Math.abs(dm - 60) <= 2) return '+1 小时';
    if (Math.abs(dm - 300) <= 4) return '+5 小时';
    if (dm < 150) return '+' + dm + ' 分钟';
    return '+' + (Math.round(dm / 6) / 10) + ' 小时';
  }
  function snapOf(w) {
    return { lv: lvOf(w), due: dueOf(w.nextReviewAt), insp: inspOf(w) };
  }
  function findW(id) {
    try { return findWord(id); } catch (e) { return null; }
  }

  /* ================= 3. 最近动作（只记，不改行为） ================= */
  function readLog() {
    try { return JSON.parse(localStorage.getItem(LOG_KEY) || '[]'); } catch (e) { return []; }
  }
  function pushLog(item) {
    var a = readLog();
    a.unshift(item);
    if (a.length > 20) a = a.slice(0, 20);
    try { localStorage.setItem(LOG_KEY, JSON.stringify(a)); } catch (e) {}
  }
  function wrapActions() {
    try {
      var _k = knowWord, _f = forgetWord;
      knowWord = function (id) {
        var w = findW(id), b = w ? snapOf(w) : null;
        var r = _k.apply(this, arguments);
        if (w && b) pushLog({ w: w.word, act: '认识', b: b, a: snapOf(w), t: Date.now() });
        return r;
      };
      forgetWord = function (id) {
        var w = findW(id), b = w ? snapOf(w) : null;
        var r = _f.apply(this, arguments);
        if (w && b) pushLog({ w: w.word, act: '回炉', b: b, a: snapOf(w), t: Date.now() });
        return r;
      };
    } catch (e) {}
  }

  /* ================= 4. 铺场景 / 还原 ================= */
  function hasProgress(w) {
    return !!(w.learnedAt || w.mark > 0 || w.archived || w.markAt || w.lapseTotal);
  }
  function backupOnce() {
    try {
      if (localStorage.getItem(BACKUP_KEY)) return;
      var prog = words.filter(hasProgress).map(function (w) {
        var c = {};
        for (var k in w) c[k] = w[k];
        return c;
      });
      localStorage.setItem(BACKUP_KEY, JSON.stringify({ progress: prog, settings: settings }));
    } catch (e) {}
  }
  function clearOne(w) {
    w.stage = 0; w.nextReviewAt = null; w.lastResultAt = null; w.learnedAt = null;
    w.mark = 0; w.markAt = 0; w.archived = false; w.okAt = null; w.reviewCount = 0;
    w.inspBase = 0; w.inspFail = 0; w.inspStep = 0; w.l1Miss = 0; w.lapseTotal = 0;
    w.lapseStreak = 0; w.lapseStage = 0; w.relearnOk = 0; w.lapseN = 0; w.lapseDay = 0;
  }
  function applyScene(sc) {
    backupOnce();
    var now = Date.now(), t0 = todayStart();
    var groups;
    try {
      groups = sc.items(now, t0);
    } catch (e) {
      alert('铺场景出错：' + e.message);
      return;
    }
    /* 1) 先把所有词的进度清空（原进度已备份） */
    words.forEach(clearOne);
    /* 2) 从词库里按顺序取词，套上场景 */
    var picks = words.filter(function (w) { return Array.isArray(w.bookIds); });
    var idx = 0;
    groups.forEach(function (grp) {
      var n = Math.max(1, grp.n | 0);
      for (var i = 0; i < n && idx < picks.length; i++, idx++) {
        var w = picks[idx];
        clearOne(w);
        for (var k in grp.o) w[k] = grp.o[k];
      }
    });
    /* 3) 设置：跳过今天的归零判定、名额占满不发新词、分母重算 */
    settings.studyMode = 'word';
    settings.resetDay = String(t0);
    settings.segDenom = {};
    settings.stage2OpenAt = 0;
    var quota = Math.max(1, settings.dailyNew || 20);
    settings.dailyQuota = { d: String(t0), baseM: quota, used: quota };
    try { localStorage.setItem(SCENE_KEY, sc.id); } catch (e) {}
    try { saveData(); } catch (e) {}
    try { if (typeof flushSave === 'function') flushSave(); } catch (e) {}
    location.hash = '#/home';
    location.reload();
  }
  function restoreBackup() {
    var raw = null;
    try { raw = localStorage.getItem(BACKUP_KEY); } catch (e) {}
    if (!raw) { alert('没有备份（还没铺过场景）'); return; }
    var d;
    try { d = JSON.parse(raw); } catch (e) { alert('备份坏了'); return; }
    /* 用主程序自己的 rebuildWords 把进度套回词库，跟启动时走同一条路 */
    try { rebuildWords(d.progress || []); } catch (e) {}
    try {
      Object.keys(settings).forEach(function (k) { delete settings[k]; });
      Object.keys(d.settings || {}).forEach(function (k) { settings[k] = d.settings[k]; });
    } catch (e) {}
    try { localStorage.removeItem(SCENE_KEY); localStorage.removeItem(LOG_KEY); } catch (e) {}
    try { saveData(); } catch (e) {}
    try { if (typeof flushSave === 'function') flushSave(); } catch (e) {}
    location.hash = '#/home';
    location.reload();
  }

  /* ================= 5. 面板 ================= */
  var CSS = ''
    + '#dlvBtn{position:fixed;right:14px;bottom:88px;z-index:99998;width:52px;height:52px;border-radius:26px;'
    + 'background:#2f6f4f;color:#fff;font-size:13px;line-height:52px;text-align:center;font-weight:700;'
    + 'box-shadow:0 4px 14px rgba(0,0,0,.35);user-select:none;cursor:pointer;letter-spacing:1px}'
    + '#dlvMask{position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.5);display:none}'
    + '#dlvMask.on{display:block}'
    + '#dlvPanel{position:absolute;left:0;right:0;bottom:0;max-height:88vh;overflow:auto;background:#fff;color:#1a1a1a;'
    + 'border-radius:16px 16px 0 0;padding:14px 14px 26px;font-size:14px;line-height:1.55;'
    + 'font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}'
    + '#dlvPanel h3{margin:0 0 2px;font-size:17px}'
    + '#dlvPanel .sub{color:#888;font-size:12px;margin-bottom:10px}'
    + '#dlvPanel .grp{margin:14px 0 6px;font-size:13px;color:#2f6f4f;font-weight:700}'
    + '#dlvPanel .sc{display:block;width:100%;text-align:left;border:1px solid #e2e2e2;background:#fafafa;'
    + 'border-radius:10px;padding:9px 11px;margin-bottom:7px;font-size:14px;color:#1a1a1a;cursor:pointer}'
    + '#dlvPanel .sc b{color:#111}'
    + '#dlvPanel .sc i{display:block;color:#777;font-size:12px;font-style:normal;margin-top:3px;line-height:1.45}'
    + '#dlvPanel .cur{background:#eef6f1;border:1px solid #b9dbc7;border-radius:10px;padding:10px 12px;margin-bottom:10px}'
    + '#dlvPanel .cur b{color:#2f6f4f}'
    + '#dlvPanel table{width:100%;border-collapse:collapse;font-size:13px;margin-top:6px}'
    + '#dlvPanel th,#dlvPanel td{border-bottom:1px solid #eee;padding:5px 4px;text-align:left}'
    + '#dlvPanel th{color:#888;font-weight:400;font-size:12px}'
    + '#dlvPanel .act{font-size:12px;color:#555;border-left:3px solid #c9c9c9;padding-left:8px;margin-bottom:6px}'
    + '#dlvPanel .act b{color:#111}'
    + '#dlvPanel .row{display:flex;gap:8px;margin-top:12px}'
    + '#dlvPanel .row button{flex:1;padding:9px;border-radius:9px;border:1px solid #ccc;background:#fff;font-size:13px;color:#333}'
    + '#dlvPanel .row button.warn{border-color:#e0b4b4;color:#b03030}'
    + '#dlvPanel .close{position:absolute;right:12px;top:10px;font-size:20px;color:#999;padding:4px 8px;cursor:pointer}'
    + '#dlvBar{position:fixed;left:12px;right:76px;bottom:152px;z-index:99997;background:#2f6f4f;color:#fff;'
    + 'font-size:12px;padding:7px 10px;border-radius:9px;box-shadow:0 3px 10px rgba(0,0,0,.25);line-height:1.4}';

  var scById = {};
  SCENES.forEach(function (s) { scById[s.id] = s; });

  function curScene() {
    try {
      var id = localStorage.getItem(SCENE_KEY);
      return id ? scById[id] : null;
    } catch (e) { return null; }
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function panelHtml() {
    var cur = curScene();
    var h = '';
    h += '<span class="close" id="dlvClose">×</span>';
    h += '<h3>真机调试台</h3>';
    h += '<div class="sub">选一个场景 → 关掉面板 → 在真实首页点「开始」→ 真实单词卡上点认识/回炉</div>';

    if (cur) {
      h += '<div class="cur"><b>当前场景：' + esc(cur.name) + '</b><br>' + esc(cur.hint) + '</div>';
    }

    h += '<div class="grp">换个场景（会覆盖存档，原进度已备份）</div>';
    var g = '', prev = '';
    SCENES.forEach(function (s) {
      if (s.g !== prev) { g += '<div class="grp">' + esc(s.g) + '</div>'; prev = s.g; }
      var on = cur && cur.id === s.id ? ' style="border-color:#2f6f4f;background:#f2f9f5"' : '';
      g += '<button class="sc" data-scene="' + s.id + '"' + on + '><b>' + esc(s.name) + '</b><i>' + esc(s.hint) + '</i></button>';
    });
    h += g;

    var list = [];
    try { list = (typeof words !== 'undefined' ? words : []).filter(hasProgress); } catch (e) {}
    h += '<div class="grp">现在存档里有什么（' + list.length + ' 个有进度的词）</div>';
    if (!list.length) {
      h += '<div class="sub">空的</div>';
    } else {
      h += '<table><tr><th>词</th><th>档位</th><th>到期</th><th>检验</th></tr>';
      list.slice(0, 30).forEach(function (w) {
        h += '<tr><td>' + esc(w.word) + '</td><td>' + lvOf(w) + '</td><td>' + dueOf(w.nextReviewAt) + '</td><td>' + inspOf(w) + '</td></tr>';
      });
      h += '</table>';
    }

    var lg = readLog();
    h += '<div class="grp">最近点了什么</div>';
    if (!lg.length) {
      h += '<div class="sub">还没点过。去真实页面点认识/回炉，这里会出现记录。</div>';
    } else {
      lg.slice(0, 8).forEach(function (x) {
        h += '<div class="act"><b>' + esc(x.w) + '</b> · ' + x.act + '：'
          + x.b.lv + ' / ' + x.b.due + (x.b.insp !== '—' ? ' / ' + x.b.insp : '')
          + ' → <b>' + x.a.lv + ' / ' + x.a.due + (x.a.insp !== '—' ? ' / ' + x.a.insp : '') + '</b></div>';
      });
    }

    h += '<div class="row"><button id="dlvRestore" class="warn">还原我原来的存档</button></div>';
    return h;
  }

  function openPanel() {
    var mask = document.getElementById('dlvMask');
    if (!mask) return;
    document.getElementById('dlvPanel').innerHTML = panelHtml();
    mask.classList.add('on');
    bindPanel();
  }
  function closePanel() {
    var mask = document.getElementById('dlvMask');
    if (mask) mask.classList.remove('on');
  }
  function bindPanel() {
    var p = document.getElementById('dlvPanel');
    if (!p) return;
    var c = document.getElementById('dlvClose');
    if (c) c.onclick = closePanel;
    p.querySelectorAll('[data-scene]').forEach(function (b) {
      b.onclick = function () {
        var sc = scById[b.getAttribute('data-scene')];
        if (sc) applyScene(sc);
      };
    });
    var r = document.getElementById('dlvRestore');
    if (r) r.onclick = function () {
      if (confirm('把存档还原成第一次打开调试台时的样子？')) restoreBackup();
    };
  }

  function mount() {
    var st = document.createElement('style');
    st.textContent = CSS;
    document.head.appendChild(st);

    var btn = document.createElement('div');
    btn.id = 'dlvBtn';
    btn.textContent = '调试';
    btn.onclick = openPanel;
    document.body.appendChild(btn);

    var mask = document.createElement('div');
    mask.id = 'dlvMask';
    mask.innerHTML = '<div id="dlvPanel"></div>';
    mask.onclick = function (ev) { if (ev.target === mask) closePanel(); };
    document.body.appendChild(mask);

    var cur = curScene();
    if (cur) {
      var bar = document.createElement('div');
      bar.id = 'dlvBar';
      bar.textContent = '调试场景：' + cur.name + ' · 点开始复习，真实走一场';
      bar.onclick = openPanel;
      document.body.appendChild(bar);
    }
  }

  /* ================= 6. 启动 ================= */
  function boot() {
    try { mount(); } catch (e) {}
    try { wrapActions(); } catch (e) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
