# -*- coding: utf-8 -*-
"""一体化验收：adb forward + CDP 探测/截图/操作。
用法： python _mumu_shot.py <输出png> [js表达式] [表达式2] ...
每条命令自己重建 forward（adb daemon 会在 Bash 之间重启）。
"""
import os, subprocess, sys, time

ADB = r"D:/AndroidSdk/platform-tools/adb.exe"
PORT = 16417
FW = 9222
# 默认验正式版（设备上一直跑的是 com.wordnote.mobile）；调试版用 WN_PKG=com.wordnote.mobile.debug
PKG = os.environ.get("WN_PKG", "com.wordnote.mobile")

def adb(*args, timeout=30):
    return subprocess.run([ADB, "-s", f"127.0.0.1:{PORT}"] + list(args),
                          capture_output=True, text=True, timeout=timeout,
                          env={**os.environ, "MSYS_NO_PATHCONV": "1"}).stdout

def main():
    subprocess.run([ADB, "connect", f"127.0.0.1:{PORT}"], capture_output=True)
    pid = adb("shell", "pidof", PKG).strip().split()[0]
    adb("forward", f"tcp:{FW}", f"localabstract:webview_devtools_remote_{pid}")
    time.sleep(1)

    sys.path.insert(0, r"C:/Users/mo/AppData/Local/Temp")
    from cdp2 import C
    c = C()
    out = []
    for expr in sys.argv[2:]:
        if expr.startswith("--"):
            continue
        v = c.eval(expr)
        out.append(str(v)[:500])
    if len(sys.argv) > 1 and sys.argv[1] != "-":
        if "--full" in sys.argv:
            r = c.cmd("Page.captureScreenshot", format="png",
                      captureBeyondViewport=True)
            import base64
            open(sys.argv[1], "wb").write(base64.b64decode(r["result"]["data"]))
            out.append("fullshot:" + sys.argv[1])
        else:
            c.shot(sys.argv[1])
            out.append("shot:" + sys.argv[1])
    c.close()
    print("\n".join(out))

if __name__ == "__main__":
    main()
