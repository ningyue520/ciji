package com.wordnote.mobile;

import android.app.AlarmManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.PowerManager;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * 提醒调试台（v8.38）。
 *
 * 目的：把「到点没响」这个笼统现象拆成 10 个可以分别判定的步骤，
 * 每一步都给出成功/失败和具体原因，用户一键复制整段发过来即可定位。
 *
 * 为什么必须在原生侧做：「排上了但被清理」和「压根没排上」在用户眼里一模一样
 * （都是不响），只有 {@link ReminderUtil#isScheduled} 用 FLAG_NO_CREATE 反查
 * 能把这两者分开。纯 JS 看不到 AlarmManager，也看不到日历数据库。
 *
 * 三个原则：
 *  1. **不污染用户真实提醒**：调试用的 code 独立在 17 亿段，不写 RemindStore.oneshot，
 *     不改 settings.remindState。实验做完点「清理」就把事件和闹钟都撤掉。
 *  2. **每步都给结论，不只给状态**：成功了说「已开启」，失败了说「所以会怎样」。
 *  3. **结果可复制**：{@link #report} 输出纯文本，用户直接粘给开发者。
 */
public final class ReminderLab {

    private static final String PREF = "wordnote_lab";
    /** 调试专用 code 段，和真实提醒（triggerAt/60000）隔开，不会互相取消 */
    private static final long LAB_BASE = 1700000000L;
    /** 最多留几条实验记录（环形） */
    public static final int MAX_RUNS = 6;

    private ReminderLab() {}

    /**
     * 是不是调试台造的 code。
     *
     * 对账（{@link CalReminder#reconcile}）必须跳过这类事件：调试实验本来就不写
     * RemindStore，按「code 不在待发清单里就是僵尸」的规则会被立刻删掉 ——
     * 而用户正是要在「清后台 → 重新打开 App」之后看那条日历事件还在不在，
     * 一进来就被删等于把证据毁了，复查结果必然是假的「日历没了」。
     */
    public static boolean isLabCode(long code) {
        return code >= LAB_BASE && code < LAB_BASE + 1000000L;
    }

    private static SharedPreferences p(Context c) {
        return c.getSharedPreferences(PREF, Context.MODE_PRIVATE);
    }

    private static void step(JSONArray a, String k, String n, int s, String msg) {
        try {
            JSONObject o = new JSONObject();
            o.put("k", k);
            o.put("n", n);
            o.put("s", s);                 /* 1 通过 / 0 失败 / -1 跳过 */
            if (msg != null && !msg.isEmpty()) o.put("msg", msg);
            a.put(o);
        } catch (Exception ignored) {}
    }

    /* ==================== 逐项检测（可单独调用） ==================== */

    private static boolean notifOn(Context c) {
        try {
            NotificationManager nm =
                    (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            return nm != null && nm.areNotificationsEnabled();
        } catch (Exception e) {
            return true;
        }
    }

    private static int chanImportance(Context c, String id) {
        try {
            if (Build.VERSION.SDK_INT < 26) return 3;
            NotificationManager nm =
                    (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm == null) return -1;
            NotificationChannel ch = nm.getNotificationChannel(id);
            return ch == null ? -1 : ch.getImportance();
        } catch (Exception e) {
            return -1;
        }
    }

    private static boolean exactOk(Context c) {
        try {
            if (Build.VERSION.SDK_INT < 31) return true;
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            return am != null && am.canScheduleExactAlarms();
        } catch (Exception e) {
            return false;
        }
    }

    private static boolean batteryOk(Context c) {
        try {
            if (Build.VERSION.SDK_INT < 23) return true;
            PowerManager pm = (PowerManager) c.getSystemService(Context.POWER_SERVICE);
            return pm != null && pm.isIgnoringBatteryOptimizations(c.getPackageName());
        } catch (Exception e) {
            return false;
        }
    }

    /* ==================== 跑一次实验 ==================== */

    /**
     * @param mode     "alarm" 只排闹钟 / "cal" 只写日历 / "both" 双通道（和正式逻辑一致）
     * @param delaySec 多少秒后该响
     * @param plan     这次是怎么设的（「隔 1 分 30 秒」/「到 明天 08:00:00」）。
     *                 页面重载后 JS 那边的 LAB 就没了，靠存进实验记录把这句话捞回来，
     *                 否则报告里永远是「设置：未设 (还没跑过测试)」，连自己都看不出当时设了什么。
     * @return JSON 字符串，见类注释；解析失败返回 {"error":...}
     */
    public static String run(Context c, String mode, long delaySec, String plan) {
        JSONArray steps = new JSONArray();
        JSONObject out = new JSONObject();
        long now = System.currentTimeMillis();
        if (delaySec < 5) delaySec = 5;
        long triggerAt = now + delaySec * 1000L;
        boolean doAlarm = !"cal".equals(mode);
        boolean doCal = !"alarm".equals(mode);
        long code = LAB_BASE + (now / 1000L % 100000L);
        long calId = 0;
        long calAt = 0;

        try {
            /* ① 通知权限 —— 硬性。缺了后面排得再对也发不出来 */
            boolean nf = notifOn(c);
            step(steps, "notif", "通知权限", nf ? 1 : 0,
                    nf ? "已开启" : "被关了 → 后面排得再对也不会响");

            /* ② 提醒通道 —— 硬性。importance 0/1 等于"静音/不弹" */
            int imp = chanImportance(c, ReminderReceiver.CH_ONCE);
            String chanMsg;
            int chanS;
            if (imp < 0) {
                chanS = 1;
                chanMsg = "还没创建（第一次发通知时自动建）";
            } else if (imp == 0) {
                chanS = 0;
                chanMsg = "已关闭 → 系统会直接丢掉这条通知";
            } else if (imp == 1) {
                chanS = 0;
                chanMsg = "最低 → 不出声、不弹横幅";
            } else {
                chanS = 1;
                chanMsg = imp >= 3 ? "正常（横幅+响铃）" : "低（会响，不弹横幅）";
            }
            step(steps, "chan", "提醒通道", chanS, chanMsg);

            /* ③ 精确闹钟 */
            if (doAlarm) {
                boolean ex = exactOk(c);
                step(steps, "exact", "精确闹钟", ex ? 1 : 0,
                        ex ? "允许" : "被限制 → 到点可能晚几分钟到几十分钟");
            } else {
                step(steps, "exact", "精确闹钟", -1, "本轮不排闹钟，跳过");
            }

            /* ④ 电池白名单 —— 决定长时间放着会不会被清 */
            if (doAlarm) {
                boolean bt = batteryOk(c);
                step(steps, "battery", "电池白名单", bt ? 1 : 0,
                        bt ? "已加入（不会被省电清掉）" : "没加入 → 长时间放置可能被清后台");
            } else {
                step(steps, "battery", "电池白名单", -1, "本轮不排闹钟，跳过");
            }

            /* ⑤ 日历权限 */
            boolean cp = CalReminder.hasPerm(c);
            if (doCal) {
                step(steps, "calperm", "日历权限", cp ? 1 : 0,
                        cp ? "已授权" : "没有 → 清后台后没有任何东西兜底");
            } else {
                step(steps, "calperm", "日历权限", -1, "本轮不写日历，跳过");
            }

            /* ⑥ 专属日历 */
            long cid = 0;
            if (doCal && cp) {
                cid = CalReminder.calendarId(c);
                step(steps, "caldb", "专属日历「词记」", cid > 0 ? 1 : 0,
                        cid > 0 ? ("已存在（id=" + cid + "）") : "还没建（写第一条事件时会自动建）");
            } else {
                step(steps, "caldb", "专属日历「词记」", -1, "跳过");
            }

            /* ⑦ 写日历事件 + 读回验证 */
            if (doCal && cp) {
                calAt = triggerAt + CalReminder.BACKUP_GAP_MS;
                calId = CalReminder.addEvent(c, code, triggerAt, "[调试] 词记提醒测试",
                        "如果你看到这条，说明日历兜底可用（比闹钟晚 30 秒）");
                long readBack = calId > 0 ? CalReminder.eventStart(c, calId) : 0;
                boolean wrote = calId > 0 && readBack > 0;
                step(steps, "calwrite", "写日历事件", wrote ? 1 : 0,
                        wrote ? ("已写入，读回时刻一致（+" + (readBack - calAt) + "ms 误差）")
                              : "写不进去 → 可能是只读日历 / 日历空间满");
            } else {
                step(steps, "calwrite", "写日历事件", -1, "跳过");
            }

            /* ⑧ 日历提醒项 —— 事件写成功 ≠ 会响，必须 Reminders 表里有记录 */
            if (doCal && cp && calId > 0) {
                boolean alert = CalReminder.hasAlert(c, calId);
                step(steps, "calalert", "日历提醒项", alert ? 1 : 0,
                        alert ? "已挂「准时提醒」" : "事件在但没挂提醒 → 日历里看得见、到点不响");
            } else {
                step(steps, "calalert", "日历提醒项", -1, "跳过");
            }

            /* ⑨ 排闹钟 */
            String alarmR = null;
            if (doAlarm) {
                alarmR = ReminderUtil.schedule(c, code, triggerAt,
                        "[调试] 词记提醒测试", "如果你看到这条，说明闹钟通道可用", null, null);
                boolean ok = alarmR != null && !alarmR.startsWith("error");
                step(steps, "alarm", "排闹钟", ok ? 1 : 0,
                        ok ? ("已提交（" + ("clock".equals(alarmR) ? "系统闹钟，状态栏有图标"
                                : ("exact".equals(alarmR) ? "精确" : "系统降级为非精确")) + "）")
                           : ("排程报错：" + alarmR));
            } else {
                step(steps, "alarm", "排闹钟", -1, "本轮不排闹钟，跳过");
            }

            /* ⑩ 反查闹钟是否真的进了系统 —— 这一步才分得清「没排上」和「排上后被清」 */
            if (doAlarm) {
                boolean reg = ReminderUtil.isScheduled(c, code);
                step(steps, "registered", "闹钟已在系统中", reg ? 1 : 0,
                        reg ? "反查到了，确实排上了" : "反查不到 → 排程被系统拒绝（不是被杀）");
            } else {
                step(steps, "registered", "闹钟已在系统中", -1, "跳过");
            }

            out.put("steps", steps);
            out.put("mode", mode);
            out.put("plan", plan == null ? "" : plan);
            out.put("at", now);
            out.put("triggerAt", triggerAt);
            out.put("calAt", calAt);
            out.put("code", code);
            out.put("calId", calId);
            out.put("verdict", verdict(steps));
            out.put("ok", true);
            pushRun(c, out);
            return out.toString();
        } catch (Exception e) {
            try {
                out.put("ok", false);
                out.put("error", String.valueOf(e.getMessage()));
                out.put("steps", steps);
            } catch (Exception ignored) {}
            return out.toString();
        }
    }

    /** 把失败项翻成人话结论；全过时告诉用户接下来该看什么 */
    private static String verdict(JSONArray steps) {
        StringBuilder sb = new StringBuilder();
        try {
            for (int i = 0; i < steps.length(); i++) {
                JSONObject o = steps.getJSONObject(i);
                if (o.optInt("s") != 0) continue;
                String k = o.optString("k");
                if (sb.length() > 0) sb.append("；");
                if ("notif".equals(k)) sb.append("通知权限被关，通知根本发不出来");
                else if ("chan".equals(k)) sb.append("提醒通道被调低，系统会丢掉通知");
                else if ("calperm".equals(k)) sb.append("没有日历权限，清后台后没有兜底");
                else if ("calwrite".equals(k)) sb.append("日历事件写不进去");
                else if ("calalert".equals(k)) sb.append("日历事件没挂提醒项，到点不响");
                else if ("exact".equals(k)) sb.append("精确闹钟被限制，到点会迟到");
                else if ("battery".equals(k)) sb.append("没进电池白名单，长时间放置会被清");
                else if ("alarm".equals(k)) sb.append("闹钟排程直接报错");
                else if ("registered".equals(k)) sb.append("闹钟没进系统，排程被拒");
                else sb.append(o.optString("n") + "没通过");
            }
        } catch (Exception ignored) {}
        return sb.length() > 0 ? sb.toString()
                : "全部通道都排上了。到点不响就只剩一种可能：系统把 App 清掉时连闹钟一起撤了（日历那条会晚 30 秒兜底）";
    }

    /* ==================== 事后复查 ==================== */

    /**
     * 复查最近一次实验：闹钟还在不在、到底响没响、日历事件还在不在。
     * 用户只需「到点之后回到 App 点复查」，不用守着手机。
     */
    public static String review(Context c) {
        JSONObject out = new JSONObject();
        try {
            JSONObject run = lastRun(c);
            if (run == null) {
                out.put("ok", false);
                out.put("error", "还没有实验记录，先点一次「开始测试」");
                return out.toString();
            }
            long triggerAt = run.optLong("triggerAt");
            long code = run.optLong("code");
            long calId = run.optLong("calId");
            String mode = run.optString("mode");
            long now = System.currentTimeMillis();

            out.put("ok", true);
            out.put("run", run);

            /* 闹钟：还在吗 */
            boolean alive = ReminderUtil.isScheduled(c, code);
            out.put("alarmAlive", alive);
            out.put("overdue", now - triggerAt);       /* >0 表示已经过了该响的时刻 */

            /* 到底响没响：看 RemindStore 里最近一次触发记录是否落在窗口内 */
            boolean fired = false;
            long firedAt = 0;
            boolean firedNotifOk = false;
            try {
                JSONObject root = new JSONObject(RemindStore.all(c));
                JSONObject last = root.optJSONObject("last");
                if (last != null) {
                    firedAt = last.optLong("at", 0);
                    firedNotifOk = last.optBoolean("notifOk", false);
                    if (firedAt >= triggerAt - 5000 && firedAt <= triggerAt + 20 * 60 * 1000L) fired = true;
                }
            } catch (Exception ignored) {}
            out.put("fired", fired);
            out.put("firedAt", firedAt);
            out.put("firedNotifOk", firedNotifOk);

            /* 日历：事件还在不在、有没有被跳过 */
            boolean calAlive = false;
            long calStart = 0;
            String exdate = "";
            if (calId > 0 && CalReminder.hasPerm(c)) {
                calAlive = CalReminder.eventExists(c, calId);
                if (calAlive) {
                    calStart = CalReminder.eventStart(c, calId);
                    exdate = CalReminder.eventExdate(c, calId);
                }
            }
            out.put("calAlive", calAlive);
            out.put("calStart", calStart);
            out.put("calExdate", exdate);
            out.put("calPerm", CalReminder.hasPerm(c));
            out.put("verdict", reviewVerdict(mode, fired, firedNotifOk, alive, calAlive, now, triggerAt));
            return out.toString();
        } catch (Exception e) {
            try {
                out.put("ok", false);
                out.put("error", String.valueOf(e.getMessage()));
            } catch (Exception ignored) {}
            return out.toString();
        }
    }

    private static String reviewVerdict(String mode, boolean fired, boolean notifOk,
                                        boolean alive, boolean calAlive,
                                        long now, long triggerAt) {
        boolean past = now > triggerAt + 60 * 1000L;      /* 过了 1 分钟才算"应该响了" */
        if (!past) return "还没到点，等 " + ((triggerAt - now) / 1000) + " 秒再看";
        boolean hasAlarm = !"cal".equals(mode);
        if (hasAlarm) {
            if (fired && notifOk) return "闹钟通道通了：到点确实响了，通知也发出去了";
            if (fired && !notifOk) return "闹钟响了但通知权限当时是关的 → 用户什么也看不到";
            if (!alive) return "闹钟已经不在了 → 被系统清理（清后台 / 强行停止），不是排程问题";
            return "闹钟还在系统里却没响 → 被拦截了唤醒（电池白名单 / 自启动没开）";
        }
        if (!calAlive) return "日历事件没了 → 写失败或被删，这条通道不可用";
        return "日历事件还在，该在 " + hhmm(triggerAt + CalReminder.BACKUP_GAP_MS)
                + " 左右由日历 App 发通知，只能看通知栏才确认";
    }

    /** 毫秒 → "HH:mm:ss"，报告里给人看 */
    public static String hhmm(long ms) {
        if (ms <= 0) return "--:--";
        java.text.SimpleDateFormat f =
                new java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.US);
        f.setTimeZone(java.util.TimeZone.getDefault());
        return f.format(new java.util.Date(ms));
    }

    /* ==================== 现场快照 ==================== */

    /** 当前所有相关状态，给「现场」页用 */
    public static String snapshot(Context c) {
        JSONObject o = new JSONObject();
        try {
            o.put("notif", notifOn(c));
            o.put("chanOnce", chanImportance(c, ReminderReceiver.CH_ONCE));
            o.put("chanDaily", chanImportance(c, ReminderReceiver.CH_DAILY));
            o.put("exact", exactOk(c));
            o.put("battery", batteryOk(c));
            o.put("calPerm", CalReminder.hasPerm(c));
            o.put("calId", CalReminder.calendarId(c));
            o.put("calCount", CalReminder.eventCount(c));
            o.put("sdk", Build.VERSION.SDK_INT);
            o.put("brand", Build.BRAND + " " + Build.MODEL);
            o.put("pkg", c.getPackageName());
            o.put("pending", new JSONObject(RemindStore.all(c)));
            /* v8.41：日历广播到底有没有送进来。清后台之后这一栏还有值，
               就说明 EVENT_REMINDER 这条通道穿得过系统把闹钟一起撤掉的那一刀 */
            JSONObject ch = RemindStore.calHit(c);
            o.put("calHit", ch == null ? JSONObject.NULL : ch);
            o.put("runs", runs(c));
            return o.toString();
        } catch (Exception e) {
            return "{\"error\":\"" + e.getMessage() + "\"}";
        }
    }

    /** 撤销本次实验留下的闹钟和日历事件（不动用户的真实提醒） */
    public static String cleanup(Context c) {
        JSONArray runs = runs(c);
        int n = 0;
        try {
            for (int i = 0; i < runs.length(); i++) {
                JSONObject r = runs.getJSONObject(i);
                long code = r.optLong("code");
                long calId = r.optLong("calId");
                if (code > 0) {
                    try { ReminderUtil.cancel(c, code); } catch (Exception ignored) {}
                }
                if (calId > 0) {
                    try { CalReminder.deleteEvent(c, calId); n++; } catch (Exception ignored) {}
                }
            }
            p(c).edit().remove("runs").apply();
        } catch (Exception ignored) {}
        return "{\"ok\":true,\"cleared\":" + n + "}";
    }

    /* ==================== 记录 ==================== */

    private static void pushRun(Context c, JSONObject run) {
        try {
            JSONArray arr = runs(c);
            JSONArray neu = new JSONArray();
            neu.put(run);
            for (int i = 0; i < arr.length() && neu.length() < MAX_RUNS; i++) neu.put(arr.get(i));
            p(c).edit().putString("runs", neu.toString()).apply();
        } catch (Exception ignored) {}
    }

    private static JSONArray runs(Context c) {
        try {
            String s = p(c).getString("runs", "[]");
            JSONArray a = new JSONArray(s);
            return a == null ? new JSONArray() : a;
        } catch (Exception e) {
            return new JSONArray();
        }
    }

    private static JSONObject lastRun(Context c) {
        JSONArray a = runs(c);
        try {
            return a.length() > 0 ? a.getJSONObject(0) : null;
        } catch (Exception e) {
            return null;
        }
    }
}
