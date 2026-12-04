# -*- coding: utf-8 -*-
"""打一个「词记调试」包：主程序 + 真机调试台 v3，独立包名 com.wordnote.mobile.debug。

跟 _repack.py 的区别：那个永远塞 `源码/词记主程序.html`；这个塞**注入了调试台的 HTML**，
其余条目原样复制。签正式 keystore（CN=WordNote），跟正式版并存安装互不影响。

v3（2026-12-01）起注入的是 `_dbg_live.js`：不隔离存档、不自己跑流程，
选场景 → 写真实存档 → reload → 用户在真实首页/会话里点。
旧卡片台 `_dbg_lab.js` 留在仓库，不再进包。

用法：
    python 改进/_build_debug_apk.py [底包] [输出]
默认底包 app/build/outputs/apk/dev/release/app-dev-release-unsigned.apk
默认输出 调试版/词记_v9.11-dev-debug_调试台_YYYYMMDD-HHMM.apk
"""
import os, shutil, subprocess, sys, zipfile, datetime

ROOT = r'D:/软件实现/单词记忆软件'
BT = r'D:\AndroidSdk\build-tools\35.0.0'
KS = r'D:/软件实现/单词记忆软件/归档/03_旧资料/旧资料归档/可能有用/10-08_打印修复版_侧边/_tools/wordnote.keystore'
KSPASS = 'wordnote123'
KALIAS = 'wordnote'

SRC_HTML = os.path.join(ROOT, '下方中文释义版/源码/词记主程序.html')
LAB_JS = os.path.join(ROOT, '改进/_dbg_live.js')
SRC_APK = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else os.path.join(
    ROOT, '下方中文释义版/壳工程/app/build/outputs/apk/dev/release/app-dev-release-unsigned.apk')

stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
OUT_APK = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else os.path.join(
    ROOT, '调试版/词记_v9.11-dev-debug_调试台_%s.apk' % stamp)

if not os.path.exists(SRC_APK):
    print('底包不存在：', SRC_APK); sys.exit(1)
if not os.path.exists(KS):
    print('签名库不存在：', KS); sys.exit(1)

# ---- 1. 生成注入 HTML（与 _build_dbg_live_html.py 同一套逻辑） ----
html = open(SRC_HTML, encoding='utf-8').read()
lab = open(LAB_JS, encoding='utf-8').read()
html = html.replace('window.__WN_DEBUG = /*__WN_DEBUG__*/false;',
                    'window.__WN_DEBUG = /*__WN_DEBUG__*/false;\nwindow.__DBG_LIVE = true;')
assert '__DBG_LIVE' in html, '源码结构变了：找不到 __WN_DEBUG 标记'
i = html.rfind('</body>')
assert i > 0, '找不到 </body>'
html = html[:i] + '\n<script>\n' + lab + '\n</script>\n' + html[i:]
body = html.encode('utf-8')
print('注入后 HTML %d 字节（调试台 %d 字节）' % (len(body), len(lab.encode('utf-8'))))

# ---- 2. 换 assets/wordnote.html ----
tmp = os.path.join(os.path.dirname(OUT_APK), '_tmp_dbg.apk')
unsigned = os.path.join(os.path.dirname(OUT_APK), '_tmp_dbg_unsigned.apk')
target = 'assets/wordnote.html'
n_in = 0
with zipfile.ZipFile(SRC_APK) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
    names = [it.filename for it in zin.infolist()]
    assert target in names, '底包里没有 %s，底包不对' % target
    for it in zin.infolist():
        if it.filename == target:
            continue
        zi = zipfile.ZipInfo(it.filename, date_time=it.date_time)
        zi.compress_type = it.compress_type
        zi.external_attr = it.external_attr
        zout.writestr(zi, zin.read(it.filename))
        n_in += 1
    zout.writestr(target, body)
print('复制条目 %d，写入 %s' % (n_in, target))

for f in (unsigned, OUT_APK):
    if os.path.exists(f):
        os.remove(f)

r = subprocess.run([os.path.join(BT, 'zipalign.exe'), '-f', '-p', '4', tmp, unsigned],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('zipalign 失败:', r.stdout, r.stderr); sys.exit(1)

env = dict(os.environ)
env['JAVA_HOME'] = r'C:/Users/mo/jdk17/jdk-17.0.14+7'
env['PATH'] = env['JAVA_HOME'] + '/bin;' + env.get('PATH', '')
r = subprocess.run([os.path.join(BT, 'apksigner.bat'), 'sign',
                    '--ks', KS, '--ks-pass', 'pass:' + KSPASS, '--key-pass', 'pass:' + KSPASS,
                    '--ks-key-alias', KALIAS, '--out', OUT_APK, unsigned],
                   capture_output=True, text=True, env=env)
if r.returncode != 0:
    print('apksigner 失败:', r.stdout, r.stderr); sys.exit(1)

os.remove(tmp)
os.remove(unsigned)
print('已生成:', OUT_APK, os.path.getsize(OUT_APK), '字节')
