package com.wordnote.mobile;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.provider.CalendarContract;

import org.json.JSONObject;

import java.util.List;

/**
 * 系统日历提醒的广播钩子（v8.41）。
 *
 * <h3>为什么接这条广播</h3>
 * 词记的闹钟在「清除后台」时会被整包撤掉（realme 实测：PendingIntent 直接消失，
 * 电池白名单也拦不住），所以 v8.36 起每条提醒都同时写进系统日历兜底。
 * 但日历那条通知是**日历 App 自己**发的，点开只能停在日历详情页，回不到词记。
 *
 * <h3>这条广播是系统自己留的口子</h3>
 * 日历 Provider 到点会发一条 {@code android.intent.action.EVENT_REMINDER} 的
 * **隐式广播**。它被写进了 Android 8.0 之后的「隐式广播豁免名单」，官方给的理由是
 * 「日历 Provider 不知道谁是日历 App，所以这条广播必须是隐式的」——
 * 也就是说，静态注册在 Manifest 里也能收到，不受后台执行限制影响。
 * 但「不受后台执行限制」不等于扛得住用户手动强停：应用被打上 STOPPED 标志后，
 * 本包所有广播（含这条豁免的）都收不到。此路径**未在真机验证过**，不能当保底。
 * 收到之后系统会把词记的进程拉起来执行 {@link #onReceive}。
 *
 * <h3>收到之后做什么</h3>
 * 1. 靠事件 DESCRIPTION 里埋的 {@code wordnote-code:} 认亲 —— 这条广播是全系统的，
 *    别人的日程也会从这儿过一遍。
 * 2. 如果闹钟**没响过**（台账里那条还在），说明闹钟那条腿断了，
 *    立刻用词记自己的通知补一条：点击直达复习页，而不是日历详情页。
 * 3. 不管补没补，都把「收到过一次」记进台账（{@link RemindStore#setCalHit}）。
 *    这一笔是整个方案成不成立的唯一证据：清后台之后诊断报告里还能看见
 *    「日历广播：收到」，就说明这条通道穿得过系统那一刀。
 *
 * <h3>为什么不会双响</h3>
 * 闹钟正常响过时会走 {@link RemindStore#removeOneshot}，连带把日历事件删掉，
 * 事件都没了自然不会有广播。真收到广播而台账已空，说明闹钟先走一步，直接忽略。
 */
public class CalAlarmReceiver extends BroadcastReceiver {

    /** CalendarContract.ACTION_EVENT_REMINDER */
    public static final String ACTION_EVENT_REMINDER = "android.intent.action.EVENT_REMINDER";

    /** 事件时刻离现在超过这么久就认定是僵尸，不再补发（补了只会打扰） */
    private static final long WINDOW_MS = 2 * 60 * 60 * 1000L;

    /** DESCRIPTION 里的亲标记，和 CalReminder 里埋的是同一个串 */
    private static final String MARK = "wordnote-code:";

    @Override
    public void onReceive(Context ctx, Intent in) {
        long now = System.currentTimeMillis();
        try {
            if (in == null || !ACTION_EVENT_REMINDER.equals(in.getAction())) return;

            long eid = eventId(in);
            if (eid <= 0) eid = findRecent(ctx, now);

            long code = eid > 0 ? CalReminder.codeOfEvent(ctx, eid) : 0;
            if (code == 0) {
                RemindStore.setCalHit(ctx, now, eid, 0, "别人的日程，跳过");
                return;
            }

            /* 调试台的事件只记录不补发：它跑的是十步验证流程，
               中间插一条通知会打乱用户对「哪一步成功」的判断。 */
            if (ReminderLab.isLabCode(code)) {
                RemindStore.setCalHit(ctx, now, eid, code, "调试事件，只记录");
                return;
            }

            if (code == ReminderUtil.DAILY_CODE) onDaily(ctx, now, eid);
            else onOneshot(ctx, now, eid, code);

        } catch (Exception e) {
            try {
                RemindStore.setCalHit(ctx, now, 0, 0, "异常 " + e.getClass().getSimpleName());
            } catch (Exception ignored) {}
        }
    }

    /** 每日兜底：今天闹钟响过会 skipToday，没跳过就说明闹钟没响 */
    private void onDaily(Context c, long now, long eid) {
        if (RemindStore.dailyCalEventId(c) <= 0) {
            RemindStore.setCalHit(c, now, eid, ReminderUtil.DAILY_CODE, "每日已关闭");
            return;
        }
        if (CalReminder.skippedToday(c, eid, now)) {
            RemindStore.setCalHit(c, now, eid, ReminderUtil.DAILY_CODE, "闹钟今天已响，不补");
            return;
        }
        String t = RemindStore.dailyField(c, "title", "词记 · 今日任务");
        String x = RemindStore.dailyField(c, "text", "今天的单词还没背，打开词记开始复习。");
        ReminderReceiver.notifyNow(c, true, ReminderUtil.DAILY_CODE, t, x);
        CalReminder.skipToday(c, eid);
        RemindStore.setLastFire(c, now, ReminderUtil.DAILY_CODE, t, ReminderReceiver.notifAllowed(c));
        RemindStore.setCalHit(c, now, eid, ReminderUtil.DAILY_CODE, "闹钟没响，已补发通知");
    }

    /** 单次提醒：台账里还在 = 闹钟没响 */
    private void onOneshot(Context c, long now, long eid, long code) {
        JSONObject snap = RemindStore.oneshot(c, code);
        if (snap == null) {
            RemindStore.setCalHit(c, now, eid, code, "闹钟已响过，不补");
            return;
        }
        long at = snap.optLong("triggerAt", 0);
        if (at > 0 && now - at > WINDOW_MS) {
            RemindStore.setCalHit(c, now, eid, code, "过期太久，清理");
            RemindStore.removeOneshot(c, code);
            return;
        }
        String t = snap.optString("title", "词记");
        String x = snap.optString("text", "复习时间到，该复习这轮单词了");
        ReminderReceiver.notifyNow(c, false, code, t, x);
        RemindStore.setLastFire(c, now, code, t, ReminderReceiver.notifAllowed(c));
        RemindStore.setCalHit(c, now, eid, code, "闹钟没响，已补发通知");
        RemindStore.removeOneshot(c, code);
    }

    /**
     * 从广播里抠事件 id。
     * 各家 ROM 给的 data 长得不一样，三种都试：
     * {@code content://com.android.calendar/events/123}、
     * {@code content://com.android.calendar/events/123/alerts/456}、
     * 或者干脆只给一个 EXTRA_EVENT_ID。
     */
    private static long eventId(Intent in) {
        try {
            long e = in.getLongExtra(CalendarContract.EXTRA_EVENT_ID, 0);
            if (e > 0) return e;
        } catch (Exception ignored) {}
        Uri d;
        try { d = in.getData(); } catch (Exception e) { return 0; }
        if (d == null) return 0;
        List<String> seg = d.getPathSegments();
        if (seg == null) return 0;
        for (int i = 0; i + 1 < seg.size(); i++) {
            if ("events".equals(seg.get(i))) {
                try { return Long.parseLong(seg.get(i + 1)); } catch (Exception ignored) {}
            }
        }
        return 0;
    }

    /** 广播没带 id 时的兜底：找 10 分钟内到点、且 DESCRIPTION 带词记标记的事件 */
    private static long findRecent(Context c, long now) {
        if (!CalReminder.hasPerm(c)) return 0;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(CalendarContract.Events.CONTENT_URI,
                    new String[]{CalendarContract.Events._ID,
                                 CalendarContract.Events.DTSTART,
                                 CalendarContract.Events.DESCRIPTION},
                    null, null, CalendarContract.Events.DTSTART + " DESC");
            if (cu == null) return 0;
            int n = 0;
            while (cu.moveToNext() && n++ < 30) {
                long dt = cu.isNull(1) ? 0 : cu.getLong(1);
                if (dt <= 0 || Math.abs(now - dt) > 10 * 60 * 1000L) continue;
                String desc = cu.isNull(2) ? "" : cu.getString(2);
                if (desc != null && desc.contains(MARK)) return cu.getLong(0);
            }
        } catch (Exception ignored) {
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        return 0;
    }
}
