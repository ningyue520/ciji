# -*- coding: utf-8 -*-
"""生成「规则验收调试台」单文件 HTML（2026-11-28）

用途：用户逐个点「认识 / 回炉」，面板按规则_三套方法整理版逐条判定，
      最后「复制结果」发给助手核对。解决「改完无法验证」的问题。

产出：改进/_调试台.html （不进 APK，不改主程序）
      = 主程序 HTML 全文
        + 内存版 localStorage（绝不碰真实存档）
        + 测试用例注入
        + 面板脚本（_dbg_console.js）

时间基准：当前逻辑日的 12:00（逻辑日 = 凌晨 4 点切换）。
所有期望值都按这个基准算成「相对分钟」，所以不受用户何时打开影响。
"""
import io, json, os, sys

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "下方中文释义版/源码/词记主程序.html")
CONSOLE_JS = os.path.join(ROOT, "改进/_dbg_console.js")
OUT = os.path.join(ROOT, "改进/_调试台.html")

DAY = 86400000
# 相对 BASE(当天12:00) 的分钟数
M_1H = 60
M_5H = 300
M_NEXT_0400 = (1 * 24 - 8) * 60       # 次日 04:00
M_2D_0400 = (2 * 24 - 8) * 60         # 2 天后 04:00
M_6D_0400 = (6 * 24 - 8) * 60
M_14D_0400 = (14 * 24 - 8) * 60
M_30D_0400 = (30 * 24 - 8) * 60
M_60D_0400 = (60 * 24 - 8) * 60

# ---------------------------------------------------------------------------
# 用例定义
#   stage        : 代码里的档位值（stage+1 = 规则 L 编号，前提是已答过）
#   lastDaysAgo  : lastResultAt 距今几天（None = 从没答过）
#   learnedDaysAgo: learnedAt 距今几天（0 = 今天发放）
#   nextMin      : nextReviewAt 相对 BASE 的分钟（None = 没有）
#   act          : know / forget / judge（judge = 点「重新判定」跨天）
# ---------------------------------------------------------------------------
CASES = []


def add(label, note, stage, act, lastDaysAgo, learnedDaysAgo, nextMin,
        expLevel=None, expDueMin=None, expBucket=None, expText="",
        expLearnedToday=False, expLastResultNull=False, expLapseInc=False,
        expL1Miss=None, expInspect=False, disabled=False, special=None, l1Miss0=0):
    CASES.append(dict(
        i=len(CASES) + 1, label=label, note=note, stage=stage, act=act,
        lastDaysAgo=lastDaysAgo, learnedDaysAgo=learnedDaysAgo, nextMin=nextMin,
        expLevel=expLevel, expDueMin=expDueMin, expBucket=expBucket, expText=expText,
        expLearnedToday=expLearnedToday, expLastResultNull=expLastResultNull,
        expLapseInc=expLapseInc, expL1Miss=expL1Miss, expInspect=expInspect,
        disabled=disabled, special=special, l1Miss0=l1Miss0,
    ))


# ===== 组 A：9 档 × 2 动作 =====
add("L0 新词 · 认识", "今天刚发、还没答", 0, "know", None, 0, 0,
    expLevel="L1", expDueMin=M_1H, expBucket="", expText="升 L1，1 小时后")
add("L0 新词 · 回炉", "今天刚发、还没答", 0, "forget", None, 0, 0,
    expLevel="L1", expDueMin=M_1H, expBucket="", expLapseInc=True,
    expText="升 L1，1 小时后；回炉次数+1")
add("L1 · 认识", "1 小时档，已到点", 0, "know", 1, 3, -60000,
    expLevel="L2", expDueMin=M_5H, expBucket="", expText="升 L2，5 小时后")
add("L1 · 回炉", "1 小时档，已到点", 0, "forget", 1, 3, -60000,
    expLevel="L2", expDueMin=M_5H, expBucket="", expLapseInc=True,
    expText="升 L2，5 小时后；回炉次数+1")
add("L2 · 认识", "5 小时档，已到点", 1, "know", 1, 3, -60000,
    expLevel="L3", expDueMin=M_NEXT_0400, expBucket="", expText="升 L3，明天 04:00")
add("L2 · 回炉", "5 小时档，已到点", 1, "forget", 1, 3, -60000,
    expLevel="L2", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：档位不变，1 小时后第一跳")
add("L3 · 认识", "1 天档，已到点", 2, "know", 1, 3, -60000,
    expLevel="L4", expDueMin=M_2D_0400, expBucket="", expText="升 L4，2 天后 04:00")
add("L3 · 回炉", "1 天档，已到点", 2, "forget", 1, 3, -60000,
    expLevel="L3", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳")
add("L4 · 认识", "2 天档，已到点", 3, "know", 1, 3, -60000,
    expLevel="L5", expDueMin=M_6D_0400, expBucket="", expText="升 L5，6 天后 04:00")
add("L4 · 回炉", "2 天档，已到点", 3, "forget", 1, 3, -60000,
    expLevel="L4", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳")
add("L5 · 认识", "6 天档，已到点", 4, "know", 1, 3, -60000,
    expLevel="L6", expDueMin=M_14D_0400, expBucket="", expText="升 L6，14 天后 04:00")
add("L5 · 回炉", "6 天档，已到点", 4, "forget", 1, 3, -60000,
    expLevel="L5", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳")
add("L6 · 认识", "14 天档，已到点", 5, "know", 1, 3, -60000,
    expLevel="L7", expDueMin=M_30D_0400, expBucket="", expText="升 L7，30 天后 04:00")
add("L6 · 回炉", "14 天档，已到点", 5, "forget", 1, 3, -60000,
    expLevel="L6", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳")
add("L7 · 认识", "30 天档，已到点", 6, "know", 1, 3, -60000,
    expLevel="L8", expDueMin=M_60D_0400, expBucket="", expText="升 L8，60 天后 04:00")
add("L7 · 回炉", "30 天档，已到点", 6, "forget", 1, 3, -60000,
    expLevel="L7", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳")
add("L8 · 认识", "60 天档，已到点", 7, "know", 1, 3, -60000,
    expLevel="L8", expDueMin=M_60D_0400, expBucket="", expText="仍 L8，60 天后循环")
add("L8 · 回炉", "60 天档，已到点", 7, "forget", 1, 3, -60000,
    expLevel="L8", expDueMin=M_1H, expBucket="", expLapseInc=True, expInspect=True,
    expText="进检验：1 小时后第一跳；连败才降 L7")

# ===== 组 B：漏做 =====
add("L1 第一次漏做", "昨天那跳没做，今天 4 点后判定", 0, "judge", 1, 2, -DAY + 3600e3,
    special="rollover", expLevel="L0", expBucket="new", expLearnedToday=True, expLastResultNull=True,
    expL1Miss=1, expText="归零成今天的新词、占名额")
add("L1 连续第二次漏做", "已漏过一次，又漏", 0, "judge", 1, 2, -DAY + 3600e3,
    special="rollover", expLevel="L1", expBucket="carry", expL1Miss=2, l1Miss0=1,
    expText="不归零、不占名额，进遗留优先补做")
add("L2 漏做", "5 小时档跨了 4 点", 1, "judge", 1, 2, -DAY + 7200e3,
    special="rollover", expLevel="L2", expBucket="carry", expText="进昨日遗留（补做记昨天完成）")
add("L3 漏做", "1 天档跨了 4 点", 2, "judge", 1, 2, -DAY + 7200e3,
    special="rollover", expLevel="L3", expBucket="carry", expText="进昨日遗留，补完才起算下一档")
add("L8 漏做", "60 天档跨了 4 点", 7, "judge", 1, 2, -DAY + 7200e3,
    special="rollover", expLevel="L8", expBucket="carry", expText="进昨日遗留，补完才起算")

# ===== 组 C：门控（用独立环境检查）=====
add("到期但门没开", "今天新词没答完，段门关着", 3, "judge", 1, 3, -60000,
    special="gate", expText="算进到期数字，但不进执行队列（等待中）")
add("跨 4 点门没开", "昨天到期、门一直没开", 3, "judge", 1, 3, -DAY + 7200e3,
    special="gate", expBucket="carry", expText="进今天遗留，不许丢")

# ===== 组 D：新词 / 名额 =====
add("今天发过没答", "已发放、还没答", 0, "judge", None, 0, 0,
    expLevel="L0", expBucket="new", expText="算今日新词、在 fresh 队里等答")
add("昨天没答完的新词", "昨天发、一次都没答", 0, "judge", None, 1, -DAY + 3600e3,
    expLevel="L0", expBucket="new", expText="今天算今日新词、排最前、占名额")
add("归零词", "判定日被退回新词", 0, "judge", None, 0, -DAY + 3600e3,
    expLevel="L0", expBucket="new", expText="今日新词最前，占名额")

# ===== 组 E：检验内部（等检验机制实现后再启用）=====
add("检验第 1 跳 · 答对", "检验中做 1 小时档", 4, "know", 0, 3, 0,
    expText="仍在检验，5 小时后做第 2 跳", disabled=True)
add("检验第 1 跳 · 答错", "检验中做 1 小时档", 4, "forget", 0, 3, 0,
    expText="仍进第 2 跳 +5 小时；失败计数不变", disabled=True)
add("检验第 2 跳 · 答对", "检验中做 5 小时档", 4, "know", 0, 3, 0,
    expText="检验成功，直接升 L6", disabled=True)
add("检验第 2 跳 · 答错(第1次)", "失败 1 次", 4, "forget", 0, 3, 0,
    expText="失败计数=1，明天重走完整检验日", disabled=True)
add("检验第 2 跳 · 答错(第2次)", "连续两次失败", 4, "forget", 0, 3, 0,
    expText="降一级到 L4", disabled=True)


def build_payload():
    """转成 JS 用的字段：时间都换成相对 BASE 的毫秒偏移。"""
    out = []
    for c in CASES:
        last = None if c["lastDaysAgo"] is None else -c["lastDaysAgo"] * DAY
        learned = None if c["learnedDaysAgo"] is None else -c["learnedDaysAgo"] * DAY
        out.append({
            "i": c["i"], "label": c["label"], "note": c["note"],
            "stage": c["stage"], "act": c["act"],
            "lastOffset": last, "learnedOffset": learned,
            "nextOffset": c["nextMin"] if c["nextMin"] is not None else None,
            "expLevel": c["expLevel"], "expDueMin": c["expDueMin"],
            "expBucket": c["expBucket"], "expText": c["expText"],
            "expLearnedToday": c["expLearnedToday"],
            "expLastResultNull": c["expLastResultNull"],
            "expLapseInc": c["expLapseInc"], "expL1Miss": c["expL1Miss"],
            "expInspect": c["expInspect"], "disabled": c["disabled"],
            "special": c["special"], "l1Miss0": c["l1Miss0"],
        })
    return out


SHIM = r"""
<script>
/* ===== 调试台内存存档垫片：绝不读写真实 localStorage =====
   必须在主程序任何脚本之前执行，否则主程序会读到用户真实学习进度。 */
(function(){
  try{
    var mem = {};
    var fake = {
      getItem: function(k){ return Object.prototype.hasOwnProperty.call(mem,k) ? mem[k] : null; },
      setItem: function(k,v){ mem[k] = String(v); },
      removeItem: function(k){ delete mem[k]; },
      clear: function(){ mem = {}; },
      key: function(i){ return Object.keys(mem)[i] || null; }
    };
    Object.defineProperty(fake, 'length', { get: function(){ return Object.keys(mem).length; } });
    Object.defineProperty(window, 'localStorage', { value: fake, configurable: true, writable: true });
  }catch(e){}
  window.__DBG_BASE = (function(){
    var d = new Date();
    if(d.getHours() < 4) d.setDate(d.getDate()-1);
    d.setHours(12,0,0,0);
    return d.getTime();
  })();
})();
</script>
"""


def patch_cases_js(payload):
    """把绝对偏移换算成运行时基于 BASE 的时间戳（BASE 在页面里才知道）。"""
    return (
        "window.__DBG_CASES = " + json.dumps(payload, ensure_ascii=False) + ";\n"
        "window.__DBG_CASES.forEach(function(c){\n"
        "  var B = window.__DBG_BASE;\n"
        "  c.lastResultAt = (c.lastOffset === null) ? null : B + c.lastOffset;\n"
        "  c.learnedAt    = (c.learnedOffset === null) ? null : B + c.learnedOffset;\n"
        "  c.nextReviewAt = (c.nextOffset === null) ? null : B + c.nextOffset;\n"
        "});\n"
    )


def main():
    html = io.open(SRC, encoding="utf-8").read()
    js = io.open(CONSOLE_JS, encoding="utf-8").read()

    payload = build_payload()
    inject = patch_cases_js(payload)

    # 1) 内存垫片放在 <head> 之后最前面
    assert "<head>" in html
    html = html.replace("<head>", "<head>\n" + SHIM, 1)

    # 2) 用例 + 面板放在「最后一个」</body> 之前
    #    注意：主程序里有一处导出 HTML 的 JS 字符串也含 </body>，
    #    用 replace(...,1) 会把面板塞进那段字符串里，导致面板一行都不渲染。
    assert "</body>" in html
    panel = "<script>\n" + inject + "</script>\n<script>\n" + js + "\n</script>\n"
    k = html.rfind("</body>")
    html = html[:k] + panel + html[k:]

    io.open(OUT, "w", encoding="utf-8").write(html)
    size = os.path.getsize(OUT)
    print("已生成:", OUT)
    print("大小: %.2f MB" % (size / 1048576))
    print("用例数:", len(payload), "（可跑 %d，待实现 %d）" % (
        len([c for c in payload if not c["disabled"]]),
        len([c for c in payload if c["disabled"]])))


if __name__ == "__main__":
    main()
