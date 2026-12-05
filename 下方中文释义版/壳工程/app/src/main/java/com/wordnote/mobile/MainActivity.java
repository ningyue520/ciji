package com.wordnote.mobile;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlarmManager;
import android.app.DownloadManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ComponentName;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Looper;
import android.os.PowerManager;
import android.provider.MediaStore;
import android.provider.Settings;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintManager;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

public class MainActivity extends Activity {

    private WebView web;
    private ValueCallback<Uri[]> fileChooserCallback;
    private static final int REQ_FILE = 1001;
    private static final int REQ_SAVE = 1002;
    private static final int REQ_NOTIF = 1003;   /* 通知权限（原 1002 与 REQ_SAVE 冲突，已改） */
    private static final int REQ_CAL = 1004;     /* 日历权限（用来写备用提醒事件） */
    /** 本次运行内是否已经弹过日历权限窗：用来区分「第一次」和「被拒后不再询问」 */
    private boolean calAskedBefore = false;
    private int insetTopDp = 0, insetBottomDp = 0, insetLeftDp = 0, insetRightDp = 0;
    private long lastBackPressMs = 0L;

    /** 原生 TTS 桥接：window.AndroidTTS.speak(text, accent, gender) → 状态字符串
     *  以前是 void，setLanguage 的返回码和 speak 的失败全被 catch 吞掉，
     *  JS 端永远不知道到底读没读 —— 排查「点句子没声音」时只能在
     *  「没绑事件」和「TTS 坏了」之间猜。现在把结果如实返回：
     *    ok / empty / not_ready / no_engine / no_en / fail / error
     *  JS 拿不到返回值的旧包会当成 ok（见 ttsSpeak）。 */
    private static class TTSBridge {
        final TextToSpeech tts;
        /** TextToSpeech 是异步初始化的：还没回调就 speak 等于白读 */
        private volatile int initStatus = TextToSpeech.ERROR;
        private volatile boolean inited = false;
        /** 上一次朗读的真实进度：pending / playing / done / error / idle
         *  ⚠ speak() 返回 SUCCESS 只代表「请求被接受」，不等于真出声。
         *  不少国产 ROM 的引擎 setLanguage 通过、speak 返回 SUCCESS，
         *  随后在 onStart 之前就静默失败 —— 用户听到的是「点了没声」，
         *  而我们拿到的是 ok，于是永远不会去联网兜底（2026-10-25 用户报的 bug）。
         *  用 UtteranceProgressListener 记真实状态，让 JS 700ms 后复查。 */
        private volatile String lastUtter = "idle";
        TTSBridge(Context ctx) {
            tts = new TextToSpeech(ctx, status -> {
                initStatus = status;
                inited = true;
                /* 原来是「系统语音引擎不可用，单词发音将使用内置语音包」的 Toast。
                   2026-10-27 用户明确要求：能出声就别弹提示，走了哪条链路是内部兜底，
                   不该在启动时甩一条看起来像故障的通知（而且它讲的还是「兜底成功」）。
                   引擎缺失只记在 initStatus 里给 JS 查，界面上不主动说话。 */
            });
            try {
                tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                    @Override public void onStart(String utteranceId) { lastUtter = "playing"; }
                    @Override public void onDone(String utteranceId) { lastUtter = "done"; }
                    @Override public void onError(String utteranceId) { lastUtter = "error"; }
                    @Override public void onError(String utteranceId, int errorCode) { lastUtter = "error"; }
                });
            } catch (Exception ignored) {}
        }
        /** 给 JS 查：上一次 speak 到底有没有真的开始读 */
        @JavascriptInterface
        public String lastStatus() { return lastUtter; }
        /** 预热引擎（2026-11-12 加的，短语读音慢的 B 方案）：
         *  TextToSpeech 的构造是异步的，引擎服务绑定 + 语音数据装载都要时间。
         *  以前是「用户第一次点短语」才轮到引擎热身，那一下就得等 1~2 秒。
         *  这里只做 setLanguage / getVoices（不发任何声音），把这段准备时间
         *  挪到 App 启动、开会话、开详情页这些用户还在看界面的时刻。
         *  返回：ready / not_ready / no_engine / error —— 不发声，所以不会吵到用户。 */
        @JavascriptInterface
        public String warm(String accent) {
            if (tts == null) return "no_engine";
            if (!inited) return "not_ready";
            if (initStatus == TextToSpeech.ERROR) return "no_engine";
            try {
                Locale loc = "UK".equalsIgnoreCase(accent) ? Locale.UK : Locale.US;
                int lr = tts.setLanguage(loc);
                if (lr == TextToSpeech.LANG_MISSING_DATA || lr == TextToSpeech.LANG_NOT_SUPPORTED) {
                    lr = tts.setLanguage(Locale.ENGLISH);
                    if (lr == TextToSpeech.LANG_MISSING_DATA || lr == TextToSpeech.LANG_NOT_SUPPORTED) {
                        return "no_en";
                    }
                }
                try { tts.getVoices(); } catch (Exception ignored) {}
                return "ready";
            } catch (Exception e) { return "error"; }
        }
        /** 取消正在进行的朗读：JS 判定「说了半天没声」要转在线音频时，
         *  先把它掐掉，避免引擎晚一步出声、跟在线 mp3 撞成双重朗读。 */
        @JavascriptInterface
        public void stop() {
            try { if (tts != null) tts.stop(); } catch (Exception ignored) {}
            lastUtter = "idle";
        }
        @JavascriptInterface
        public String speak(String text, String accent, String gender) {
            if (text == null || text.trim().isEmpty()) return "empty";
            if (tts == null) return "no_engine";
            if (!inited) return "not_ready";
            if (initStatus == TextToSpeech.ERROR) return "no_engine";
            String clean = text.trim();
            try { tts.stop(); } catch (Exception ignored) {}
            try {
                Locale loc = "UK".equalsIgnoreCase(accent) ? Locale.UK : Locale.US;
                int lr = tts.setLanguage(loc);
                /* LANG_MISSING_DATA / LANG_NOT_SUPPORTED：中文 ROM 上的引擎
                   经常只带中文数据，这时 setLanguage 会失败、后面的 speak 静默无声。
                   换成通用的 Locale.ENGLISH 再试一次，还不行就明确告诉 JS。 */
                if (lr == TextToSpeech.LANG_MISSING_DATA || lr == TextToSpeech.LANG_NOT_SUPPORTED) {
                    lr = tts.setLanguage(Locale.ENGLISH);
                    if (lr == TextToSpeech.LANG_MISSING_DATA || lr == TextToSpeech.LANG_NOT_SUPPORTED) {
                        return "no_en";
                    }
                }
                tts.setSpeechRate(0.85f);
                // 部分引擎提供多音色，按性别尝试匹配
                Set<Voice> vs = tts.getVoices();
                if (vs != null && !vs.isEmpty()) {
                    Voice target = null;
                    String want = gender == null ? "" : gender.toLowerCase();
                    for (Voice v : vs) {
                        if (v.isNetworkConnectionRequired()) continue;
                        String nm = v.getName().toLowerCase();
                        boolean isF = nm.contains("female") || nm.contains("jenny") || nm.contains("aria")
                                || nm.contains("zira") || nm.contains("susan") || nm.contains("heera");
                        boolean isM = nm.contains("male") || nm.contains("david") || nm.contains("guy")
                                || nm.contains("daniel") || nm.contains("george");
                        if (want.contains("female") && isF) { target = v; break; }
                        if (want.contains("male") && isM) { target = v; break; }
                    }
                    if (target != null) tts.setVoice(target);
                }
            } catch (Exception ignored) {}
            Bundle params = new Bundle();
            params.putString(TextToSpeech.Engine.KEY_PARAM_UTTERANCE_ID, "wd");
            lastUtter = "pending";
            try {
                int r = tts.speak(clean, TextToSpeech.QUEUE_FLUSH, params, "wd");
                return r == TextToSpeech.SUCCESS ? "ok" : "fail";
            } catch (Exception e) { return "error"; }
        }
        void shutdown() {
            try { if (tts != null) tts.shutdown(); } catch (Exception ignored) {}
        }
    }

    private TTSBridge ttsBridge;
    private volatile String pendingText = null, pendingName = null;

    /** 原生保存桥接：window.AndroidBridge.saveText(json, filename) → 系统「下载/词记备份」 */
    @SuppressLint("StaticFieldLeak")
    private final Object bridge = new Object() {
        /** 弹系统「保存到」对话框（SAF）：用户选位置/改文件名后写入 */
        @JavascriptInterface
        public void saveFileAs(String text, String filename, String mime) {
            if (text == null) return;
            String name = (filename == null || filename.isEmpty()) ? "wordnote_backup.json" : filename;
            if (name.indexOf('.') < 0) name = name + ".json";
            pendingText = text;
            pendingName = name;
            String m = (mime == null || mime.isEmpty()) ? "application/octet-stream" : mime;
            Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType(m);
            i.putExtra(Intent.EXTRA_TITLE, name);
            runOnUiThread(() -> {
                try { startActivityForResult(i, REQ_SAVE); }
                catch (Exception e) {
                    Toast.makeText(MainActivity.this, "无法打开保存对话框: " + e.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
        }
        /** 系统打印（可另存为 PDF）：window.AndroidBridge.printHtml("词记打印表") */
        @JavascriptInterface
        public void printHtml(String jobName) {
            runOnUiThread(() -> {
                try {
                    PrintManager pm = (PrintManager) getSystemService(Context.PRINT_SERVICE);
                    String name = (jobName == null || jobName.isEmpty()) ? "词记打印表" : jobName;
                    PrintDocumentAdapter adapter = web.createPrintDocumentAdapter(name);
                    pm.print(name, adapter, new PrintAttributes.Builder().build());
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "打印失败: " + e.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
        }
        @JavascriptInterface
        public void saveText(String text, String filename) {
            if (text == null) return;
            String name = (filename == null || filename.isEmpty()) ? "wordnote_backup.json" : filename;
            if (name.indexOf('.') < 0) name = name + ".json";   // 保留 .xls 等扩展名，无扩展名默认 .json
            final String fname = name;
            try {
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, "application/json");
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH,
                            Environment.DIRECTORY_DOWNLOADS + "/词记备份");
                    Uri uri = getContentResolver().insert(
                            MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (uri != null) {
                        try (OutputStream os = getContentResolver().openOutputStream(uri)) {
                            os.write(text.getBytes("UTF-8"));
                        }
                        runOnUiThread(() -> Toast.makeText(MainActivity.this,
                                "备份已保存到 下载/词记备份/" + fname, Toast.LENGTH_LONG).show());
                        return;
                    }
                }
                File dir = new File(getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "词记备份");
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, name);
                try (FileOutputStream fos = new FileOutputStream(f)) {
                    fos.write(text.getBytes("UTF-8"));
                }
                final String p = f.getAbsolutePath();
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "备份已保存到 " + p, Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "备份保存失败: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }
        /** 保存到「下载/词记」并弹系统分享（可发微信/文件传输助手）：window.AndroidBridge.saveAndShare(text, filename, mime) */
        @JavascriptInterface
        public void saveAndShare(String text, String filename, String mime) {
            if (text == null) return;
            String name = (filename == null || filename.isEmpty()) ? "词记导出.txt" : filename;
            final String fname = name;
            final String m = (mime == null || mime.isEmpty()) ? "application/octet-stream" : mime;
            try {
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, m);
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH,
                            Environment.DIRECTORY_DOWNLOADS + "/词记");
                    Uri uri = getContentResolver().insert(
                            MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (uri != null) {
                        try (OutputStream os = getContentResolver().openOutputStream(uri)) {
                            os.write(text.getBytes("UTF-8"));
                        }
                        final Uri saved = uri;
                        runOnUiThread(() -> {
                            Toast.makeText(MainActivity.this,
                                    "已保存到 下载/词记/" + fname, Toast.LENGTH_SHORT).show();
                            shareUri(saved, m, fname);
                        });
                        return;
                    }
                }
                File dir = new File(getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "词记");
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, name);
                try (FileOutputStream fos = new FileOutputStream(f)) {
                    fos.write(text.getBytes("UTF-8"));
                }
                final String p = f.getAbsolutePath();
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "已保存到 " + p + "（旧系统不支持分享面板）", Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "保存失败: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }
        /** 保存音频包文件到应用私有目录：window.AndroidBridge.saveAudioBase64(word, b64, accent)
         *  存 filesDir/audio_<accent>/<word>_<accent>.mp3，返回 "ok" 或错误信息 */
        @JavascriptInterface
        public String saveAudioBase64(String word, String b64, String accent) {
            if (word == null || b64 == null) return "参数为空";
            byte[] data;
            try { data = android.util.Base64.decode(b64, android.util.Base64.DEFAULT); }
            catch (Exception e) { return "解码失败"; }
            if (data.length < 500) return "音频数据过短";
            String acc = (accent == null || accent.isEmpty()) ? "gb" : accent;
            String safe = word.replace(' ', '_').replace("'", "").replace("/", "_");
            try {
                File dir = new File(getFilesDir(), "audio_" + acc);
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, safe + "_" + acc + ".mp3");
                try (FileOutputStream fos = new FileOutputStream(f)) { fos.write(data); }
                return "ok";
            } catch (Exception e) { return "保存失败: " + e.getMessage(); }
        }
        /** 查询本地音频文件 URL：window.AndroidBridge.audioFileUrl(word, accent)
         *  返回 file:// 路径；不存在返回空字符串 */
        @JavascriptInterface
        public String audioFileUrl(String word, String accent) {
            if (word == null) return "";
            String acc = (accent == null || accent.isEmpty()) ? "gb" : accent;
            String safe = word.replace(' ', '_').replace("'", "").replace("/", "_");
            String name = safe + "_" + acc + ".mp3";
            /* ① 用户已下载的音频（英音包下载/美音补充）优先 */
            File f = new File(getFilesDir(), "audio_" + acc + "/" + name);
            if (f.exists()) return "file://" + f.getAbsolutePath();
            /* ② 内置美音包（APK assets/audio_us/，离线可用） */
            if ("us".equals(acc)) {
                try {
                    android.content.res.AssetFileDescriptor afd = getAssets().openFd("audio_us/" + name);
                    if (afd != null) { afd.close(); return "file:///android_asset/audio_us/" + name; }
                } catch (Exception ignored) {}
            }
            return "";
        }
        /** 原生安全下载音频（白名单域名，仅限 Oxford/Youdao 词典音频），返回 base64 或空串 */
        @JavascriptInterface
        public String downloadAudioBase64(String word, String accent) {
            if (word == null || word.trim().isEmpty()) return "";
            String clean = word.trim();
            String acc = "us".equalsIgnoreCase(accent) ? "us" : "gb";
            String slug = clean.toLowerCase(Locale.US).replaceAll("\\s+", "_").replaceAll("[^a-z0-9_\\-]", "");
            String[] candidates;
            try {
                String q = URLEncoder.encode(clean, "UTF-8");
                candidates = new String[]{
                        "https://ssl.gstatic.com/dictionary/static/sounds/oxford/" + slug + "--_" + acc + "_1.mp3",
                        "https://dict.youdao.com/dictvoice?audio=" + q + "&type=" + ("us".equals(acc) ? "2" : "1")
                };
            } catch (Exception e) {
                return "";
            }
            for (String rawUrl : candidates) {
                HttpURLConnection conn = null;
                try {
                    URL u = new URL(rawUrl);
                    String host = u.getHost() == null ? "" : u.getHost().toLowerCase(Locale.US);
                    if (!"ssl.gstatic.com".equals(host) && !"dict.youdao.com".equals(host)) continue;
                    conn = (HttpURLConnection) u.openConnection();
                    conn.setConnectTimeout(8000);
                    conn.setReadTimeout(8000);
                    conn.setInstanceFollowRedirects(true);
                    if (conn.getResponseCode() != 200) continue;
                    try (InputStream in = conn.getInputStream();
                         ByteArrayOutputStream bos = new ByteArrayOutputStream()) {
                        byte[] buf = new byte[4096];
                        int n;
                        while ((n = in.read(buf)) > 0) {
                            bos.write(buf, 0, n);
                            if (bos.size() > 2 * 1024 * 1024) break;
                        }
                        byte[] out = bos.toByteArray();
                        if (out.length >= 500) {
                            return android.util.Base64.encodeToString(out, android.util.Base64.NO_WRAP);
                        }
                    }
                } catch (Exception ignored) {
                } finally {
                    if (conn != null) conn.disconnect();
                }
            }
            return "";
        }

        /** 统计本地音频包：window.AndroidBridge.audioPackStats(accent)
         *  返回 "已下载N个" */
        @JavascriptInterface
        public String audioPackStats(String accent) {
            String acc = (accent == null || accent.isEmpty()) ? "gb" : accent;
            File dir = new File(getFilesDir(), "audio_" + acc);
            if (!dir.exists()) return "0";
            File[] fs = dir.listFiles();
            return fs == null ? "0" : String.valueOf(fs.length);
        }

        /* ==================== 提醒系统（v7.1 重写） ==================== */

        /**
         * 设置提醒：window.AndroidBridge.scheduleReminderEx(delayMs, title, text, daily, dailyTime)
         * @return "ok:<code>:<clock|exact|inexact>:<triggerAt>:<calEventId>" 成功；"error:..." 失败
         *   clock   = 已按系统闹钟挂号，Doze 不推迟、厂商省电一般不碰，状态栏有图标
         *   exact   = 普通精确闹钟，准点触发（状态栏闹钟关掉 / 让位给更早的系统闹钟时走这条）
         *   inexact = 系统限制精确闹钟，Doze 下可能延迟若干分钟
         *   calEventId = 系统日历里的备用事件 ID，0 表示没写成（没日历权限）
         */
        @JavascriptInterface
        public String scheduleReminderEx(double delayMs, String title, String text,
                                         String daily, String dailyTime) {
            try {
                long d = (long) delayMs;
                if (d < 5000) d = 5000;
                boolean isDaily = "1".equals(daily);
                long triggerAt = System.currentTimeMillis() + d;
                long code = isDaily ? ReminderUtil.DAILY_CODE : (triggerAt / 60000);
                String tt = (title == null || title.trim().isEmpty()) ? "词记" : title.trim();
                String xx = (text == null || text.trim().isEmpty())
                        ? "复习时间到，该复习这轮单词了" : text.trim();
                String r = ReminderUtil.schedule(MainActivity.this, code, triggerAt,
                        tt, xx, isDaily ? "1" : null, dailyTime);
                if (r.startsWith("error")) return r;
                if (isDaily) {
                    String wantTime = (dailyTime == null || dailyTime.isEmpty()) ? "20:00" : dailyTime;
                    /* v8.37：每日提醒也必须写日历。
                       v8.36 只给单次提醒接了兜底，每日这条走了 isDaily 分支就直接 return 了，
                       结果用户把每日提醒设成 1 分钟后、清掉后台 → 闹钟被撤 → 一点声都没有。
                       日历侧用「每天重复」事件，不靠词记活着，十天不开 App 也照响。 */
                    long eid = RemindStore.dailyCalEventId(MainActivity.this);
                    boolean timeChanged = !wantTime.equals(RemindStore.dailyTime(MainActivity.this));
                    /* 只在时刻变了才重建：每次启动 syncDailyReminder 都会走到这儿，
                       无条件重建会把今天已经 skip 掉的 EXDATE 抹掉 → 白响一声。 */
                    if (eid > 0 && timeChanged) {
                        CalReminder.deleteEvent(MainActivity.this, eid);
                        eid = 0;
                    }
                    if (eid <= 0 || !CalReminder.eventExists(MainActivity.this, eid)) {
                        /* 事件被用户在系统日历里手动删掉的情况：本地还留着 ID，
                           不查一下就会「看着有兜底、实际早就没了」。 */
                        eid = CalReminder.addDailyEvent(MainActivity.this, triggerAt, tt, xx);
                    }
                    RemindStore.setDaily(MainActivity.this, wantTime, tt, xx, eid);
                } else {
                    /* v8.36：同一条提醒再往系统日历写一份备用事件。
                       国产 ROM 清理后台会把本包闹钟全部撤掉（实测确认），
                       日历 App 是厂商保护应用、清不到，所以由它兜底。
                       事件时刻比闹钟晚 30 秒，闹钟正常响应会立刻删掉它 → 不会重复响。 */
                    long calEventId = CalReminder.addEvent(MainActivity.this, code, triggerAt, tt, xx);
                    RemindStore.putOneshot(MainActivity.this, code, triggerAt, tt, xx, calEventId);
                }
                long calId = RemindStore.calEventId(MainActivity.this, code);
                return "ok:" + code + ":" + r + ":" + triggerAt + ":" + calId;
            } catch (Exception e) {
                return "error:" + e.getMessage();
            }
        }

        /** 旧接口保留兼容：内部转调 scheduleReminderEx */
        @JavascriptInterface
        public String scheduleReminder(double delayMs, String title, String text) {
            return scheduleReminderEx(delayMs, title, text, "0", "");
        }

        /** 状态栏闹钟开关（v8.44）：排提醒时优先用 setAlarmClock，状态栏亮小闹钟图标。
         *  原生侧排程时读这个值，所以改完要重排一次提醒才生效（JS 侧会顺手 resyncReminder）。 */
        @JavascriptInterface
        public boolean setClockIcon(boolean on) {
            try {
                ReminderUtil.setClockIcon(MainActivity.this, on);
                return ReminderUtil.clockIconOn(MainActivity.this);
            } catch (Exception e) { return false; }
        }

        /** 读状态栏闹钟开关当前值 */
        @JavascriptInterface
        public boolean clockIconOn() {
            return ReminderUtil.clockIconOn(MainActivity.this);
        }

        /** 取消提醒：window.AndroidBridge.cancelReminder(code) → "ok"
         *  v8.36 起连带删掉日历备用事件（删在 RemindStore.removeOneshot 里统一做） */
        @JavascriptInterface
        public String cancelReminder(double code) {
            try {
                long c = (long) code;
                ReminderUtil.cancel(MainActivity.this, c);
                RemindStore.removeOneshot(MainActivity.this, c);
                return "ok";
            } catch (Exception e) { return "error:" + e.getMessage(); }
        }

        /* ==================== 日历备用提醒（v8.36） ====================
           闹钟在国产 ROM 清理后台时会被整包撤掉，日历 App 是厂商保护应用清不到，
           所以每条提醒再往专属日历写一份，由日历兜底。
           下面四个桥给页面用，页面只在「有没有日历权限」这一件事上需要感知。 */

        /** 有没有日历读写权限：window.AndroidBridge.hasCalendarPerm() → true/false */
        @JavascriptInterface
        public boolean hasCalendarPerm() {
            return CalReminder.hasPerm(MainActivity.this);
        }

        /** 申请日历权限；结果回调 window.__calPermResult(granted)
         *  **保证一定回调**：页面那边在等这个回调才排提醒，漏一次就是「点了没反应」。 */
        @JavascriptInterface
        public void requestCalendarPermission() {
            runOnUiThread(() -> {
                if (CalReminder.hasPerm(MainActivity.this)) {
                    calPermCallback(true);
                    return;
                }
                try {
                    requestPermissions(new String[]{
                            Manifest.permission.READ_CALENDAR,
                            Manifest.permission.WRITE_CALENDAR}, REQ_CAL);
                } catch (Exception e) {
                    calPermCallback(false);   /* 申请都发不出去，别让页面干等 */
                }
            });
        }

        private void calPermCallback(final boolean granted) {
            try {
                web.post(() -> {
                    try {
                        web.evaluateJavascript(
                                "try{window.__calPermResult&&window.__calPermResult(" + granted + ");}catch(e){}",
                                null);
                    } catch (Exception ignored) {}
                });
            } catch (Exception ignored) {}
        }

        /** 日历里现在挂了几条备用事件（自检面板用） */
        @JavascriptInterface
        public int calendarEventCount() {
            try { return CalReminder.eventCount(MainActivity.this); } catch (Exception e) { return -1; }
        }

        /** 清空专属日历（用户手动清理 / 关掉提醒时兜底） */
        @JavascriptInterface
        public int clearCalendar() {
            try { return CalReminder.clearAll(MainActivity.this); } catch (Exception e) { return 0; }
        }

        /** 取消每日提醒：window.AndroidBridge.cancelDailyReminder() → "ok" */
        @JavascriptInterface
        public String cancelDailyReminder() {
            try {
                ReminderUtil.cancel(MainActivity.this, ReminderUtil.DAILY_CODE);
                RemindStore.clearDaily(MainActivity.this);
                return "ok";
            } catch (Exception e) { return "error:" + e.getMessage(); }
        }

        /** 通知是否已授权：window.AndroidBridge.notificationsEnabled() → true/false */
        @JavascriptInterface
        public boolean notificationsEnabled() {
            try {
                if (Build.VERSION.SDK_INT < 24) return true;   /* API 24 前无此查询，默认视为可用 */
                NotificationManager nm =
                        (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
                return nm != null && nm.areNotificationsEnabled();
            } catch (Exception e) { return true; }
        }

        /** 持久化的提醒状态（JSON），供 JS 恢复按钮状态：window.AndroidBridge.getRemindState() */
        @JavascriptInterface
        public String getRemindState() {
            try { return RemindStore.all(MainActivity.this); } catch (Exception e) { return "{}"; }
        }

        /** 申请通知权限（Android 13+ 弹系统请求）。
         *  结果通过 JS 回调 window.__notifPermResult(granted) 通知页面。 */
        @JavascriptInterface
        public void requestNotificationPermission() {
            if (Build.VERSION.SDK_INT < 33) return;        /* 33 以下默认有通知权限 */
            try {
                int p = checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS);
                if (p != PackageManager.PERMISSION_GRANTED) {
                    /* 必须在 UI 线程调用，否则部分系统上弹窗不出现（旧版假死根因） */
                    runOnUiThread(() -> {
                        try {
                            requestPermissions(
                                    new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
                        } catch (Exception ignored) {}
                    });
                }
            } catch (Exception ignored) {}
        }

        /** 跳系统应用通知设置页：window.AndroidBridge.openNotificationSettings() */
        @JavascriptInterface
        public void openNotificationSettings() {
            runOnUiThread(() -> {
                try {
                    Intent i;
                    if (Build.VERSION.SDK_INT >= 26) {
                        i = new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS);
                        i.putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName());
                    } else {
                        i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                        i.setData(Uri.parse("package:" + getPackageName()));
                    }
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    startActivity(i);
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "无法打开系统设置: " + e.getMessage(),
                            Toast.LENGTH_LONG).show();
                }
            });
        }

        /** 跳"闹钟和提醒"特殊权限页（Android 12+ 精确闹钟被系统限制时引导用户开启） */
        @JavascriptInterface
        public void openExactAlarmSettings() {
            if (Build.VERSION.SDK_INT < 31) return;
            runOnUiThread(() -> {
                try {
                    Intent i = new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM);
                    i.setData(Uri.parse("package:" + getPackageName()));
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    startActivity(i);
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "请到系统设置→应用→词记→闹钟和提醒 开启",
                            Toast.LENGTH_LONG).show();
                }
            });
        }

        /* ==================== 提醒自检（调试版面板用） ==================== */

        /** 全量自检状态：window.AndroidBridge.debugStatus() → JSON 字符串 */
        @JavascriptInterface
        public String debugStatus() {
            try {
                JSONObject o = new JSONObject();
                NotificationManager nm =
                        (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
                o.put("notifEnabled", nm != null && nm.areNotificationsEnabled());
                if (Build.VERSION.SDK_INT >= 26 && nm != null) {
                    NotificationChannel c1 = nm.getNotificationChannel(ReminderReceiver.CH_ONCE);
                    NotificationChannel c2 = nm.getNotificationChannel(ReminderReceiver.CH_DAILY);
                    o.put("chanOnce", c1 == null ? -1 : c1.getImportance());
                    o.put("chanDaily", c2 == null ? -1 : c2.getImportance());
                }
                boolean exact = true;
                if (Build.VERSION.SDK_INT >= 31) {
                    AlarmManager am = (AlarmManager) getSystemService(Context.ALARM_SERVICE);
                    exact = am != null && am.canScheduleExactAlarms();
                }
                o.put("exactAlarm", exact);
                boolean ignored = true;
                if (Build.VERSION.SDK_INT >= 23) {
                    PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
                    ignored = pm != null && pm.isIgnoringBatteryOptimizations(getPackageName());
                }
                o.put("batteryIgnored", ignored);
                /* 日历备用提醒状态：没权限 = 清后台后没有任何东西能兜底 */
                o.put("calPerm", CalReminder.hasPerm(MainActivity.this));
                o.put("calCount", CalReminder.eventCount(MainActivity.this));
                o.put("pending", new JSONObject(RemindStore.all(MainActivity.this)));
                o.put("pkg", getPackageName());
                return o.toString();
            } catch (Exception e) {
                return "{\"error\":\"" + e.getMessage() + "\"}";
            }
        }

        /** 清理"早已过期但从未触发"的提醒，返回条数（>0 说明提醒被系统打断过） */
        @JavascriptInterface
        public int pruneStaleReminders() {
            try { return RemindStore.pruneStale(MainActivity.this); } catch (Exception e) { return 0; }
        }

        /**
         * v9.2：这条提醒现在到底什么情况，供 JS 的 resyncReminder() 判断要不要补发。
         * 返回 "最近触发时刻:触发它的code:系统闹钟是否还挂着(1/0)"。
         * 三者都拿不到时回 "0:0:0"，JS 会退回原来的自愈逻辑（向后兼容）。
         * isScheduled() 查的是系统里真实的 PendingIntent，不是本包台账。
         */
        @JavascriptInterface
        public String getReminderFireInfo(long code) {
            try {
                JSONObject last = new JSONObject(RemindStore.all(MainActivity.this)).optJSONObject("last");
                long at = last == null ? 0 : last.optLong("at", 0);
                long lc = last == null ? 0 : last.optLong("code", 0);
                boolean alive = ReminderUtil.isScheduled(MainActivity.this, code);
                return at + ":" + lc + ":" + (alive ? "1" : "0");
            } catch (Exception e) { return "0:0:0"; }
        }

        /* ==================== 提醒调试台（v8.38） ====================
           把「到点没响」拆成 10 步逐项验证，失败项直接给原因。
           用户一键复制整段发过来，不用再靠描述现象猜。
           调试用的 code 独立在 17 亿段，不写 RemindStore，不碰真实提醒。 */

        /** 跑一次实验：mode = alarm / cal / both，delaySec 多少秒后该响 */
        @JavascriptInterface
        public String labRun(String mode, int delaySec, String plan) {
            if (!BuildConfig.DEBUG) return "{\"ok\":false,\"disabled\":true}";
            try {
                return ReminderLab.run(MainActivity.this,
                        mode == null || mode.isEmpty() ? "both" : mode, delaySec, plan);
            } catch (Exception e) {
                return "{\"ok\":false,\"error\":\"" + e.getMessage() + "\"}";
            }
        }

        /** 复查最近一次实验：闹钟还在不在、响没响、日历事件还在不在 */
        @JavascriptInterface
        public String labReview() {
            if (!BuildConfig.DEBUG) return "{\"ok\":false,\"disabled\":true}";
            try { return ReminderLab.review(MainActivity.this); }
            catch (Exception e) { return "{\"ok\":false,\"error\":\"" + e.getMessage() + "\"}"; }
        }

        /** 现场快照：权限 / 渠道 / 日历 / 闹钟台账 / 机型 */
        @JavascriptInterface
        public String labSnapshot() {
            if (!BuildConfig.DEBUG) return "{\"ok\":false,\"disabled\":true}";
            try { return ReminderLab.snapshot(MainActivity.this); }
            catch (Exception e) { return "{\"ok\":false,\"error\":\"" + e.getMessage() + "\"}"; }
        }

        /** 撤掉实验留下的闹钟和日历事件（不动用户的真实提醒） */
        @JavascriptInterface
        public String labCleanup() {
            if (!BuildConfig.DEBUG) return "{\"ok\":false,\"disabled\":true}";
            try { return ReminderLab.cleanup(MainActivity.this); }
            catch (Exception e) { return "{\"ok\":false,\"error\":\"" + e.getMessage() + "\"}"; }
        }

        /** 复制到剪贴板：WebView 里 execCommand('copy') 不可靠，走原生（切主线程兼容各 ROM Looper 要求） */
        @JavascriptInterface
        public boolean copyText(final String s) {
            final String text = s == null ? "" : s;
            if (Looper.myLooper() == Looper.getMainLooper()) {
                try {
                    ClipboardManager cm =
                            (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                    if (cm == null) return false;
                    cm.setPrimaryClip(ClipData.newPlainText("词记诊断", text));
                    return true;
                } catch (Exception e) {
                    return false;
                }
            }
            if (isFinishing() || isDestroyed()) return false;
            final AtomicBoolean ok = new AtomicBoolean(false);
            final CountDownLatch latch = new CountDownLatch(1);
            try {
                runOnUiThread(() -> {
                    try {
                        ClipboardManager cm =
                                (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                        if (cm != null) {
                            cm.setPrimaryClip(ClipData.newPlainText("词记诊断", text));
                            ok.set(true);
                        }
                    } catch (Exception ignored) {
                    } finally {
                        latch.countDown();
                    }
                });
                latch.await(1500, TimeUnit.MILLISECONDS);
                return ok.get();
            } catch (Exception e) {
                return false;
            }
        }

        /** 跳电池优化白名单（国产 ROM 保活关键） */
        @JavascriptInterface
        public void openBatterySettings() {
            runOnUiThread(() -> {
                try {
                    if (Build.VERSION.SDK_INT >= 23) {
                        Intent i = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS);
                        i.setData(Uri.parse("package:" + getPackageName()));
                        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                        startActivity(i);
                        return;
                    }
                } catch (Exception ignored) {}
                try {
                    startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS));
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this,
                            "请手动到 设置→电池→词记 设为不优化", Toast.LENGTH_LONG).show();
                }
            });
        }

        /** 跳通知渠道设置页（重要性被调低/关闭时） */
        @JavascriptInterface
        public void openChannelSettings() {
            runOnUiThread(() -> {
                try {
                    if (Build.VERSION.SDK_INT >= 26) {
                        Intent i = new Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS);
                        i.putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName());
                        i.putExtra(Settings.EXTRA_CHANNEL_ID, ReminderReceiver.CH_ONCE);
                        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                        startActivity(i);
                    } else {
                        openNotificationSettings();
                    }
                } catch (Exception e) {
                    try { openNotificationSettings(); } catch (Exception ignored) {}
                }
            });
        }

        /* ==================== 提醒权限体检与逐项引导（v8.35） ====================
           为什么要有这一套：用户点「提醒我」之后到点不响，九成是权限/白名单没开，
           而这些东西分散在系统设置的五个不同页面里，用户根本不知道要开哪些。
           这里把「还缺什么」一次列出来，一条一个跳转，回来自动重新体检打勾。

           状态值 s：1 = 已开好；0 = 明确缺失（能检测）；-1 = 无法检测，只能引导用户自己确认
           （「允许自启动」「允许后台运行」是厂商私有开关，AOSP 没有任何 API 能读）。 */

        /** 国产 ROM 自启动管理页的候选组件，逐个试；全失败退回应用详情页 */
        private static final String[][] AUTOSTART_PAGES = {
                /* 小米 / Redmi */
                {"com.miui.securitycenter", "com.miui.permcenter.autostart.AutoStartManagementActivity"},
                /* 华为 / 荣耀 */
                {"com.huawei.systemmanager", "com.huawei.systemmanager.startupmgr.ui.StartupNormalAppListActivity"},
                {"com.huawei.systemmanager", "com.huawei.systemmanager.optimize.process.ProtectActivity"},
                /* OPPO / ColorOS / realme */
                {"com.coloros.safecenter", "com.coloros.safecenter.permission.startup.StartupAppListActivity"},
                {"com.coloros.safecenter", "com.coloros.safecenter.startupapp.StartupAppListActivity"},
                {"com.oppo.safe", "com.oppo.safe.permission.startup.StartupAppListActivity"},
                /* vivo / iQOO */
                {"com.vivo.permissionmanager", "com.vivo.permissionmanager.activity.BgStartUpManagerActivity"},
                {"com.iqoo.secure", "com.iqoo.secure.ui.phoneoptimize.AddWhiteListActivity"},
                /* 魅族 */
                {"com.meizu.safe", "com.meizu.safe.permission.SmartBGActivity"}
        };

        private void putItem(JSONArray arr, String k, String name, int s, String desc) {
            try {
                JSONObject o = new JSONObject();
                o.put("k", k);
                o.put("n", name);
                o.put("s", s);
                o.put("d", desc == null ? "" : desc);
                arr.put(o);
            } catch (Exception ignored) {}
        }

        /** 提醒相关权限全量体检：window.AndroidBridge.permissionAudit() → JSON */
        @JavascriptInterface
        public String permissionAudit() {
            JSONObject out = new JSONObject();
            JSONArray arr = new JSONArray();
            try {
                NotificationManager nm =
                        (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);

                /* ① 通知权限：Android 13+ 是运行时权限，且「应用通知总开关」可能被单独关掉 */
                boolean notifOk = true;
                if (Build.VERSION.SDK_INT >= 33) {
                    notifOk = checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                            == PackageManager.PERMISSION_GRANTED;
                }
                if (nm != null && !nm.areNotificationsEnabled()) notifOk = false;
                putItem(arr, "notif", "通知权限", notifOk ? 1 : 0,
                        notifOk ? "" : "系统不让发通知，提醒设了也看不见");
                /* ② 提醒通道重要性：0=关闭、1=最低（不弹不响），这两种系统会静默丢弃。
                      通道还没创建（-1）算通过 —— 第一次发通知时会自动建成高重要性。 */
                int impOnce = -1, impDaily = -1;
                if (Build.VERSION.SDK_INT >= 26 && nm != null) {
                    NotificationChannel c1 = nm.getNotificationChannel(ReminderReceiver.CH_ONCE);
                    NotificationChannel c2 = nm.getNotificationChannel(ReminderReceiver.CH_DAILY);
                    impOnce = c1 == null ? -1 : c1.getImportance();
                    impDaily = c2 == null ? -1 : c2.getImportance();
                }
                int worstImp = Math.min(impOnce, impDaily);
                boolean chanOk = (worstImp < 0) || (worstImp >= 2);
                putItem(arr, "chan", "提醒通道", chanOk ? 1 : 0,
                        chanOk ? "" : "通道被调成静音，通知会被系统丢掉");

                /* ③ 电池优化白名单：不加入的话国产 ROM 会清后台，闹钟到点唤不醒进程 */
                boolean battOk = true;
                if (Build.VERSION.SDK_INT >= 23) {
                    PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
                    battOk = pm != null && pm.isIgnoringBatteryOptimizations(getPackageName());
                }
                putItem(arr, "battery", "电池不优化", battOk ? 1 : 0,
                        battOk ? "" : "省电策略会清后台，到点唤不醒 App");

                /* ④ 日历备用提醒：国产 ROM 清后台会撤掉本包闹钟，日历清不到。
                       有权限就能写一条"晚 30 秒"的备用事件，被清了也有声。 */
                boolean calOk = CalReminder.hasPerm(MainActivity.this);
                putItem(arr, "cal", "日历备用提醒", calOk ? 1 : 0,
                        calOk ? "" : "清后台后闹钟会被撤，日历能兜底");

                /* ⑤⑥ 厂商私有开关：AOSP 查不到，只能引导。值恒为 -1。 */
                putItem(arr, "auto", "允许自启动", -1,
                        "重启后要重挂闹钟，不少手机默认禁止");
                putItem(arr, "bg", "允许后台运行", -1,
                        "长期不开会被冻结，到点就不响");

                out.put("items", arr);
                out.put("brand", Build.MANUFACTURER == null ? "" : Build.MANUFACTURER);
                out.put("sdk", Build.VERSION.SDK_INT);
                return out.toString();
            } catch (Exception e) {
                return "{\"items\":[],\"error\":\"" + e.getMessage() + "\"}";
            }
        }

        /** 打开某一项的设置页：window.AndroidBridge.openPermissionPage(key) */
        @JavascriptInterface
        public void openPermissionPage(final String key) {
            runOnUiThread(() -> {
                try {
                    if ("notif".equals(key)) {
                        /* 还没申请过 → 先弹系统权限窗；已经被拒过 → 只能跳设置页
                           （Android 13+ 用户拒绝两次后系统不再弹窗，requestPermissions 会静默返回 false） */
                        if (Build.VERSION.SDK_INT >= 33
                                && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                                   != PackageManager.PERMISSION_GRANTED
                                && !shouldShowRequestPermissionRationale(
                                        Manifest.permission.POST_NOTIFICATIONS)) {
                            requestPermissions(
                                    new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIF);
                        } else {
                            openNotificationSettings();
                        }
                        return;
                    }
                    if ("chan".equals(key)) { openChannelSettings(); return; }
                    if ("battery".equals(key)) { openBatterySettings(); return; }
                    if ("cal".equals(key)) {
                        /* 没授权 → 直接弹系统权限窗；被"拒绝且不再询问"过 → 只能进应用详情页手动开 */
                        if (!CalReminder.hasPerm(MainActivity.this)) {
                            if (!shouldShowRequestPermissionRationale(Manifest.permission.WRITE_CALENDAR)
                                    && calAskedBefore) {
                                openAppDetail();
                            } else {
                                calAskedBefore = true;
                                requestPermissions(new String[]{
                                        Manifest.permission.READ_CALENDAR,
                                        Manifest.permission.WRITE_CALENDAR}, REQ_CAL);
                            }
                        }
                        return;
                    }
                    if ("auto".equals(key)) {
                        if (!tryAutostartPage()) openAppDetail();
                        return;
                    }
                    if ("bg".equals(key)) { openAppDetail(); return; }
                    openAppDetail();
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "打不开这个设置页，请手动到系统设置里找",
                            Toast.LENGTH_LONG).show();
                }
            });
        }

        /** 逐个尝试厂商自启动页；没有一个能开就返回 false（调用方退到应用详情页） */
        private boolean tryAutostartPage() {
            for (String[] cn : AUTOSTART_PAGES) {
                try {
                    Intent i = new Intent();
                    i.setComponent(new ComponentName(cn[0], cn[1]));
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    startActivity(i);
                    return true;   /* 能走到这里说明这个组件存在并已启动 */
                } catch (Exception ignored) {
                    /* 这一家没有，试下一家 */
                }
            }
            return false;
        }

        /** 应用详情页（兜底）：从这儿能进「电池」「权限」「自启动」等所有系统设置
            注意：本方法在匿名 bridge 对象里，`this` 指的是那个匿名 Object，
            必须写 MainActivity.this 才能拿到 Context。 */
        private void openAppDetail() {
            try {
                Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                i.setData(Uri.parse("package:" + getPackageName()));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(i);
            } catch (Exception e) {
                Toast.makeText(MainActivity.this, "请手动到 系统设置→应用→词记 里设置",
                        Toast.LENGTH_LONG).show();
            }
        }

        /** 保存二进制（PDF 等）到「下载/词记」并弹分享：window.AndroidBridge.saveBytesBase64(b64, filename, mime) */
        @JavascriptInterface
        public void saveBytesBase64(String b64, String filename, String mime) {
            if (b64 == null) return;
            byte[] data;
            try { data = android.util.Base64.decode(b64, android.util.Base64.DEFAULT); }
            catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "导出失败: 数据解码错误", Toast.LENGTH_LONG).show());
                return;
            }
            final byte[] payload = data;
            String name = (filename == null || filename.isEmpty()) ? "词记导出.pdf" : filename;
            if (name.indexOf('.') < 0) name = name + ".pdf";
            final String fname = name;
            final String m = (mime == null || mime.isEmpty()) ? "application/pdf" : mime;
            try {
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, m);
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH,
                            Environment.DIRECTORY_DOWNLOADS + "/词记");
                    Uri uri = getContentResolver().insert(
                            MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (uri != null) {
                        try (OutputStream os = getContentResolver().openOutputStream(uri)) {
                            os.write(payload);
                        }
                        final Uri saved = uri;
                        runOnUiThread(() -> {
                            Toast.makeText(MainActivity.this,
                                    "已保存到 下载/词记/" + fname, Toast.LENGTH_SHORT).show();
                            shareUri(saved, m, fname);
                        });
                        return;
                    }
                }
                File dir = new File(getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "词记");
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, name);
                try (FileOutputStream fos = new FileOutputStream(f)) { fos.write(payload); }
                final String p = f.getAbsolutePath();
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "已保存到 " + p + "（旧系统不支持分享面板）", Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this,
                        "导出失败: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }
        private void shareUri(Uri uri, String mime, String fname) {
            try {
                Intent share = new Intent(Intent.ACTION_SEND);
                share.setType(mime);
                share.putExtra(Intent.EXTRA_STREAM, uri);
                share.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                Intent chooser = Intent.createChooser(share, "分享 " + fname);
                startActivity(chooser);
            } catch (Exception e) {
                Toast.makeText(MainActivity.this, "分享面板打开失败，文件已保存", Toast.LENGTH_LONG).show();
            }
        }
    };

    /**
     * 状态栏 / 导航栏配色桥接：window.WNBars.setTheme("dark"|"navy"|"light")
     * styles.xml 里默认写死 #101318（冷启动不闪奶白），这里由 JS 在 applyTheme()
     * 里通知原生一起换。三个色值跟 App 自己的顶栏严格同色，接缝看不出来：
     *   light #F6F1E4 / dark #101318 / navy #0E1F33（实测 getComputedStyle 取得）。
     */
    private boolean isNightModeActive() {
        int ui = getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK;
        return ui == Configuration.UI_MODE_NIGHT_YES;
    }

    private class BarsBridge {
        @JavascriptInterface
        public boolean isSystemDark() {
            return isNightModeActive();
        }

        @JavascriptInterface
        public void setTheme(final String mode) {
            runOnUiThread(() -> {
                try {
                    String m = mode == null ? "dark" : mode.toLowerCase(Locale.US);
                    if ("auto".equals(m)) {
                        m = isNightModeActive() ? "dark" : "light";
                    }
                    boolean ice = "ice".equals(m);
                    boolean light = "light".equals(m) || "paper".equals(m) || ice;
                    boolean dark = !light;
                    int bg = "paper".equals(m) ? 0xFFF3ECD8
                             : "light".equals(m) ? 0xFFF6F1E4
                             : ice ? 0xFFE9F1FA
                             : "navy".equals(m) ? 0xFF0E1F33 : 0xFF101318;
                    Window w = getWindow();
                    w.setStatusBarColor(bg);
                    w.setNavigationBarColor(bg);
                    View decor = w.getDecorView();
                    /* 图标明暗：SDK30+ 用 WindowInsetsController，老版本退回 setSystemUiVisibility。
                       两条都设，覆盖被系统/厂商 ROM 忽略某一种的情况。 */
                    if (Build.VERSION.SDK_INT >= 30) {
                        try {
                            WindowInsetsController c =
                                    w.getInsetsController();
                            if (c != null) {
                                int mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS;
                                if (Build.VERSION.SDK_INT >= 26) {
                                    mask |= WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                                }
                                c.setSystemBarsAppearance(light ? mask : 0, mask);
                            }
                        } catch (Exception ignored) {}
                    }
                    int flags = decor.getSystemUiVisibility();
                    if (Build.VERSION.SDK_INT >= 23) {
                        flags = dark
                                ? (flags & ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR)
                                : (flags | View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
                    }
                    if (Build.VERSION.SDK_INT >= 26) {
                        flags = dark
                                ? (flags & ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR)
                                : (flags | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
                    }
                    decor.setSystemUiVisibility(flags);
                } catch (Exception ignored) {}
            });
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        /* 仅调试版开启 WebView 远程调试 */
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        ttsBridge = new TTSBridge(this);
        mountWebView();
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void mountWebView() {
        if (web != null) {
            try { web.destroy(); } catch (Exception ignored) {}
            web = null;
        }
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);          // localStorage
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        if (Build.VERSION.SDK_INT >= 16) s.setAllowFileAccessFromFileURLs(true);
        /* 关闭跨域通用文件访问：在线音频下载已改走原生白名单桥 downloadAudioBase64 */
        if (Build.VERSION.SDK_INT >= 21) s.setAllowUniversalAccessFromFileURLs(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMinimumFontSize(1);
        s.setMinimumLogicalFontSize(1);
        s.setTextZoom(100);

        /* 文件选择：上传词书 / 恢复备份 */
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> cb,
                                             FileChooserParams params) {
                if (fileChooserCallback != null) {
                    fileChooserCallback.onReceiveValue(null);
                }
                fileChooserCallback = cb;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("*/*");
                i.putExtra(Intent.EXTRA_MIME_TYPES,
                        new String[]{"text/plain", "text/comma-separated-values",
                                "application/json", "text/tab-separated-values", "text/csv"});
                try {
                    startActivityForResult(Intent.createChooser(i, "选择词书文件"), REQ_FILE);
                } catch (Exception e) {
                    fileChooserCallback = null;
                    return false;
                }
                return true;
            }
        });

        /* 下载：导出/下载触发系统下载管理器 */
        web.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String userAgent, String contentDisposition,
                                        String mimetype, long contentLength) {
                if (url == null) return;
                try {
                    Uri src = Uri.parse(url);
                    if (url.startsWith("blob:")) {
                        runOnUiThread(() -> Toast.makeText(MainActivity.this,
                                "此链接无法直接下载，请改用「导出备份」按钮", Toast.LENGTH_LONG).show());
                        return;
                    }
                    DownloadManager.Request req = new DownloadManager.Request(src);
                    req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                    ((DownloadManager) getSystemService(DOWNLOAD_SERVICE)).enqueue(req);
                } catch (Exception e) {
                    runOnUiThread(() -> Toast.makeText(MainActivity.this,
                            "下载失败: " + e.getMessage(), Toast.LENGTH_LONG).show());
                }
            }
        });

        /* 原生 TTS + 备份保存 桥接 */
        web.addJavascriptInterface(ttsBridge, "AndroidTTS");
        web.addJavascriptInterface(bridge, "AndroidBridge");
        web.addJavascriptInterface(new BarsBridge(), "WNBars");

        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                pushSafeAreaToWeb();
            }

            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                /* 防止后台内存回收导致 WebView 白屏卡死：安全销毁并重建实例 */
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "界面已自动恢复", Toast.LENGTH_SHORT).show();
                    mountWebView();
                });
                return true;
            }
        });

        web.setOnApplyWindowInsetsListener((v, insets) -> {
            float density = Math.max(1f, getResources().getDisplayMetrics().density);
            if (Build.VERSION.SDK_INT >= 30) {
                Insets ins = insets.getInsets(
                        WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                insetTopDp = Math.round(ins.top / density);
                insetBottomDp = Math.round(ins.bottom / density);
                insetLeftDp = Math.round(ins.left / density);
                insetRightDp = Math.round(ins.right / density);
            } else {
                insetTopDp = Math.round(insets.getSystemWindowInsetTop() / density);
                insetBottomDp = Math.round(insets.getSystemWindowInsetBottom() / density);
                insetLeftDp = Math.round(insets.getSystemWindowInsetLeft() / density);
                insetRightDp = Math.round(insets.getSystemWindowInsetRight() / density);
            }
            pushSafeAreaToWeb();
            return insets;
        });

        web.loadUrl("file:///android_asset/wordnote.html");
        setContentView(web);
        if (Build.VERSION.SDK_INT >= 20) web.requestApplyInsets();
    }

    private void pushSafeAreaToWeb() {
        if (web == null) return;
        final String js = "try{var r=document.documentElement.style;"
                + "r.setProperty('--sat','" + insetTopDp + "px');"
                + "r.setProperty('--sab','" + insetBottomDp + "px');"
                + "r.setProperty('--sal','" + insetLeftDp + "px');"
                + "r.setProperty('--sar','" + insetRightDp + "px');"
                + "}catch(e){}";
        web.post(() -> {
            try { web.evaluateJavascript(js, null); } catch (Exception ignored) {}
        });
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        if (web == null) return;
        if (Build.VERSION.SDK_INT >= 20) web.requestApplyInsets();
        final boolean dark = isNightModeActive();
        final String js = "try{"
                + "window.__onSystemThemeChanged&&window.__onSystemThemeChanged(" + dark + ");"
                + "window.__onViewportChanged&&window.__onViewportChanged();"
                + "}catch(e){}";
        web.post(() -> {
            pushSafeAreaToWeb();
            try { web.evaluateJavascript(js, null); } catch (Exception ignored) {}
        });
        /* 旋转/折叠屏展开动画结束后再补推一次安全区与重排（约 220ms），确保 WebView 拿到最终视口尺寸 */
        web.postDelayed(() -> {
            if (web == null) return;
            pushSafeAreaToWeb();
            try {
                web.evaluateJavascript("try{window.__onViewportChanged&&window.__onViewportChanged();}catch(e){}", null);
            } catch (Exception ignored) {}
        }, 220);
    }

    /* 每次回到前台都通知一次网页（v8.35）。
       为什么必须有：旧代码只在页面加载时跑一次 resyncReminder()，用户从后台切回来
       （进程活着、页面没重载）不会触发 —— 而「App 被系统清过、闹钟已撤销」恰恰是
       在切回来这一下最容易补救的时机。原来这条路是断的，等于少了一半自愈机会。
       首次 onResume 由页面自己的启动流程负责，这里跳过，免得重复设闹钟。 */
    private boolean firstResume = true;

    @Override
    protected void onResume() {
        super.onResume();
        final boolean first = firstResume;
        firstResume = false;
        if (web == null) return;
        /* 日历对账：清掉「闹钟响过但没删掉」「用户已取消」「被清后日历响过」留下的残留。
           放在 UI 线程之外无所谓，它只查我们自己那个专属日历，条数很少。
           顺手 pruneStale：闹钟被系统撤掉的情况在这里才能被发现（否则永远是幽灵记录）。
           **首次启动也跑**：重装后专属日历里会留下上一次装的重复事件（日历数据在系统里、
           不在 App 数据里），只在「切回前台」时清就等于永远不清。 */
        new Thread(() -> {
            try {
                RemindStore.pruneStale(MainActivity.this);
                CalReminder.reconcile(MainActivity.this);
                ensureDailyCalEvent();
            } catch (Exception ignored) {}
        }).start();
        /* JS 回调只给「切回前台」：首次由页面自己的启动流程负责，重复调用会重复设闹钟 */
        if (first) return;
        web.post(() -> {
            try {
                web.evaluateJavascript(
                        "try{window.__onAppResume&&window.__onAppResume();}catch(e){}", null);
            } catch (Exception ignored) {}
        });
    }

    /**
     * 每日兜底的日历事件丢了就补建。
     * 会丢的场合：重装换机、用户在系统日历里手动删掉、写事件时还没给日历权限、
     * 或者 reconcile 误判过一次。补建比「静默失效」强 —— 用户根本不会发现兜底没了。
     */
    private void ensureDailyCalEvent() {
        try {
            final String t = RemindStore.dailyTime(this);
            if (t.isEmpty()) return;                       /* 每日提醒没开 */
            if (!CalReminder.hasPerm(this)) return;
            long old = RemindStore.dailyCalEventId(this);
            if (old > 0 && CalReminder.eventExists(this, old)) return;
            final String ti = "词记 · 今日任务";
            final String tx = "今天的单词任务还没完成，点开继续";
            long at = ReminderUtil.nextOccurrence(t);
            long eid = CalReminder.addDailyEvent(this, at, ti, tx);
            if (eid > 0) RemindStore.setDaily(this, t, ti, tx, eid);
        } catch (Exception ignored) {}
    }

    /** 通知权限申请结果：回调给页面 window.__notifPermResult(granted) */
    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_NOTIF && grantResults != null && grantResults.length > 0) {
            final boolean granted = grantResults[0] == PackageManager.PERMISSION_GRANTED;
            final WebView w = web;
            if (w != null) {
                w.post(() -> {
                    try {
                        w.evaluateJavascript(
                                "try{window.__notifPermResult&&window.__notifPermResult(" + granted + ");}catch(e){}",
                                null);
                    } catch (Exception ignored) {}
                });
            }
        }
        if (requestCode == REQ_CAL) {
            final boolean granted = CalReminder.hasPerm(this);
            /* 刚拿到权限就把待发提醒的日历事件补上：用户是在「提醒已经设好」之后
               才点「去开启」的，不补的话这一条仍然只有闹钟、没有兜底 */
            if (granted) {
                try {
                    JSONArray ones = new JSONObject(RemindStore.all(this)).optJSONArray("ones");
                    long now = System.currentTimeMillis();
                    for (int i = 0; ones != null && i < ones.length(); i++) {
                        JSONObject o = ones.getJSONObject(i);
                        long code = o.optLong("code");
                        long trig = o.optLong("triggerAt", 0);
                        if (trig <= now) continue;                       /* 已过期，不用补 */
                        if (RemindStore.calEventId(this, code) > 0) continue;  /* 已经有了 */
                        String tt = o.optString("title", "词记");
                        String xx = o.optString("text", "");
                        long eid = CalReminder.addEvent(this, code, trig, tt, xx);
                        if (eid > 0) RemindStore.putOneshot(this, code, trig, tt, xx, eid);
                    }
                } catch (Exception ignored) {}
            }
            final WebView w = web;
            if (w != null) {
                w.post(() -> {
                    try {
                        w.evaluateJavascript(
                                "try{window.__calPermResult&&window.__calPermResult(" + granted + ");}catch(e){}",
                                null);
                    } catch (Exception ignored) {}
                });
            }
        }
    }
    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == REQ_SAVE) {
            if (resultCode == RESULT_OK && data != null && data.getData() != null && pendingText != null) {
                Uri uri = data.getData();
                try (OutputStream os = getContentResolver().openOutputStream(uri, "wt")) {
                    os.write(pendingText.getBytes("UTF-8"));
                    final String fn = pendingName;
                    runOnUiThread(() -> Toast.makeText(MainActivity.this,
                            "已保存：" + fn, Toast.LENGTH_LONG).show());
                } catch (Exception e) {
                    runOnUiThread(() -> Toast.makeText(MainActivity.this,
                            "保存失败: " + e.getMessage(), Toast.LENGTH_LONG).show());
                }
            }
            pendingText = null; pendingName = null;
            return;
        }
        if (requestCode == REQ_FILE) {
            if (fileChooserCallback == null) return;
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null) {
                if (data.getData() != null) {
                    results = new Uri[]{data.getData()};
                } else if (data.getClipData() != null) {
                    int n = data.getClipData().getItemCount();
                    results = new Uri[n];
                    for (int i = 0; i < n; i++) {
                        results[i] = data.getClipData().getItemAt(i).getUri();
                    }
                }
            }
            fileChooserCallback.onReceiveValue(results);
            fileChooserCallback = null;
            return;
        }
        super.onActivityResult(requestCode, resultCode, data);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK) {
            final WebView w = web;
            if (w == null) return super.onKeyDown(keyCode, event);
            w.evaluateJavascript("(function(){return window.__onAndroidBack ? String(window.__onAndroidBack()) : 'default';})()", val -> {
                if ("\"handled\"".equals(val) || "handled".equals(val)) return;
                boolean wantExit = "\"exit\"".equals(val) || "exit".equals(val);
                if (!wantExit && w.canGoBack()) {
                    w.goBack();
                    return;
                }
                long now = System.currentTimeMillis();
                if (now - lastBackPressMs < 2000) {
                    finish();
                } else {
                    lastBackPressMs = now;
                    Toast.makeText(MainActivity.this, "再按一次退出词记", Toast.LENGTH_SHORT).show();
                }
            });
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onDestroy() {
        if (ttsBridge != null) ttsBridge.shutdown();
        if (web != null) {
            try {
                if (web.getParent() instanceof ViewGroup) {
                    ((ViewGroup) web.getParent()).removeView(web);
                }
                web.stopLoading();
                web.destroy();
            } catch (Exception ignored) {}
            web = null;
        }
        super.onDestroy();
    }
}
