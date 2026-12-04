package com.wordnote.mobile;

import android.app.admin.DeviceAdminReceiver;
import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.util.Log;

/**
 * v8.43：**只做善后，不做保护。**
 *
 * ── 为什么留这个类 ───────────────────────────────────────────────────
 * v8.42 曾用「设备所有者 + DISALLOW_APPS_CONTROL」拦住强行停止，让清后台撤不掉闹钟。
 * 那条路技术上成立，但代价是**整台手机不能再卸载/强停/清数据任何应用** ——
 * 为了一个学习提醒付这个代价不合理，用户已明确否决，能力整体拆除：
 * applyBlock / clearBlock / blocked / stateJson 全部删除，永不调用 addUserRestriction。
 *
 * 之所以还留着这个 receiver 声明，只有一个用途：**善后**。
 * 万一有人已经在电脑上把词记设成过设备所有者，那条禁令会一直钉在系统里；
 * 一旦本类消失，这个身份就再没有组件能撤销，手机从此卸不掉任何应用。
 * 所以每次启动都检查一次：发现自己还是 device owner，立刻自退，把人恢复成自由身。
 *
 * 正常情况下它什么都不做 —— 不申请、不激活、不出现在系统「设备管理员」列表里。
 */
public class WordNoteDeviceAdmin extends DeviceAdminReceiver {

    private static final String TAG = "WordNoteAdmin";

    private static ComponentName comp(Context c) {
        return new ComponentName(c.getApplicationContext(), WordNoteDeviceAdmin.class);
    }

    private static DevicePolicyManager dpm(Context c) {
        return (DevicePolicyManager) c.getApplicationContext()
                .getSystemService(Context.DEVICE_POLICY_SERVICE);
    }

    /**
     * 善后：如果自己还残留着「设备所有者」身份，主动放弃并把限制清干净。
     * 每次冷启动调用一次，幂等 —— 没残留时一次系统查询就返回。
     *
     * @return 是否真的做了清理
     */
    public static boolean autoRelease(Context c) {
        try {
            DevicePolicyManager d = dpm(c);
            if (d == null) return false;
            if (!d.isDeviceOwnerApp(c.getPackageName())) return false;

            Log.i(TAG, "检测到残留的设备所有者身份，自动放弃");
            /* 顺序不能反：先清限制，再退 owner。反了会因为失去权限而清不掉。 */
            try {
                d.clearUserRestriction(comp(c), "no_control_apps");
            } catch (Throwable ignored) {}
            try {
                d.clearDeviceOwnerApp(c.getPackageName());
            } catch (Throwable e) {
                Log.w(TAG, "clearDeviceOwnerApp: " + e);
            }
            try {
                if (d.isAdminActive(comp(c))) d.removeActiveAdmin(comp(c));
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable e) {
            Log.w(TAG, "autoRelease: " + e);
            return false;
        }
    }

    /* 系统回调留着，只为排查时能在 logcat 里看到痕迹 */
    @Override
    public void onEnabled(Context context, android.content.Intent intent) {
        Log.i(TAG, "device admin enabled（不应发生，v8.43 已拆除该功能）");
    }

    @Override
    public void onDisabled(Context context, android.content.Intent intent) {
        Log.i(TAG, "device admin disabled");
    }
}
