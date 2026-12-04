package com.wordnote.mobile;

import android.Manifest;
import android.content.ContentResolver;
import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Context;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.provider.CalendarContract;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TimeZone;

/**
 * 日历备用提醒（v8.36）。
 *
 * 为什么需要它：国产 ROM 的「清理后台」会把进程连同本包全部闹钟一起撤掉
 * （实测：App 挂在最近任务里能响，划掉就彻底没声）。AlarmManager 再怎么
 * setExactAndAllowWhileIdle 也扛不住 —— 闹钟已经不存在了。
 * 系统日历 App 是厂商保护的应用，永远清不到它，所以把「同一时刻」再往
 * 日历里写一份，被清掉时由日历兜底响一次。
 *
 * 设计要点：
 *  - 事件写在**专属本地日历**（账户 wordnote / 类型 LOCAL）里，不污染个人日历；
 *    用户可以在系统日历里整体隐藏，我们也能一次性全清。
 *  - 事件时刻比闹钟**晚 {@link #BACKUP_GAP_MS}**。闹钟正常响应时会立刻删掉
 *    这条事件，所以不会重复响；闹钟被撤时事件才留下来兜底。
 *  - DESCRIPTION 里埋 `wordnote-code:<code>`，用于和 RemindStore 对账，
 *    找出「已经不存在待发提醒」的僵尸事件。
 *  - CUSTOM_APP_URI 指向词记自己的 scheme，认得这个字段的日历会在详情页
 *    给出「打开应用」入口（不保证每家都认，认不了就是两步，至少通知会响）。
 */
public final class CalReminder {

    /** 专属日历在系统日历里的显示名 */
    public static final String CAL_NAME = "词记";
    /** 本地日历账户名（ACCOUNT_TYPE_LOCAL 不需要同步适配器） */
    public static final String CAL_OWNER = "wordnote";
    /** 日历颜色：青绿，和首页「到期复习」那一档同色 */
    private static final int CAL_COLOR = 0xFF45BFA4;
    /** 事件里指向 App 的自定义 scheme（manifest 里已注册 intent-filter） */
    public static final String APP_URI = "wordnote://review";

    /**
     * 日历事件比闹钟晚多少。留出「闹钟响了 → 删事件」的时间窗，避免响两次。
     *
     * 演变：3 分钟（v8.36）→ 60 秒（v8.40）→ 30 秒（v8.44）。
     * 用户实测（realme RMX3562）「设 2 分钟，结果 4 分钟才响」—— 这台机器
     * 「清除后台」= 强行停止，闹钟必被撤，于是每次走到的都是日历这条腿，
     * 这个 gap 就是纯粹的白等。
     *
     * 为什么不压到用户提的 10 秒：**日历自身的提醒时刻有几十秒抖动**
     * （由系统日历 App 的刷新节奏决定，我们控制不了，就是上面那个"4 分钟"的成因）。
     * 10 秒和 30 秒在体感上的差别会被这个抖动吃掉，却实打实压缩了
     * 「闹钟响了 → Receiver 删事件」的余量，双响概率上升。30 秒是折中。
     */
    public static final long BACKUP_GAP_MS = 30 * 1000L;
    /** 事件时长（只是日历里的显示块，不影响到点提醒） */
    private static final long EVENT_DURATION_MS = 10 * 60 * 1000L;
    /** 过期多久后认定是僵尸事件（闹钟响过但没删掉 / 用户早就不需要了）
     *  v8.44 从 30 分钟缩到 10 分钟：响过的事件留着只会在日历里越堆越多，
     *  而「响过」的判定只能靠时间，10 分钟对一次复习提醒足够。 */
    private static final long STALE_MS = 10 * 60 * 1000L;
    /** 调试事件留多久再自动清（够用户回来看复查结果，又不至于越堆越多） */
    private static final long LAB_KEEP_MS = 24 * 60 * 60 * 1000L;

    private static final String TAG_CODE = "wordnote-code:";
    /**
     * 事件描述末尾那句提示。国产日历（realme/OPPO/小米…）都不认 CUSTOM_APP_URI，
     * 点通知只会停在日历详情页，用户不知道下一步该干嘛。这句至少告诉他怎么回去。
     */
    private static final String HINT_OPEN = "打开「词记」即可开始；点通知也是回到首页。";

    /** 正式提醒传进来的标题就是「词记」，日历里单看这两个字不知道是什么事 */
    private static String calTitle(String title) {
        String t = title == null ? "" : title.trim();
        if (t.isEmpty()) return "词记 · 该复习了";
        if ("词记".equals(t)) return "词记 · 该复习了";
        return t;
    }

    private CalReminder() {}

    public static boolean hasPerm(Context c) {
        try {
            return c.checkSelfPermission(Manifest.permission.READ_CALENDAR)
                        == PackageManager.PERMISSION_GRANTED
                && c.checkSelfPermission(Manifest.permission.WRITE_CALENDAR)
                        == PackageManager.PERMISSION_GRANTED;
        } catch (Exception e) {
            return false;
        }
    }

    /** 只找不建：返回专属日历的 _ID，没有则 0 */
    private static long findCalendar(Context c) {
        if (!hasPerm(c)) return 0;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(
                    CalendarContract.Calendars.CONTENT_URI,
                    new String[]{CalendarContract.Calendars._ID},
                    CalendarContract.Calendars.ACCOUNT_NAME + "=? AND "
                            + CalendarContract.Calendars.ACCOUNT_TYPE + "=?",
                    new String[]{CAL_OWNER, CalendarContract.ACCOUNT_TYPE_LOCAL},
                    null);
            if (cu != null && cu.moveToFirst()) return cu.getLong(0);
        } catch (Exception ignored) {
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        return 0;
    }

    /** 找专属日历，没有就建一个本地日历 */
    private static long ensureCalendar(Context c) {
        long id = findCalendar(c);
        if (id != 0) return id;
        if (!hasPerm(c)) return 0;
        try {
            /* 建本地日历必须走 syncadapter 通道并带上账户参数，否则系统拒绝写入 */
            Uri.Builder b = CalendarContract.Calendars.CONTENT_URI.buildUpon()
                    .appendQueryParameter(CalendarContract.CALLER_IS_SYNCADAPTER, "true")
                    .appendQueryParameter(CalendarContract.Calendars.ACCOUNT_NAME, CAL_OWNER)
                    .appendQueryParameter(CalendarContract.Calendars.ACCOUNT_TYPE,
                            CalendarContract.ACCOUNT_TYPE_LOCAL);
            ContentValues v = new ContentValues();
            v.put(CalendarContract.Calendars.ACCOUNT_NAME, CAL_OWNER);
            v.put(CalendarContract.Calendars.ACCOUNT_TYPE, CalendarContract.ACCOUNT_TYPE_LOCAL);
            v.put(CalendarContract.Calendars.NAME, CAL_NAME);
            v.put(CalendarContract.Calendars.CALENDAR_DISPLAY_NAME, CAL_NAME);
            v.put(CalendarContract.Calendars.CALENDAR_COLOR, CAL_COLOR);
            v.put(CalendarContract.Calendars.CALENDAR_ACCESS_LEVEL,
                    CalendarContract.Calendars.CAL_ACCESS_OWNER);
            v.put(CalendarContract.Calendars.OWNER_ACCOUNT, CAL_OWNER);
            v.put(CalendarContract.Calendars.VISIBLE, 1);
            v.put(CalendarContract.Calendars.SYNC_EVENTS, 0);
            Uri u = c.getContentResolver().insert(b.build(), v);
            return u == null ? 0 : ContentUris.parseId(u);
        } catch (Exception e) {
            return 0;
        }
    }

    /**
     * 写一条备用提醒事件。
     * @return 事件 _ID；没有日历权限 / 写入失败返回 0（宿主据此判断要不要提示）
     */
    public static long addEvent(Context c, long code, long triggerAt, String title, String text) {
        if (!hasPerm(c)) return 0;
        long calId = ensureCalendar(c);
        if (calId == 0) return 0;
        try {
            ContentResolver cr = c.getContentResolver();
            long start = triggerAt + BACKUP_GAP_MS;
            ContentValues v = new ContentValues();
            v.put(CalendarContract.Events.CALENDAR_ID, calId);
            v.put(CalendarContract.Events.TITLE, calTitle(title));
            v.put(CalendarContract.Events.DESCRIPTION,
                    (text == null ? "" : text) + "\n\n" + HINT_OPEN + "\n" + TAG_CODE + code);
            v.put(CalendarContract.Events.DTSTART, start);
            v.put(CalendarContract.Events.DTEND, start + EVENT_DURATION_MS);
            v.put(CalendarContract.Events.EVENT_TIMEZONE, TimeZone.getDefault().getID());
            v.put(CalendarContract.Events.HAS_ALARM, 1);
            try {
                v.put(CalendarContract.Events.CUSTOM_APP_URI, APP_URI);
            } catch (Exception ignored) { /* 很老的系统没有这个字段，不影响提醒 */ }
            Uri u = cr.insert(CalendarContract.Events.CONTENT_URI, v);
            if (u == null) return 0;
            long eid = ContentUris.parseId(u);
            /* 准时提醒（MINUTES=0）；METHOD_ALERT 才会弹通知 */
            try {
                ContentValues r = new ContentValues();
                r.put(CalendarContract.Reminders.EVENT_ID, eid);
                r.put(CalendarContract.Reminders.MINUTES, 0);
                r.put(CalendarContract.Reminders.METHOD,
                        CalendarContract.Reminders.METHOD_ALERT);
                cr.insert(CalendarContract.Reminders.CONTENT_URI, r);
            } catch (Exception ignored) {}
            return eid;
        } catch (Exception e) {
            return 0;
        }
    }

    /**
     * 写一条**每天重复**的备用提醒事件（每日任务提醒专用）。
     *
     * 和单次事件的区别：
     *  - 带 RRULE:FREQ=DAILY，日历自己每天生成实例，**不依赖词记活着**；
     *    这正是每日兜底的意义 —— 连开十天不开 App 也得每天响。
     *  - 因此不能像单次事件那样「响了就删」，删了明天就没了。
     *    闹钟正常响过的那天改成 {@link #skipDay} 跳过，第二天照旧。
     *  - 重复事件必须有 DURATION（不能同时给 DTEND），否则系统拒收。
     *
     * @param firstAt 第一次该响的绝对时刻（闹钟时刻，事件本身会再顺延 BACKUP_GAP_MS）
     * @return 事件 _ID；无权限 / 失败返回 0
     */
    public static long addDailyEvent(Context c, long firstAt, String title, String text) {
        if (!hasPerm(c)) return 0;
        long calId = ensureCalendar(c);
        if (calId == 0) return 0;
        try {
            long start = firstAt + BACKUP_GAP_MS;
            ContentValues v = new ContentValues();
            v.put(CalendarContract.Events.CALENDAR_ID, calId);
            v.put(CalendarContract.Events.TITLE, title == null ? "词记 · 今日任务" : title);
            v.put(CalendarContract.Events.DESCRIPTION,
                    (text == null ? "" : text) + "\n\n" + HINT_OPEN + "\n"
                    + TAG_CODE + ReminderUtil.DAILY_CODE);
            v.put(CalendarContract.Events.DTSTART, start);
            v.put(CalendarContract.Events.DURATION, "P10M");
            v.put(CalendarContract.Events.RRULE, "FREQ=DAILY");
            v.put(CalendarContract.Events.EVENT_TIMEZONE, TimeZone.getDefault().getID());
            v.put(CalendarContract.Events.HAS_ALARM, 1);
            try {
                v.put(CalendarContract.Events.CUSTOM_APP_URI, APP_URI);
            } catch (Exception ignored) {}
            Uri u = c.getContentResolver().insert(CalendarContract.Events.CONTENT_URI, v);
            if (u == null) return 0;
            long eid = ContentUris.parseId(u);
            try {
                ContentValues r = new ContentValues();
                r.put(CalendarContract.Reminders.EVENT_ID, eid);
                r.put(CalendarContract.Reminders.MINUTES, 0);
                r.put(CalendarContract.Reminders.METHOD,
                        CalendarContract.Reminders.METHOD_ALERT);
                c.getContentResolver().insert(CalendarContract.Reminders.CONTENT_URI, r);
            } catch (Exception ignored) {}
            return eid;
        } catch (Exception e) {
            return 0;
        }
    }

    /**
     * 让重复事件跳过**今天**（闹钟已经准点响过，日历不必在 30 秒后再补一声）。
     *
     * 为什么必须按 DTSTART 反推「今天那一场」的时刻：
     * EXDATE 是精确到秒的匹配，而闹钟实际触发往往比设定晚一两秒，
     * 拿 System.currentTimeMillis() 直接写会匹配不上 → 跳过失效 → 用户看到两条通知。
     *
     * 写失败也不影响今天之外的日子，最坏结果是多响一声 —— 宁可多响，不能漏。
     */
    public static void skipToday(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return;
        try {
            ContentResolver cr = c.getContentResolver();
            Uri eu = ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId);
            long dtstart = 0;
            String exist = null;
            Cursor cu = null;
            try {
                cu = cr.query(eu, new String[]{CalendarContract.Events.DTSTART,
                        CalendarContract.Events.EXDATE}, null, null, null);
                if (cu != null && cu.moveToFirst()) {
                    dtstart = cu.isNull(0) ? 0 : cu.getLong(0);
                    exist = cu.isNull(1) ? null : cu.getString(1);
                }
            } finally {
                if (cu != null) try { cu.close(); } catch (Exception ignored) {}
            }
            if (dtstart <= 0) return;
            /* 今天与 DTSTART 同一墙钟时刻的那一场 */
            java.util.Calendar src = java.util.Calendar.getInstance();
            src.setTimeInMillis(dtstart);
            java.util.Calendar today = java.util.Calendar.getInstance();
            today.set(java.util.Calendar.HOUR_OF_DAY, src.get(java.util.Calendar.HOUR_OF_DAY));
            today.set(java.util.Calendar.MINUTE, src.get(java.util.Calendar.MINUTE));
            today.set(java.util.Calendar.SECOND, src.get(java.util.Calendar.SECOND));
            today.set(java.util.Calendar.MILLISECOND, 0);
            long instance = today.getTimeInMillis();
            if (instance < dtstart) return;   /* 重复还没开始（DTSTART 是明天以后），今天没有实例 */
            String add = utc(instance);
            if (exist != null && exist.contains(add)) return;
            /* 只留最近 15 条，免得一年下来把字段撑成没人认识的长串 */
            String merged;
            if (exist == null || exist.trim().isEmpty()) {
                merged = add;
            } else {
                String[] parts = exist.split(",");
                StringBuilder sb = new StringBuilder();
                int from = Math.max(0, parts.length - 15);
                for (int i = from; i < parts.length; i++) {
                    if (sb.length() > 0) sb.append(',');
                    sb.append(parts[i].trim());
                }
                if (sb.length() > 0) sb.append(',');
                sb.append(add);
                merged = sb.toString();
            }
            ContentValues v = new ContentValues();
            v.put(CalendarContract.Events.EXDATE, merged);
            cr.update(eu, v, null, null);
        } catch (Exception ignored) {}
    }

    /** 毫秒 → 日历 EXDATE/RDATE 要求的 UTC 形式（yyyyMMdd'T'HHmmss'Z'） */
    private static String utc(long ms) {
        SimpleDateFormat f = new SimpleDateFormat("yyyyMMdd'T'HHmmss'Z'", Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("UTC"));
        return f.format(new Date(ms));
    }

    /** 专属日历的 _ID（0 = 还没建）。调试台用来判断「专属日历到底存不存在」 */
    public static long calendarId(Context c) {
        return findCalendar(c);
    }

    /** 事件的 DTSTART（毫秒）；查不到返回 0 */
    public static long eventStart(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return 0;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(
                    ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                    new String[]{CalendarContract.Events.DTSTART}, null, null, null);
            if (cu != null && cu.moveToFirst() && !cu.isNull(0)) return cu.getLong(0);
        } catch (Exception ignored) {
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        return 0;
    }

    /** 事件的 EXDATE 原文（重复事件跳过的日期串）；没有返回空串 */
    public static String eventExdate(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return "";
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(
                    ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                    new String[]{CalendarContract.Events.EXDATE}, null, null, null);
            if (cu != null && cu.moveToFirst() && !cu.isNull(0)) {
                String s = cu.getString(0);
                return s == null ? "" : s;
            }
        } catch (Exception ignored) {
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        return "";
    }

    /**
     * 这个事件是不是词记写的？是则返回它携带的 code，否则 0。
     *
     * 给 {@link CalAlarmReceiver} 用：日历 Provider 的 EVENT_REMINDER 广播
     * 是全系统广播，别人的日历事件也会从这儿过一遍，必须靠 DESCRIPTION 里
     * 埋的 wordnote-code: 认亲，否则会把别人的日程当成自己的提醒补一条通知。
     */
    public static long codeOfEvent(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return 0;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(
                    ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                    new String[]{CalendarContract.Events.DESCRIPTION}, null, null, null);
            if (cu != null && cu.moveToFirst()) return parseCode(cu.getString(0));
        } catch (Exception ignored) {
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        return 0;
    }

    /**
     * 这条每日事件**今天**是不是已经跳过（EXDATE 里有今天）。
     *
     * 闹钟响过才会跳过当天，所以「今天已跳过」等价于「今天闹钟正常响了，
     * 日历不用再补一条」。只比 8 位日期（yyyyMMdd），不抠到秒 ——
     * 时区/夏令时造成的几秒偏差不该影响判断。
     */
    public static boolean skippedToday(Context c, long eventId, long now) {
        String ex = eventExdate(c, eventId);
        if (ex == null || ex.isEmpty()) return false;
        try {
            /* v9.2：EXDATE 是按 UTC 写的（见 utc()），这里也必须按 UTC 比日期。
               原来用本地时区，UTC+8 的 00:00~08:00 会差一天 → 跳过失效 → 重复补发。 */
            SimpleDateFormat f = new SimpleDateFormat("yyyyMMdd", Locale.US);
            f.setTimeZone(TimeZone.getTimeZone("UTC"));
            return ex.contains(f.format(new Date(now)));
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * 这条事件有没有挂「提醒」。
     *
     * 事件写成功 ≠ 会响：必须 Reminders 表里有一条 METHOD_ALERT 的记录，
     * 否则日历里看得见、到点一声不响。这是排查时最容易漏的一环。
     */
    public static boolean hasAlert(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return false;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(CalendarContract.Reminders.CONTENT_URI,
                    new String[]{CalendarContract.Reminders.MINUTES},
                    CalendarContract.Reminders.EVENT_ID + "=?",
                    new String[]{String.valueOf(eventId)}, null);
            return cu != null && cu.getCount() > 0;
        } catch (Exception e) {
            return false;
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
    }

    /** 这条事件还在不在（用户在系统日历里手动删过就会不在） */
    public static boolean eventExists(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return false;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(
                    ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                    new String[]{CalendarContract.Events._ID}, null, null, null);
            return cu != null && cu.moveToFirst();
        } catch (Exception e) {
            return false;
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
    }

    public static void deleteEvent(Context c, long eventId) {
        if (eventId <= 0 || !hasPerm(c)) return;
        try {
            int n = c.getContentResolver().delete(
                    ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                    null, null);
            /* v9.2：少数 ROM 首次删除返回 0（Provider 还没提交），重试一次；
               仍失败也不抛异常打断提醒流程，留给下一轮对账再看。 */
            if (n <= 0) {
                c.getContentResolver().delete(
                        ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, eventId),
                        null, null);
            }
        } catch (Exception ignored) {}
    }

    /** 清空专属日历里的全部事件（用户关掉提醒 / 手动清理时用） */
    public static int clearAll(Context c) {
        long calId = findCalendar(c);
        if (calId == 0) return 0;
        try {
            return c.getContentResolver().delete(
                    CalendarContract.Events.CONTENT_URI,
                    CalendarContract.Events.CALENDAR_ID + "=?",
                    new String[]{String.valueOf(calId)});
        } catch (Exception e) {
            return 0;
        }
    }

    /**
     * 对账：删掉「已过期」和「code 已不在待发清单里」的事件。
     * 能清掉三类残留：闹钟响过但删失败的、用户取消提醒的、
     * App 被清导致日历响过之后留下的历史事件。
     *
     * ⚠ 每日重复事件必须单独放行：
     *  - 它的 DTSTART 是「第一次」的时刻，几天后必然「过期」，按过期删就等于第二天起不再提醒；
     *  - 它的 code 是 DAILY_CODE，不在 oneshotCodes 里，按孤儿删也会被误杀。
     *  这两种误杀都会让用户眼里「日历兜底突然就没了」，且毫无报错。
     *
     * @return 清掉的条数
     */
    public static int reconcile(Context c) {
        long calId = findCalendar(c);
        if (calId == 0) return 0;
        Cursor cu = null;
        List<Long> kill = new ArrayList<>();
        try {
            Set<Long> alive = RemindStore.oneshotCodes(c);
            long dailyCalId = RemindStore.dailyCalEventId(c);
            cu = c.getContentResolver().query(
                    CalendarContract.Events.CONTENT_URI,
                    new String[]{CalendarContract.Events._ID,
                            CalendarContract.Events.DESCRIPTION,
                            CalendarContract.Events.DTSTART},
                    CalendarContract.Events.CALENDAR_ID + "=?",
                    new String[]{String.valueOf(calId)}, null);
            if (cu == null) return 0;
            long now = System.currentTimeMillis();
            while (cu.moveToNext()) {
                long id = cu.getLong(0);
                String desc = cu.isNull(1) ? "" : cu.getString(1);
                long start = cu.isNull(2) ? 0 : cu.getLong(2);
                long code = parseCode(desc);
                if (ReminderLab.isLabCode(code)) {
                    /* 调试台的事件：正常留给「清理实验」，但**过了一天就自动收走**。
                       用户实测跑了几次实验后专属日历里堆了 6 条，他不会想起来点清理。 */
                    if (start > 0 && start < now - LAB_KEEP_MS) kill.add(id);
                    continue;
                }
                if (code == ReminderUtil.DAILY_CODE) {
                    /* 每日兜底：只在「用户已经关掉每日提醒」或「这条不是当前在用的那条」时才删 */
                    if (dailyCalId <= 0 || id != dailyCalId) kill.add(id);
                    continue;
                }
                boolean stale = start > 0 && start < now - STALE_MS;
                boolean orphan = code <= 0 || !alive.contains(code);
                if (stale || orphan) kill.add(id);
            }
        } catch (Exception ignored) {
            return 0;
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
        int n = 0;
        ContentResolver cr = c.getContentResolver();
        for (Long id : kill) {
            try {
                if (cr.delete(ContentUris.withAppendedId(
                        CalendarContract.Events.CONTENT_URI, id), null, null) > 0) n++;
            } catch (Exception ignored) {}
        }
        return n;
    }

    /** 专属日历里现有事件数（自检面板用） */
    public static int eventCount(Context c) {
        long calId = findCalendar(c);
        if (calId == 0) return 0;
        Cursor cu = null;
        try {
            cu = c.getContentResolver().query(CalendarContract.Events.CONTENT_URI,
                    new String[]{CalendarContract.Events._ID},
                    CalendarContract.Events.CALENDAR_ID + "=?",
                    new String[]{String.valueOf(calId)}, null);
            return cu == null ? 0 : cu.getCount();
        } catch (Exception e) {
            return 0;
        } finally {
            if (cu != null) try { cu.close(); } catch (Exception ignored) {}
        }
    }

    private static long parseCode(String desc) {
        if (desc == null) return 0;
        int i = desc.lastIndexOf(TAG_CODE);
        if (i < 0) return 0;
        int s = i + TAG_CODE.length();
        int e = s;
        while (e < desc.length() && Character.isDigit(desc.charAt(e))) e++;
        if (e <= s) return 0;
        try {
            return Long.parseLong(desc.substring(s, e));
        } catch (Exception ex) {
            return 0;
        }
    }
}
