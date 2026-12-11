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
        if info.returncode == 0 and avd in info.stdout.splitlines():
            matches.append(serial)
    if len(matches) > 1:
        raise RuntimeError('发现多个同名模拟器，请只保留一个后重试')
    return (matches[0] if matches else None), pending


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
                # 离线或未授权的模拟器可能正是目标；避免误启动第二个实例。
                if pending:
                    raise RuntimeError('模拟器离线或未授权，请等待启动完成并检查调试授权后重试')
                launch_options = ({'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP}
                                  if sys.platform == 'win32' else {'start_new_session': True})
                subprocess.Popen([str(emulator), '-avd', avd], env=env,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 **launch_options)
                for _ in range(90):
                    if stop.wait(2):
                        return
                    serial, pending = find_target_emulator(adb, avd)
                    if serial:
                        break
                else:
                    raise RuntimeError('模拟器启动超时，请检查模拟器窗口和 ADB 授权')
            # Android emulator geo fix expects longitude then latitude in WGS84.
            subprocess.run([str(adb), '-s', serial, 'emu', 'geo', 'fix',
                            str(config['wgs_lon']), str(config['wgs_lat'])],
                           capture_output=True, timeout=10, check=True)
            subprocess.run([str(adb), '-s', serial, 'forward', 'tcp:9222',
                            'localabstract:chrome_devtools_remote'],
                           capture_output=True, timeout=10, check=True)
            self._set(phase='connecting', message='正在打开排队网页…')
            # Starting Chrome with the parsed URL is equivalent to opening it by hand.
            # adb shell concatenates its arguments for a remote shell. Quote URLs so
            # query-string ampersands are not interpreted as shell operators.
            open_command = ('am start -a android.intent.action.VIEW -d '
                            + shlex.quote(config['url']) + ' com.android.chrome')
            # 保留 Android 返回的错误详情，同时避免把完整排队网址写入错误提示。
            result = subprocess.run([str(adb), '-s', serial, 'shell', open_command],
                                    capture_output=True, text=True, timeout=15)
            if result.returncode:
                details = (result.stderr or result.stdout or '').strip()
                details = details.replace(config['url'], '[排队网址]')
                raise RuntimeError(f'打开模拟器 Chrome 失败（代码 {result.returncode}）：{details[:500] or "无详细错误"}')
            tabs = {}
            opened_at = time.monotonic()
            while not stop.wait(2):
                try:
                    with urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=3) as response:
                        pages = json.load(response)
                except (OSError, ValueError):
                    self._set(phase='connecting', message='等待 Chrome 排队页启动…')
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
                    self._set(phase='connecting', message='等待排队网页加载；若需要登录，请在模拟器中完成。')
            for ws in tabs.values():
                ws.close()
        except Exception as exc:
            self._set(phase='error', message=str(exc), attached=False)


controller = EmulatorController()
