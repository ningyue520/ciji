package com.wordnote.mobile;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * 系统状态变化后重挂闹钟（v8.35 从「只管开机」扩成一组广播）。
 *
 * 为什么不能只认 BOOT_COMPLETED：
 *  ① 快速开机 —— OPPO / vivo / 小米的"快速开机"发的是 QUICKBOOT_POWERON，
 *     根本不发 BOOT_COMPLETED。这些机器重启后，闹钟一条都不会重挂，
 *     要等用户自己打开一次 App 才恢复（用户理解成"重启后提醒就没了"）。
 *  ② 覆盖安装 —— MY_PACKAGE_REPLACED。装完新包后部分 ROM 会清掉本包闹钟，
 *     而词记更新很频繁，不重排就等于每次升级都掉一次提醒。
 *  ③ 改时间/改时区 —— TIME_SET / TIMEZONE_CHANGED。remindState 存的是绝对时间戳，
 *     时区一变，"晚上 20:00"就会被解释成别的钟点，必须按新时区重算每日提醒。
 *
 * 注：receiver 声明为 exported="false" 不影响接收系统广播 —— 系统是特权发送方，
 * 不受导出限制；反而能挡掉第三方 App 伪造这些广播。
 */
public class BootReceiver extends BroadcastReceiver {

    private static final String[] ACTIONS = {
            Intent.ACTION_BOOT_COMPLETED,                    /* 正常开机 */
            "android.intent.action.QUICKBOOT_POWERON",       /* 快速开机（OPPO/vivo/小米等） */
            "com.htc.intent.action.QUICKBOOT_POWERON",       /* HTC 系 */
            Intent.ACTION_MY_PACKAGE_REPLACED,               /* 覆盖安装本包 */
            Intent.ACTION_TIME_CHANGED,                      /* 手动改系统时间 */
            Intent.ACTION_TIMEZONE_CHANGED                   /* 换时区 */
    };

    @Override
    public void onReceive(Context ctx, Intent in) {
        if (in == null || in.getAction() == null) return;
        boolean hit = false;
        for (String a : ACTIONS) {
            if (a.equals(in.getAction())) { hit = true; break; }
        }
        if (!hit) return;   /* 不是关心的广播，直接走，不做任何事 */
        try { rescheduleAll(ctx); } catch (Exception ignored) {}
    }

    /** 从持久化里读出所有提醒，逐条重新挂回 AlarmManager。
     *  解析 JSON 会抛 JSONException，这里统一往上抛，由 onReceive 的 try 兜住 ——
     *  receiver 里绝不能漏异常出去，否则系统会弹「词记已停止运行」。 */
    private void rescheduleAll(Context ctx) throws Exception {
        JSONObject root = new JSONObject(RemindStore.all(ctx));
        long now = System.currentTimeMillis();

        /* 单次提醒：还没到点的就重挂；已经过期的清掉（不在这里补发，
           补发交给页面启动时的 pruneStale + resyncReminder，那里能提示用户） */
        JSONArray ones = root.optJSONArray("ones");
        if (ones != null) {
            for (int i = 0; i < ones.length(); i++) {
                JSONObject o = ones.getJSONObject(i);
                long at = o.optLong("triggerAt");
                long code = o.optLong("code");
                if (at > now) {
                    ReminderUtil.schedule(ctx, code, at,
                            o.optString("title", "词记"),
                            o.optString("text", ""), null, null);
                } else {
                    RemindStore.removeOneshot(ctx, code);
                }
            }
        }

        /* 每日提醒：按当前时区重算下一次，再挂 */
        JSONObject d = root.optJSONObject("daily");
        if (d != null) {
            String t = d.optString("time", "20:00");
            long next = ReminderUtil.nextOccurrence(t);
            ReminderUtil.schedule(ctx, ReminderUtil.DAILY_CODE, next,
                    d.optString("title", "词记 · 今日任务"),
                    d.optString("text", ""), "1", t);
        }
    }
}
