package com.wordnote.mobile;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

import java.util.Calendar;

/**
 * 闹钟调度工具。
 * 关键点：
 *  - v8.44 起优先用 setAlarmClock：系统把它当「用户真的要醒来的闹钟」对待，
 *    Doze 不推迟、厂商省电一般不碰，并在状态栏亮出小闹钟图标。
 *    那个图标顺带成了「这条提醒还活着吗」的指示灯 —— 清完后台瞄一眼就知道。
 *    **但它会跟系统时钟抢「下一个闹钟」的显示位**，所以设之前先看有没有更早的
 *    别人家的闹钟，有就让位，退回普通闹钟（这一条只是没图标，照样会响）。
 *  - 拿不到精确闹钟权限 / setAlarmClock 出任何异常时，降级 setAndAllowWhileIdle
 *    并返回 "inexact"，JS 侧据此提示"可能稍有延迟"，不再假报"准时"。
 *  - requestCode 由触发时间推导（triggerAt/60000，同一分钟唯一），
 *    取消/覆盖时用同一个 code 才能命中同一个闹钟。
 *  - 每日提醒固定 code=1900000001，重复设置自动覆盖旧的。
 */
public final class ReminderUtil {

    /** 每日提醒专用 requestCode（固定值，保证覆盖而不是叠加） */
    public static final long DAILY_CODE = 1900000001L;

    /** 原生侧开关存这里（WebView 的 localStorage 原生读不到） */
    private static final String PREF = "wordnote_native";
    private static final String KEY_CLOCK = "clockIcon";
    /** setAlarmClock 的 showIntent 固定 requestCode，覆盖而不是叠加 */
    private static final int SHOW_REQ = 1003;

    private ReminderUtil() {}

    /** 状态栏闹钟开关（默认开）。关掉就退回普通精确闹钟，不占状态栏也不抢显示位。 */
    public static boolean clockIconOn(Context ctx) {
        try {
            SharedPreferences sp =
                    ctx.getApplicationContext().getSharedPreferences(PREF, Context.MODE_PRIVATE);
            return sp.getBoolean(KEY_CLOCK, true);
        } catch (Throwable e) { return true; }
    }

    public static void setClockIcon(Context ctx, boolean on) {
        try {
            ctx.getApplicationContext().getSharedPreferences(PREF, Context.MODE_PRIVATE)
                    .edit().putBoolean(KEY_CLOCK, on).apply();
        } catch (Throwable ignored) {}
    }

    private static PendingIntent pi(Context ctx, long code, String title, String text,
                                    String daily, String dailyTime) {
        Intent it = new Intent(ctx, ReminderReceiver.class);
        it.putExtra("title", title == null ? "词记" : title);
        it.putExtra("text", text == null ? "复习时间到，该复习这轮单词了" : text);
        it.putExtra("code", code);
        if (daily != null) it.putExtra("daily", daily);
        if (dailyTime != null) it.putExtra("dailyTime", dailyTime);
        return PendingIntent.getBroadcast(ctx, (int) (code & 0x0FFFFFFF), it,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /**
     * 试着用 setAlarmClock 挂号。
     *
     * @return "clock" 成功；null 表示这次不该用（开关关了 / 要给更早的系统闹钟让位 / 系统拒绝）
     */
    private static String trySetAlarmClock(Context ctx, AlarmManager am,
                                           long triggerAt, PendingIntent fire) {
        if (!clockIconOn(ctx)) return null;

        /* 不抢用户自己的闹钟：系统里已经有一个更早的、而且不是我们排的，
           就让位给普通闹钟。否则用户设的明早 7 点起床闹钟会从状态栏"消失"
           （其实还在，只是不显示），很容易被当成闹钟丢了。 */
        try {
            AlarmManager.AlarmClockInfo next = am.getNextAlarmClock();
            if (next != null && next.getTriggerTime() < triggerAt && !isOurs(ctx, next)) {
                return null;
            }
        } catch (Throwable ignored) {}

        try {
            Intent show = new Intent(ctx, MainActivity.class);
            show.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            PendingIntent showPi = PendingIntent.getActivity(ctx, SHOW_REQ, show,
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            /* showIntent 指向词记首页：部分 ROM 点通知栏那条「下一个闹钟」会直接打开 App。 */
            am.setAlarmClock(new AlarmManager.AlarmClockInfo(triggerAt, showPi), fire);
            return "clock";
        } catch (Throwable e) {
            return null;   /* 任何异常都退回普通闹钟，绝不能让提醒设不上 */
        }
    }

    private static boolean isOurs(Context ctx, AlarmManager.AlarmClockInfo info) {
        try {
            PendingIntent si = info.getShowIntent();
            return si != null && ctx.getPackageName().equals(si.getCreatorPackage());
        } catch (Throwable e) { return false; }
    }

    /** @return "clock" 系统闹钟 / "exact" 精确触发 / "inexact" 降级非精确（Doze 下可能迟到） */
    public static String schedule(Context ctx, long code, long triggerAt,
                                  String title, String text, String daily, String dailyTime) {
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return "error:no_alarm_service";
        PendingIntent p = pi(ctx, code, title, text, daily, dailyTime);
        boolean exactAllowed = true;
        if (Build.VERSION.SDK_INT >= 31) {
            try { exactAllowed = am.canScheduleExactAlarms(); } catch (Exception e) { exactAllowed = false; }
        }
        try {
            if (exactAllowed) {
                String clock = trySetAlarmClock(ctx, am, triggerAt, p);
                if (clock != null) return clock;
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, p);
                return "exact";
            }
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, p);
            return "inexact";
        } catch (SecurityException se) {
            /* 个别 ROM 在 canScheduleExactAlarms()=true 时仍可能抛 SecurityException，兜底降级 */
            try {
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, p);
                return "inexact";
            } catch (Exception e) { return "error:" + e.getMessage(); }
        }
    }

    public static void cancel(Context ctx, long code) {
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        am.cancel(pi(ctx, code, null, null, null, null));
    }

    /**
     * 这个 code 对应的闹钟**现在是否真的在系统里**。
     *
     * 用 FLAG_NO_CREATE 反查：存在返回 PendingIntent，不存在返回 null。
     * PendingIntent 的匹配只看 requestCode + Intent 的 action/data/type/component/categories，
     * **不比较 extras**，所以这里不用把 title/text 塞回去也能命中同一个闹钟。
     *
     * 为什么需要它：`setExactAndAllowWhileIdle()` 不抛异常 ≠ 闹钟排上了。
     * 「排上了但被清理掉」和「压根没排上」在用户眼里完全一样（都不响），
     * 只有这一步能把两者分开。
     */
    public static boolean isScheduled(Context ctx, long code) {
        try {
            Intent it = new Intent(ctx, ReminderReceiver.class);
            PendingIntent p = PendingIntent.getBroadcast(ctx, (int) (code & 0x0FFFFFFF), it,
                    PendingIntent.FLAG_NO_CREATE | PendingIntent.FLAG_IMMUTABLE);
            return p != null;
        } catch (Exception e) {
            return false;
        }
    }

    /** "20:05" → 下一次出现的绝对时间戳（今天已过则算明天） */
    public static long nextOccurrence(String hhmm) {
        try {
            String[] sp = (hhmm == null ? "20:00" : hhmm).split(":");
            int h = Integer.parseInt(sp[0].trim());
            int m = Integer.parseInt(sp[1].trim());
            Calendar c = Calendar.getInstance();
            c.set(Calendar.HOUR_OF_DAY, h);
            c.set(Calendar.MINUTE, m);
            c.set(Calendar.SECOND, 0);
            c.set(Calendar.MILLISECOND, 0);
            if (c.getTimeInMillis() <= System.currentTimeMillis()) {
                c.add(Calendar.DAY_OF_YEAR, 1);
            }
            return c.getTimeInMillis();
        } catch (Exception e) {
            return System.currentTimeMillis() + 86400000L;
        }
    }
}
