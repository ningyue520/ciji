package com.wordnote.mobile;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.HashSet;
import java.util.Set;

/**
 * 提醒持久化存储。
 * 闹钟注册在系统 AlarmManager 里，但重启后系统会清空全部闹钟，
 * 所以每次注册都要把 {code, triggerAt, title, text, calEventId} 存进 SharedPreferences，
 * BootReceiver 开机后读出来重新注册；daily（每日固定时间提醒）单独存一份。
 *
 * v8.36 起多一个 calEventId：同一条提醒在系统日历里的备用事件 ID
 * （见 {@link CalReminder}）。它必须跟记录一起删，否则闹钟响了/用户取消了
 * 日历还会再响一次 —— 所以删除动作统一收在 {@link #removeOneshot} 里。
 */
public final class RemindStore {

    private static SharedPreferences p(Context c) {
        return c.getSharedPreferences("wordnote_remind", Context.MODE_PRIVATE);
    }

    /** 全量状态：{"ones":[{code,triggerAt,title,text}...], "daily":{time,title,text}|null} */
    public static synchronized String all(Context c) {
        return p(c).getString("json", "{\"ones\":[],\"daily\":null}");
    }

    public static synchronized void putOneshot(Context c, long code, long triggerAt,
                                               String title, String text, long calEventId) {
        try {
            JSONObject root = new JSONObject(all(c));
            JSONArray ones = root.optJSONArray("ones");
            if (ones == null) { ones = new JSONArray(); root.put("ones", ones); }
            for (int i = ones.length() - 1; i >= 0; i--) {
                if (ones.getJSONObject(i).optLong("code") == code) ones.remove(i);
            }
            JSONObject o = new JSONObject();
            o.put("code", code);
            o.put("triggerAt", triggerAt);
            o.put("title", title == null ? "词记" : title);
            o.put("text", text == null ? "" : text);
            if (calEventId > 0) o.put("calEventId", calEventId);
            ones.put(o);
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
    }

    /** 删一条单次提醒，**连带删掉它的日历备用事件**（否则日历会多响一次）。
     *  删日历的动作放在这里而不是调用方，是因为调用方有三处
     *  （到点触发 / 用户取消 / 对账清理），漏一处就是"取消完还响"。 */
    public static synchronized void removeOneshot(Context c, long code) {
        long calId = 0;
        try {
            JSONObject root = new JSONObject(all(c));
            JSONArray ones = root.optJSONArray("ones");
            if (ones != null) {
                for (int i = ones.length() - 1; i >= 0; i--) {
                    if (ones.getJSONObject(i).optLong("code") == code) {
                        calId = ones.getJSONObject(i).optLong("calEventId", 0);
                        ones.remove(i);
                    }
                }
            }
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
        if (calId > 0) CalReminder.deleteEvent(c, calId);
    }

    /** 当前还在待发状态的全部 code（供日历对账判断哪些事件是僵尸） */
    public static synchronized Set<Long> oneshotCodes(Context c) {
        Set<Long> out = new HashSet<>();
        try {
            JSONArray ones = new JSONObject(all(c)).optJSONArray("ones");
            if (ones != null) {
                for (int i = 0; i < ones.length(); i++) {
                    out.add(ones.getJSONObject(i).optLong("code"));
                }
            }
        } catch (Exception ignored) {}
        return out;
    }

    /** 查某条提醒对应的日历事件 ID，没有返回 0 */
    public static synchronized long calEventId(Context c, long code) {
        try {
            JSONArray ones = new JSONObject(all(c)).optJSONArray("ones");
            if (ones != null) {
                for (int i = 0; i < ones.length(); i++) {
                    JSONObject o = ones.getJSONObject(i);
                    if (o.optLong("code") == code) return o.optLong("calEventId", 0);
                }
            }
        } catch (Exception ignored) {}
        return 0;
    }

    public static synchronized void setDaily(Context c, String time, String title, String text) {
        setDaily(c, time, title, text, 0);
    }

    /** @param calEventId 每日兜底在系统日历里的重复事件 ID（0 = 没有/不需要改） */
    public static synchronized void setDaily(Context c, String time, String title, String text,
                                             long calEventId) {
        try {
            JSONObject root = new JSONObject(all(c));
            JSONObject old = root.optJSONObject("daily");
            JSONObject d = new JSONObject();
            d.put("time", time == null || time.isEmpty() ? "20:00" : time);
            d.put("title", title == null ? "词记 · 今日任务" : title);
            d.put("text", text == null ? "" : text);
            /* 打更新时闹钟会续排（ReminderReceiver 传 calEventId=0），
               不能因此把已有的事件 ID 抹掉，否则日历事件就变成没人管的孤儿。 */
            long eid = calEventId > 0 ? calEventId
                    : (old == null ? 0 : old.optLong("calEventId", 0));
            if (eid > 0) d.put("calEventId", eid);
            root.put("daily", d);
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
    }

    /** 每日兜底日历事件的 ID；没开 / 没权限 / 写失败都返回 0 */
    public static synchronized long dailyCalEventId(Context c) {
        try {
            JSONObject d = new JSONObject(all(c)).optJSONObject("daily");
            return d == null ? 0 : d.optLong("calEventId", 0);
        } catch (Exception ignored) {}
        return 0;
    }

    /** 当前每日提醒的时刻 "20:00"；没开返回空串 */
    public static synchronized String dailyTime(Context c) {
        try {
            JSONObject d = new JSONObject(all(c)).optJSONObject("daily");
            return d == null ? "" : d.optString("time", "");
        } catch (Exception ignored) {}
        return "";
    }

    /** 关掉每日提醒，**连带删掉那条每天重复的日历事件**（不删就是永远关不掉的提醒） */
    public static synchronized void clearDaily(Context c) {
        long eid = 0;
        try {
            JSONObject root = new JSONObject(all(c));
            JSONObject d = root.optJSONObject("daily");
            if (d != null) eid = d.optLong("calEventId", 0);
            root.put("daily", JSONObject.NULL);
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
        if (eid > 0) CalReminder.deleteEvent(c, eid);
    }

    /** 取某条单次提醒的完整快照；没有返回 null */
    public static synchronized JSONObject oneshot(Context c, long code) {
        try {
            JSONArray ones = new JSONObject(all(c)).optJSONArray("ones");
            if (ones != null) {
                for (int i = 0; i < ones.length(); i++) {
                    JSONObject o = ones.getJSONObject(i);
                    if (o.optLong("code") == code) return o;
                }
            }
        } catch (Exception ignored) {}
        return null;
    }

    /** 每日提醒的标题 / 正文（没开就退回默认文案） */
    public static synchronized String dailyField(Context c, String key, String def) {
        try {
            JSONObject d = new JSONObject(all(c)).optJSONObject("daily");
            if (d == null) return def;
            String s = d.optString(key, "");
            return s == null || s.isEmpty() ? def : s;
        } catch (Exception ignored) {}
        return def;
    }

    /**
     * 记一笔「日历提醒广播到过」。
     *
     * 这是整条 EVENT_REMINDER 方案成不成立的**唯一证据**：
     * 清后台之后如果诊断报告里还能看见「日历广播：收到」，
     * 说明这条通道穿得过系统把进程连同闹钟一起撤掉的那一刀。
     * 注意：用户手动强停（force-stop）会打 STOPPED 标志、本包所有广播都收不到，
     * 这条路径**未在真机验证过**，不能当成「清后台也一定响」的保证。
     *
     * 只留最近一次 + 累计次数，不攒日志（撑大存档）。
     */
    public static synchronized void setCalHit(Context c, long at, long eventId,
                                              long code, String note) {
        try {
            JSONObject root = new JSONObject(all(c));
            JSONObject old = root.optJSONObject("calhit");
            int n = old == null ? 0 : old.optInt("n", 0);
            JSONObject o = new JSONObject();
            o.put("at", at);
            o.put("n", n + 1);
            o.put("eid", eventId);
            o.put("code", code);
            o.put("note", note == null ? "" : note);
            root.put("calhit", o);
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
    }

    /** 最近一次日历广播命中；从没收到过返回 null */
    public static synchronized JSONObject calHit(Context c) {
        try {
            return new JSONObject(all(c)).optJSONObject("calhit");
        } catch (Exception ignored) {}
        return null;
    }

    /** 记录最近一次到点触发（用于识别"提醒被打断/通知被禁"） */
    public static synchronized void setLastFire(Context c, long at, long code, String title, boolean notifOk) {
        try {
            JSONObject root = new JSONObject(all(c));
            JSONObject o = new JSONObject();
            o.put("at", at);
            o.put("code", code);
            o.put("title", title == null ? "" : title);
            o.put("notifOk", notifOk);
            root.put("last", o);
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
    }

    /** 清理"早已过期但从未触发"的单次提醒（App 被强停会导致闹钟被系统清空）。
     *  @return 被清理的条数；同时把最近一条的过期时间写进 lastMissedAt 供页面提示 */
    public static synchronized int pruneStale(Context c) {
        int n = 0;
        java.util.List<Long> deadCal = new java.util.ArrayList<>();
        try {
            JSONObject root = new JSONObject(all(c));
            JSONArray ones = root.optJSONArray("ones");
            JSONObject last = root.optJSONObject("last");
            long lastAt = last == null ? 0 : last.optLong("at", 0);
            long now = System.currentTimeMillis();
            if (ones != null) {
                for (int i = ones.length() - 1; i >= 0; i--) {
                    long at = ones.getJSONObject(i).optLong("triggerAt");
                    /* v9.2：给日历兜底留够时间。备胎事件本来就比闹钟晚 30 秒，
                       系统日历刷新还可能再抖几十秒；原来 60 秒就判「僵尸」，会在
                       备胎还没来得及响时把它连带删掉。放宽到 10 分钟（与
                       CalReminder.STALE_MS 同量级），仍然远小于「真的被强停」的间隔。 */
                    if (at < now - 10 * 60 * 1000L && at > lastAt) {
                        long cid = ones.getJSONObject(i).optLong("calEventId", 0);
                        if (cid > 0) deadCal.add(cid);
                        ones.remove(i);
                        root.put("lastMissedAt", at);
                        n++;
                    }
                }
            }
            p(c).edit().putString("json", root.toString()).apply();
        } catch (Exception ignored) {}
        /* 闹钟没了，那条日历备用事件还留着 —— 不删的话下次打开日历会看见一堆过期残留 */
        for (Long id : deadCal) CalReminder.deleteEvent(c, id);
        return n;
    }
}
