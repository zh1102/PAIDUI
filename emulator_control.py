"""Local Android emulator and Dianping H5 location adapter."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import threading
import time
import urllib.request

from cdp import DevToolsSocket

ROOT = Path(__file__).resolve().parent
OLD_WORK = Path('/Users/work/Documents/Codex/2026-11-30/new-chat-2/work')


def sdk_paths():
    if sys.platform == 'win32':
        candidates = [os.environ.get('ANDROID_HOME'), os.environ.get('ANDROID_SDK_ROOT'),
                      str(ROOT / 'runtime/windows/android-sdk'),
                      str(Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'Android/Sdk')]
        suffix = '.exe'
    else:
        candidates = [os.environ.get('ANDROID_HOME'), os.environ.get('ANDROID_SDK_ROOT'),
                      str(Path.home() / 'Library/Android/sdk'), str(OLD_WORK / 'android-sdk')]
        suffix = ''
    for item in candidates:
        if not item:
            continue
        base = Path(item)
        adb = base / ('platform-tools/adb' + suffix)
        emulator = base / ('emulator/emulator' + suffix)
        if adb.exists() and emulator.exists():
            return adb, emulator
    raise FileNotFoundError('没有找到 Android SDK；请先运行 Windows 一键配置，或设置 ANDROID_HOME')


def avd_environment():
    env = os.environ.copy()
    if sys.platform == 'win32':
        home = ROOT / 'runtime/windows/android-user'
        avd = ROOT / 'runtime/windows/android-avd'
        home.mkdir(parents=True, exist_ok=True)
        avd.mkdir(parents=True, exist_ok=True)
        env['ANDROID_USER_HOME'] = str(home)
        env['ANDROID_AVD_HOME'] = str(avd)
        return env
    old_home = OLD_WORK / 'android-user'
    old_avd = OLD_WORK / 'android-avd'
    if old_home.exists() and old_avd.exists():
        env['ANDROID_USER_HOME'] = str(old_home)
        env['ANDROID_AVD_HOME'] = str(old_avd)
    return env


def find_target_emulator(adb, avd):
    """识别已连接的目标 AVD；设备状态异常时不盲目启动重复实例。"""
    result = subprocess.run([str(adb), 'devices'], capture_output=True, text=True, timeout=10, check=True)
    matches, pending = [], False
    for line in result.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 2 or not parts[0].startswith('emulator-'):
            continue
        serial, state = parts[:2]
        if state != 'device':
            pending = True
            continue
        # 向指定模拟器查询 AVD 名称，不把其他模拟器或实体手机当作目标。
        info = subprocess.run([str(adb), '-s', serial, 'emu', 'avd', 'name'],
                              capture_output=True, text=True, timeout=10)
        if info.returncode == 0 and any(row.strip() == avd for row in info.stdout.splitlines()):
            matches.append(serial)
    if len(matches) > 1:
        raise RuntimeError('发现多个同名模拟器，请只保留一个后重试')
    return (matches[0] if matches else None), pending


def run_adb_retry(args, attempts=4, delay=1.5, timeout=10):
    """重试短暂性 ADB/模拟器控制台错误，避免刚开机时偶发失败。"""
    last = None
    for idx in range(attempts):
        last = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        if last.returncode == 0:
            return last
        if idx + 1 < attempts:
            time.sleep(delay)
    details = (last.stderr or last.stdout or '').strip() if last else ''
    raise RuntimeError(f'执行 ADB 命令失败：{details[:300] or "无详细错误"}')


def wait_android_ready(adb, serial, stop, set_status):
    """等待 Android 系统完全启动（sys.boot_completed=1 且包管理器可用），避免过早拉起 Chrome 报错。"""
    set_status(phase='starting', message='模拟器已启动，正在等待 Android 系统就绪…')
    for _ in range(60):
        boot = subprocess.run([str(adb), '-s', serial, 'shell', 'getprop', 'sys.boot_completed'],
                              capture_output=True, text=True, timeout=10)
        if boot.returncode == 0 and boot.stdout.strip() == '1':
            pm = subprocess.run([str(adb), '-s', serial, 'shell', 'pm', 'path', 'com.android.chrome'],
                                capture_output=True, text=True, timeout=10)
            if pm.returncode == 0 and 'package:' in pm.stdout:
                return True
        if stop.wait(2):
            return False
    raise RuntimeError('模拟器系统启动超时，请在模拟器桌面就绪后重试')


def bridge_script(lat: float, lon: float):
    # Only the queue page's KNB.getLocation bridge is adapted. Other APIs stay intact.
    return """(()=>{let bridge;Object.defineProperty(window,'KNB',{configurable:true,
      enumerable:true,get(){return bridge},set(value){bridge=value;
      if(value&&typeof value==='object'){value.getLocation=function(options){
      if(options&&typeof options.success==='function')
      options.success({lat:%s,lng:%s});};window.__queueGeoShim=true;}}});})();""" % (lat, lon)


class EmulatorController:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.worker = None
        self.status = {'phase': 'idle', 'message': '等待启动模拟器', 'attached': False}
        self.config = None

    def get_status(self):
        with self.lock:
            return dict(self.status)

    def _set(self, **values):
        with self.lock:
            self.status.update(values)

    def start(self, config):
        self.stop_event.set()
        if self.worker and self.worker.is_alive():
            self.worker.join(timeout=2)
        self.stop_event = threading.Event()
        self.config = config
        self._set(phase='starting', message='正在启动并连接模拟器…', attached=False)
        self.worker = threading.Thread(target=self._run, args=(config, self.stop_event), daemon=True)
        self.worker.start()

    def stop(self):
        self.stop_event.set()
        self._set(phase='idle', message='定位适配已停止；模拟器保持打开', attached=False)

    def _run(self, config, stop):
        try:
            adb, emulator = sdk_paths()
            env = avd_environment()
            # 先确定要使用的 AVD，再按真实设备编号连接，不能假设端口固定为 5554。
            avds = subprocess.run([str(emulator), '-list-avds'], env=env,
                                  capture_output=True, text=True, timeout=10, check=True).stdout.splitlines()
            avd = 'queue-xiaoshan' if 'queue-xiaoshan' in avds else next((x for x in avds if x.strip()), None)
            if not avd:
                raise RuntimeError('没有可用的 Android 模拟器，请先在 Android Studio 创建 AVD')
            serial, pending = find_target_emulator(adb, avd)
            if not serial:
                proc = None
                if pending:
                    self._set(phase='starting', message='发现模拟器正在开机，等待设备上线…')
                else:
                    launch_options = ({'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP}
                                      if sys.platform == 'win32' else {'start_new_session': True})
                    proc = subprocess.Popen([str(emulator), '-avd', avd], env=env,
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                            **launch_options)
                for _ in range(90):
                    if stop.wait(2):
                        return
                    if proc is not None and proc.poll() is not None:
                        raise RuntimeError(f'模拟器启动后意外退出（退出码 {proc.returncode}），请检查虚拟化或硬件加速设置')
                    serial, pending = find_target_emulator(adb, avd)
                    if serial:
                        break
                else:
                    if pending:
                        raise RuntimeError('模拟器一直处于离线或未授权状态，请检查模拟器窗口与 ADB 授权后重试')
                    raise RuntimeError('模拟器启动超时，请检查模拟器窗口和 ADB 授权')
            if not wait_android_ready(adb, serial, stop, self._set):
                return
            # Android emulator geo fix expects longitude then latitude in WGS84.
            run_adb_retry([str(adb), '-s', serial, 'emu', 'geo', 'fix',
                           str(config['wgs_lon']), str(config['wgs_lat'])])
            run_adb_retry([str(adb), '-s', serial, 'forward', 'tcp:9222',
                           'localabstract:chrome_devtools_remote'])
            self._set(phase='connecting', message='正在打开排队网页…')
            # Starting Chrome with the parsed URL is equivalent to opening it by hand.
            # adb shell concatenates its arguments for a remote shell. Quote URLs so
            # query-string ampersands are not interpreted as shell operators.
            open_command = ('am start -a android.intent.action.VIEW -d '
                            + shlex.quote(config['url']) + ' com.android.chrome')
            # 刚开机时 ActivityManager 可能仍在预热，短暂重试避免首次点击报错。
            result = None
            for idx in range(5):
                result = subprocess.run([str(adb), '-s', serial, 'shell', open_command],
                                        capture_output=True, text=True, timeout=15)
                combined = (result.stderr or '') + (result.stdout or '')
                if result.returncode == 0 and 'Error:' not in combined and "Can't find service" not in combined:
                    break
                # 只重试系统服务尚未就绪的明确错误，避免其他错误重复打开页面。
                if "Can't find service" not in combined:
                    break
                if idx + 1 < 5 and not stop.wait(2):
                    continue
                if stop.is_set():
                    return
            # 即使退出码为零，系统服务不可用仍然属于失败。
            if result.returncode or 'Error:' in combined or "Can't find service" in combined:
                details = (result.stderr or result.stdout or '').strip()
                details = details.replace(config['url'], '[排队网址]')
                raise RuntimeError(f'打开模拟器 Chrome 失败（代码 {result.returncode}）：{details[:500] or "无详细错误"}')
            tabs = {}
            opened_at = time.monotonic()
            local_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            disconnect_checks = 0
            while not stop.wait(2):
                # 使用已选设备编号检测连接；连续失败才判定断开，避免短暂抖动误报。
                try:
                    state = subprocess.run([str(adb), '-s', serial, 'get-state'],
                                           capture_output=True, text=True, timeout=5)
                    online = state.returncode == 0 and state.stdout.strip() == 'device'
                except (OSError, subprocess.TimeoutExpired):
                    online = False
                disconnect_checks = 0 if online else disconnect_checks + 1
                if stop.is_set():
                    break
                if disconnect_checks >= 3:
                    # 清理调试连接后恢复可重试状态，不关闭网站服务或其他设备。
                    for ws in tabs.values():
                        ws.close()
                    self._set(phase='error', message='模拟器已断开，请点击“打开排队网页”重新启动。', attached=False)
                    return
                try:
                    with local_opener.open('http://127.0.0.1:9222/json', timeout=3) as response:
                        pages = json.load(response)
                except (OSError, ValueError):
                    self._set(phase='connecting', message='等待 Chrome 排队页启动…', attached=False)
                    continue
                # 登录页与排队页可能在同一标签中相互跳转；只在标签真正关闭时移除，
                # 避免返回排队页后重复注入并重新加载，打断短信验证码输入。
                live_ids = {page.get('id') for page in pages if page.get('id')}
                for page in pages:
                    url = page.get('url', '')
                    if not url.startswith('https://dp.dianping.com/queue-take-order/queue/web/'):
                        continue
                    tab_id = page.get('id')
                    if not tab_id:
                        continue
                    if tab_id in tabs:
                        continue
                    try:
                        ws = DevToolsSocket(page['webSocketDebuggerUrl'], timeout=5)
                        ws.command('Page.enable')
                        ws.command('Page.addScriptToEvaluateOnNewDocument',
                                   {'source': bridge_script(config['bridge_lat'], config['bridge_lon'])})
                        # Reload only the queue entry page, never an active ticket page.
                        if '/index.html' in url:
                            ws.command('Page.navigate', {'url': url})
                        tabs[tab_id] = ws
                        self._set(phase='ready', message='模拟器已连接。请在模拟器网页中确认取号。', attached=True)
                    except (OSError, KeyError, RuntimeError):
                        continue
                for tab_id in list(tabs):
                    if tab_id not in live_ids:
                        tabs[tab_id].close()
                        del tabs[tab_id]
                if not tabs and time.monotonic() - opened_at > 12:
                    self._set(phase='connecting', message='等待排队网页加载；若需要登录，请在模拟器中完成。', attached=False)
            for ws in tabs.values():
                ws.close()
        except Exception as exc:
            self._set(phase='error', message=str(exc), attached=False)


controller = EmulatorController()
