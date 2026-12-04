package com.wordnote.mobile;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

import org.json.JSONObject;

/**
 * 闹钟到点广播接收器：弹状态栏通知。
 * 日提醒（daily=1）弹完自动续排下一天；单次提醒弹完从持久化里清掉。
 */
public class ReminderReceiver extends BroadcastReceiver {

    public static final String CH_ONCE = "wordnote_once";
    public static final String CH_DAILY = "wordnote_daily";

    @Override
    public void onReceive(Context ctx, Intent in) {
        try {
            String title = in.getStringExtra("title");
            if (title == null || title.trim().isEmpty()) title = "词记";
            String text = in.getStringExtra("text");
            if (text == null || text.trim().isEmpty()) text = "复习时间到，该复习这轮单词了";
            boolean daily = "1".equals(in.getStringExtra("daily"));
            long code = in.getLongExtra("code", daily ? ReminderUtil.DAILY_CODE : 0L);

            boolean notifOk = notifAllowed(ctx);
            /* v9.2：通知自己单独兜一层。以前弹通知抛异常会跳过后面的
               removeOneshot，日历备胎 30 秒后又补一条 = 双响。 */
            try { notifyNow(ctx, daily, code, title, text); }
            catch (Exception ignored) { /* 不崩，但台账照清 */ }
            /* 记录本次触发（含 code）：页面靠它认「这声已经响过，别再补发」 */
            RemindStore.setLastFire(ctx, System.currentTimeMillis(), code, title, notifOk);

            if (daily) {
                /* 续排明天同一时间 */
                String t = in.getStringExtra("dailyTime");
                if (t == null || t.isEmpty()) t = "20:00";
                RemindStore.setDaily(ctx, t, title, text);
                long next = ReminderUtil.nextOccurrence(t);
                ReminderUtil.schedule(ctx, ReminderUtil.DAILY_CODE, next, title, text, "1", t);
                /* 闹钟已经响了 → 让日历那条「每天重复」的事件跳过今天。
                   不跳的话 30 秒后日历会在通知栏再补一条一模一样的，用户只会觉得是 bug。 */
                long deid = RemindStore.dailyCalEventId(ctx);
                if (deid > 0) CalReminder.skipToday(ctx, deid);
            } else {
                RemindStore.removeOneshot(ctx, code);
            }
        } catch (Exception ignored) {
            /* 通知失败也不能崩溃：广播 receiver 崩溃会弹"应用已停止" */
        }
    }

    /** 通知权限开没开（低了直接不弹，但要记下来给诊断看） */
    static boolean notifAllowed(Context ctx) {
        try {
            if (android.os.Build.VERSION.SDK_INT < 24) return true;
            NotificationManager nm =
                    (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
            return nm != null && nm.areNotificationsEnabled();
        } catch (Exception e) { return true; }
    }

    /**
     * 弹一条「词记」通知，点击直达复习页。
     *
     * 为什么是 static：闹钟路径（本类）和日历广播路径（{@link CalAlarmReceiver}）
     * 都要发同一条通知，两边各写一份必然走样 —— 用户在不同路径下点开，
     * 落到不同页面就会以为是 bug。
     */
    static void notifyNow(Context ctx, boolean daily, long code, String title, String text) {
        NotificationManager nm =
                (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        String chId = daily ? CH_DAILY : CH_ONCE;
        NotificationChannel ch = new NotificationChannel(chId,
                daily ? "每日任务提醒" : "复习到点提醒",
                NotificationManager.IMPORTANCE_HIGH);
        ch.setDescription("词记学习提醒");
        nm.createNotificationChannel(ch);

        /* 点击通知 → 打开 App 进**首页**（v8.44 改，之前是直接进复习卡）。
           用户要求"先看清情况，自己决定开始"：多点一步无伤大雅，
           被硬拽进复习反而像被打断。所以连「开始复习」那个动作按钮一起去掉了 ——
           留着它等于又开了一条直达复习的路，和这个决定自相矛盾。 */
        Intent open = new Intent(ctx, MainActivity.class);
        open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent contentPi = PendingIntent.getActivity(ctx, 1001, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        int icon = ctx.getApplicationInfo().icon;
        Notification n = new Notification.Builder(ctx, chId)
                .setSmallIcon(icon == 0 ? android.R.drawable.ic_dialog_info : icon)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text))
                .setAutoCancel(true)
                .setContentIntent(contentPi)
                .build();
        nm.notify(daily ? 2001 : (int) ((code + 1) & 0x7FFFFFFF), n);
    }
}
