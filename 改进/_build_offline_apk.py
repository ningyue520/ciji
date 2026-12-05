# -*- coding: utf-8 -*-
"""词记 v10.0 全离线完整版一键打包脚本。

流程：
1. 调用 _sync_assets.py 同步 源码/ 下最新 HTML（强制正式版 __WN_DEBUG = false）、
   9 个词库/拓展 JS 与 2 个首页装饰 webp 到壳工程 main/assets（及存在的 prod/assets）。
2. 调用本机 Gradle 9.5.0（--no-daemon）编译壳工程 assembleProdRelease，
   产出不含 2.2 万零散 mp3 的轻量 app-prod-release-unsigned.apk。
3. 流式 zip-to-zip 合并：
   - 保留新版 APK 的 dex/清单/资源/图标/网页/词库 JS/webp，剔除旧 META-INF 签名残留；
   - 从基线完整包（最新版/ciji-v9.10-20261130-0018.apk）将全部离线音频
     assets/audio_us/*.mp3（及其他配置前缀）以 ZIP_STORED（不压缩）原样写入新 APK，
     保证 Android AssetManager.openFd() 零报错且不落盘解压 2.2 万零散文件。
4. 调用 Build-Tools zipalign.exe -f -p 4 对齐，并用 ciji_release.keystore 经 apksigner.bat 签名，
   输出 D:\\Codexapp\\ciji\\最新版\\词记_v10.0_完整离线版.apk。
5. 自动执行 apksigner.bat verify --verbose 与包内结构/音频压缩方式自检，输出体积、MD5、SHA256。

用法：
    python 改进/_build_offline_apk.py
    python 改进/_build_offline_apk.py --skip-gradle   # 复用已编好的 unsigned APK 仅重合并签名
"""
import argparse
import glob
import hashlib
import os
import subprocess
import sys
import time
import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import _sync_assets  # noqa: E402

ROOT = os.path.dirname(SCRIPT_DIR)
SRC_DIR = os.path.join(ROOT, '下方中文释义版', '源码')
SHELL_DIR = os.path.join(ROOT, '下方中文释义版', '壳工程')
LATEST_DIR = os.path.join(ROOT, '最新版')

DEFAULT_BASELINE_APK = os.path.join(LATEST_DIR, 'ciji-v9.10-20261130-0018.apk')
BASELINE_MD5_EXPECTED = 'e9ecccbab85e259bf55498641c17ea87'
DEFAULT_KEYSTORE = os.path.join(LATEST_DIR, 'ciji_release.keystore')
DEFAULT_OUT_APK = os.path.join(LATEST_DIR, '词记_v10.1_完整离线版.apk')
DEFAULT_OUT_UNSIGNED_APK = os.path.join(LATEST_DIR, '词记_v10.1_完整离线版_unsigned.apk')

KS_ALIAS = os.environ.get('WN_KS_ALIAS', 'wordnote_release')
KS_PASS = os.environ.get('WN_KS_PASS', '')
KEY_PASS = os.environ.get('WN_KEY_PASS', KS_PASS)

DEFAULT_JAVA_HOME = os.environ.get('JAVA_HOME', r'C:\Program Files\Microsoft\jdk-21.0.12.101-hotspot')
DEFAULT_GRADLE_BAT = os.environ.get('WN_GRADLE_BAT', '')
DEFAULT_SDK_DIR = os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT') or ''

# 需要从基线 APK 迁移到新包的离线音频前缀（全部强制 ZIP_STORED）
OFFLINE_ASSET_PREFIXES = ('assets/audio_us/',)


def find_java_home() -> str:
    if os.path.isdir(DEFAULT_JAVA_HOME):
        return DEFAULT_JAVA_HOME
    env_home = os.environ.get('JAVA_HOME', '')
    if env_home and os.path.isdir(env_home):
        return env_home
    raise FileNotFoundError('未找到 JDK 21，请检查 JAVA_HOME 或 %s' % DEFAULT_JAVA_HOME)


def find_gradle_bat() -> str:
    if os.path.isfile(DEFAULT_GRADLE_BAT):
        return DEFAULT_GRADLE_BAT
    user_home = os.path.expanduser('~')
    pattern = os.path.join(user_home, '.gradle', 'wrapper', 'dists', 'gradle-9.*', '*', 'gradle-*', 'bin', 'gradle.bat')
    matches = sorted(glob.glob(pattern), reverse=True)
    if matches:
        return matches[0]
    raise FileNotFoundError('未找到 Gradle 9.x 可执行文件: %s' % DEFAULT_GRADLE_BAT)


def find_sdk_dir() -> str:
    lp = os.path.join(SHELL_DIR, 'local.properties')
    if os.path.isfile(lp):
        with open(lp, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('sdk.dir='):
                    val = line.split('=', 1)[1].strip()
                    val = val.replace(r'\:', ':').replace('\\\\', '\\')
                    if os.path.isdir(val):
                        return val
    if os.path.isdir(DEFAULT_SDK_DIR):
        return DEFAULT_SDK_DIR
    env_sdk = os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT') or ''
    if env_sdk and os.path.isdir(env_sdk):
        return env_sdk
    raise FileNotFoundError('未找到 Android SDK 目录')


def find_build_tools(sdk_dir: str) -> str:
    preferred = os.path.join(sdk_dir, 'build-tools', '36.0.0')
    if os.path.isfile(os.path.join(preferred, 'zipalign.exe')) and os.path.isfile(
        os.path.join(preferred, 'apksigner.bat')
    ):
        return preferred
    bt_root = os.path.join(sdk_dir, 'build-tools')
    if os.path.isdir(bt_root):
        for name in sorted(os.listdir(bt_root), reverse=True):
            cand = os.path.join(bt_root, name)
            if os.path.isfile(os.path.join(cand, 'zipalign.exe')) and os.path.isfile(
                os.path.join(cand, 'apksigner.bat')
            ):
                return cand
    raise FileNotFoundError('未在 %s 下找到包含 zipalign.exe / apksigner.bat 的 build-tools' % bt_root)


def file_hashes(path: str):
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            md5.update(chunk)
            sha256.update(chunk)
    return md5.hexdigest(), sha256.hexdigest()


def is_signature_entry(name: str) -> bool:
    if not name.startswith('META-INF/'):
        return False
    upper = name.upper()
    if upper == 'META-INF/MANIFEST.MF':
        return True
    base = upper[len('META-INF/'):]
    if '/' in base:
        return False
    return base.endswith(('.SF', '.RSA', '.DSA', '.EC')) or base.startswith('SIG-')


def run_cmd(cmd, cwd=None, env=None, label='命令'):
    safe_cmd = [('pass:***' if isinstance(c, str) and c.startswith('pass:') else c) for c in cmd]
    print('  $ %s' % ' '.join(safe_cmd))
    r = subprocess.run(cmd, cwd=cwd, env=env)
    if r.returncode != 0:
        raise RuntimeError('%s 执行失败（exit=%d）' % (label, r.returncode))


def build_base_apk(java_home: str, gradle_bat: str) -> str:
    env = os.environ.copy()
    env['JAVA_HOME'] = java_home
    env['PATH'] = os.path.join(java_home, 'bin') + os.pathsep + env.get('PATH', '')
    run_cmd([gradle_bat, 'assembleProdRelease', '--no-daemon'], cwd=SHELL_DIR, env=env, label='Gradle assembleProdRelease')

    release_dir = os.path.join(SHELL_DIR, 'app', 'build', 'outputs', 'apk', 'prod', 'release')
    candidates = [
        os.path.join(release_dir, 'app-prod-release-unsigned.apk'),
        os.path.join(release_dir, 'app-prod-release.apk'),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    raise FileNotFoundError('Gradle 构建完成但未找到 release APK，检查目录: %s' % release_dir)


def merge_apks_streaming(base_apk: str, baseline_apk: str, merged_tmp: str, main_assets_dir: str):
    """流式 zip-to-zip 合并：
    - 写入新版壳 APK 的全部非签名条目（同时核验并强制覆盖 main/assets 的 HTML/JS/webp 防止 Gradle 缓存旧资产）；
    - 从基线 APK 流式复制所有离线音频条目，严格使用 ZIP_STORED（不压缩）。
    """
    # 明确需要以最新磁盘文件为准的资产集合（防止 AGP 缓存偶发旧文件）
    fresh_assets = {}
    html_path = os.path.join(main_assets_dir, 'wordnote.html')
    fresh_assets['assets/wordnote.html'] = (html_path, zipfile.ZIP_DEFLATED)
    for n in _sync_assets.JS_NAMES:
        fresh_assets['assets/' + n] = (os.path.join(main_assets_dir, n), zipfile.ZIP_DEFLATED)
    for n in _sync_assets.IMG_NAMES:
        # webp 与 app/build.gradle 中 noCompress += ['mp3', 'webp'] 保持一致，用 ZIP_STORED
        fresh_assets['assets/' + n] = (os.path.join(main_assets_dir, n), zipfile.ZIP_STORED)

    written = set()
    base_count = 0
    fresh_count = 0
    audio_count = 0
    audio_bytes = 0
    skipped_sig = 0

    with zipfile.ZipFile(base_apk, 'r') as z_base, \
            zipfile.ZipFile(baseline_apk, 'r') as z_audio, \
            zipfile.ZipFile(merged_tmp, 'w', compression=zipfile.ZIP_DEFLATED, allowZip64=True) as z_out:

        # 1. 复制新版壳 APK 条目（剔除旧签名；fresh_assets 统一在后面从最新磁盘写入）
        for it in z_base.infolist():
            name = it.filename
            if is_signature_entry(name):
                skipped_sig += 1
                continue
            if name in fresh_assets:
                continue
            if name in written:
                continue
            data = z_base.read(name)
            zi = zipfile.ZipInfo(name, date_time=it.date_time)
            zi.compress_type = it.compress_type
            zi.external_attr = it.external_attr
            zi.create_system = it.create_system
            z_out.writestr(zi, data, compress_type=it.compress_type)
            written.add(name)
            base_count += 1

        # 2. 写入最新同步的 HTML / 9 个 JS / 2 个 webp
        for asset_name, (disk_path, ctype) in fresh_assets.items():
            if not os.path.isfile(disk_path):
                raise FileNotFoundError('缺失必要资产文件: %s' % disk_path)
            with open(disk_path, 'rb') as f:
                raw = f.read()
            st = os.stat(disk_path)
            tm = time.localtime(st.st_mtime)
            zi = zipfile.ZipInfo(asset_name, date_time=(max(tm.tm_year, 1980), tm.tm_mon, tm.tm_mday, tm.tm_hour, tm.tm_min, tm.tm_sec))
            zi.compress_type = ctype
            zi.external_attr = 0o644 << 16
            z_out.writestr(zi, raw, compress_type=ctype)
            written.add(asset_name)
            fresh_count += 1

        # 3. 流式 zip-to-zip 复制基线 APK 离线音频（强制 ZIP_STORED）
        for it in z_audio.infolist():
            name = it.filename
            if it.is_dir():
                continue
            if not name.startswith(OFFLINE_ASSET_PREFIXES):
                continue
            if name in written:
                continue
            raw = z_audio.read(name)
            zi = zipfile.ZipInfo(name, date_time=it.date_time)
            zi.compress_type = zipfile.ZIP_STORED
            zi.external_attr = it.external_attr or (0o644 << 16)
            z_out.writestr(zi, raw, compress_type=zipfile.ZIP_STORED)
            written.add(name)
            audio_count += 1
            audio_bytes += len(raw)

    print('  ✓ 壳条目=%d，最新网页/词库/贴图=%d，离线音频=%d（%.2f MB，100%% ZIP_STORED），剔除旧签名=%d' % (
        base_count, fresh_count, audio_count, audio_bytes / (1024 * 1024), skipped_sig))
    if audio_count == 0:
        raise RuntimeError('未能从基线 APK 读取到任何离线音频条目，请检查基线包: %s' % baseline_apk)
    return audio_count


def verify_output_apk(out_apk: str, baseline_apk: str, build_tools: str, java_home: str, unsigned: bool = False):
    env = os.environ.copy()
    env['JAVA_HOME'] = java_home
    env['PATH'] = os.path.join(java_home, 'bin') + os.pathsep + env.get('PATH', '')

    apksigner = os.path.join(build_tools, 'apksigner.bat')
    zipalign = os.path.join(build_tools, 'zipalign.exe')

    print('\n[5/5] 校验对齐、%s与包内资产...' % ('未签名洁净度' if unsigned else '签名'))
    run_cmd([zipalign, '-c', '-p', '4', out_apk], env=env, label='zipalign 校验')
    if not unsigned:
        run_cmd([apksigner, 'verify', '--verbose', out_apk], env=env, label='apksigner verify')
    else:
        print('  ✓ --unsigned 模式：跳过 apksigner verify（交付未签名完整包）')

    with zipfile.ZipFile(baseline_apk, 'r') as zb:
        base_audio = sorted(
            it.filename for it in zb.infolist()
            if not it.is_dir() and it.filename.startswith('assets/audio_us/') and it.filename.endswith('.mp3')
        )

    with zipfile.ZipFile(out_apk, 'r') as zo:
        infos = {it.filename: it for it in zo.infolist()}
        if unsigned:
            sig_left = [k for k in infos if is_signature_entry(k)]
            if sig_left:
                raise RuntimeError('未签名包内发现残留签名条目: %s' % sig_left[:5])
        if 'assets/wordnote.html' not in infos:
            raise RuntimeError('APK 缺失 assets/wordnote.html')
        html = zo.read('assets/wordnote.html').decode('utf-8')
        if 'window.__WN_DEBUG = false;' not in html and '__WN_DEBUG=false' not in html.replace(' ', ''):
            raise RuntimeError('assets/wordnote.html 未关闭 __WN_DEBUG')

        for n in _sync_assets.JS_NAMES + _sync_assets.IMG_NAMES:
            key = 'assets/' + n
            if key not in infos:
                raise RuntimeError('APK 缺失 %s' % key)

        out_audio = [
            it for it in zo.infolist()
            if not it.is_dir() and it.filename.startswith('assets/audio_us/') and it.filename.endswith('.mp3')
        ]
        non_stored = [it.filename for it in out_audio if it.compress_type != zipfile.ZIP_STORED]
        if non_stored:
            raise RuntimeError('发现 %d 个非 ZIP_STORED 压缩的 mp3（首个：%s）' % (len(non_stored), non_stored[0]))
        if len(out_audio) != len(base_audio):
            raise RuntimeError('离线音频数量不匹配：新包 %d != 基线 %d' % (len(out_audio), len(base_audio)))

    size = os.path.getsize(out_apk)
    md5, sha256 = file_hashes(out_apk)
    print('\n==================== 打包完成 ====================')
    print('输出文件 : %s' % out_apk)
    print('文件体积 : %d 字节 (%.2f MB)' % (size, size / (1024 * 1024)))
    print('MD5      : %s' % md5)
    print('SHA256   : %s' % sha256)
    print('离线音频 : %d 个 assets/audio_us/*.mp3 (100%% ZIP_STORED)' % len(out_audio))
    print('==================================================')
    return {
        'path': out_apk,
        'size': size,
        'md5': md5,
        'sha256': sha256,
        'audio_count': len(out_audio),
    }


def main(argv=None):
    t0 = time.time()
    parser = argparse.ArgumentParser(description='词记 v10.0 全离线完整版一键打包脚本')
    parser.add_argument('--baseline', default=DEFAULT_BASELINE_APK, help='基线离线音频源 APK 路径')
    parser.add_argument('--keystore', default=DEFAULT_KEYSTORE, help='正式发布签名库路径')
    parser.add_argument('--out', default=None, help='最终输出 APK 路径')
    parser.add_argument('--unsigned', action='store_true', help='仅输出 4 字节对齐的未签名 APK（不调用 apksigner sign）')
    parser.add_argument('--skip-gradle', action='store_true', help='跳过 Gradle 构建，直接复用现有 unsigned APK')
    parser.add_argument('--skip-baseline-md5', action='store_true', help='跳过基线 APK 的 MD5 核验')
    args = parser.parse_args(argv)
    if args.out is None:
        args.out = DEFAULT_OUT_UNSIGNED_APK if args.unsigned else DEFAULT_OUT_APK

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    if not os.path.isfile(args.baseline):
        print('✗ 找不到基线完整 APK: %s' % args.baseline)
        return 1
    if not args.unsigned:
        if not os.path.isfile(args.keystore):
            print('✗ 找不到签名库: %s' % args.keystore)
            return 1
        if not KS_PASS:
            print('✗ 请先通过环境变量 WN_KS_PASS 提供签名库密码')
            return 1

    if not args.skip_baseline_md5 and os.path.abspath(args.baseline) == os.path.abspath(DEFAULT_BASELINE_APK):
        print('[0/5] 校验基线 APK 完整性...')
        b_md5, _ = file_hashes(args.baseline)
        if b_md5.lower() != BASELINE_MD5_EXPECTED.lower():
            print('✗ 基线 APK MD5 不匹配！期望=%s 实际=%s（请先完成断点续传）' % (BASELINE_MD5_EXPECTED, b_md5))
            return 1
        print('  ✓ 基线 APK MD5 校验通过: %s' % b_md5)

    java_home = find_java_home()
    gradle_bat = find_gradle_bat()
    sdk_dir = find_sdk_dir()
    build_tools = find_build_tools(sdk_dir)

    print('\n[1/5] 同步最新源码、词库与装饰贴图...')
    rc = _sync_assets.sync_assets(mode='prod', strict=True)
    if rc != 0:
        return rc

    print('\n[2/5] 编译 Android 壳工程 (assembleProdRelease)...')
    if args.skip_gradle:
        release_dir = os.path.join(SHELL_DIR, 'app', 'build', 'outputs', 'apk', 'prod', 'release')
        base_apk = os.path.join(release_dir, 'app-prod-release-unsigned.apk')
        if not os.path.isfile(base_apk):
            base_apk = os.path.join(release_dir, 'app-prod-release.apk')
        if not os.path.isfile(base_apk):
            print('✗ --skip-gradle 模式下找不到已编译的 release APK: %s' % release_dir)
            return 1
        print('  · 复用现有基础 APK: %s' % base_apk)
    else:
        base_apk = build_base_apk(java_home, gradle_bat)
        print('  ✓ 基础 APK 已生成: %s (%d 字节)' % (base_apk, os.path.getsize(base_apk)))

    out_dir = os.path.dirname(os.path.abspath(args.out))
    merged_tmp = os.path.join(out_dir, '_tmp_v10_merged.apk')
    aligned_tmp = os.path.join(out_dir, '_tmp_v10_aligned.apk')
    main_assets_dir = os.path.join(SHELL_DIR, 'app', 'src', 'main', 'assets')

    try:
        print('\n[3/5] 流式 zip-to-zip 注入离线音频包...')
        merge_apks_streaming(base_apk, args.baseline, merged_tmp, main_assets_dir)

        print('\n[4/5] zipalign 4 字节对齐' + ('（--unsigned 跳过签名）...' if args.unsigned else '与 apksigner 正式签名...'))
        env = os.environ.copy()
        env['JAVA_HOME'] = java_home
        env['PATH'] = os.path.join(java_home, 'bin') + os.pathsep + env.get('PATH', '')

        zipalign = os.path.join(build_tools, 'zipalign.exe')
        apksigner = os.path.join(build_tools, 'apksigner.bat')

        if args.unsigned:
            if os.path.exists(args.out):
                os.remove(args.out)
            run_cmd([zipalign, '-f', '-p', '4', merged_tmp, args.out], env=env, label='zipalign')
        else:
            run_cmd([zipalign, '-f', '-p', '4', merged_tmp, aligned_tmp], env=env, label='zipalign')
            if os.path.exists(args.out):
                os.remove(args.out)
            run_cmd([
                apksigner, 'sign',
                '--ks', args.keystore,
                '--ks-pass', 'pass:' + KS_PASS,
                '--key-pass', 'pass:' + KEY_PASS,
                '--ks-key-alias', KS_ALIAS,
                '--v4-signing-enabled', 'false',
                '--out', args.out,
                aligned_tmp,
            ], env=env, label='apksigner sign')

        verify_output_apk(args.out, args.baseline, build_tools, java_home, unsigned=args.unsigned)
        print('总耗时: %.1f 秒' % (time.time() - t0))
        return 0
    finally:
        for p in (merged_tmp, aligned_tmp, args.out + '.idsig'):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass


if __name__ == '__main__':
    sys.exit(main())
