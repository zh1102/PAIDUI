"""Local Android emulator and Dianping H5 location adapter."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import urllib.request
from urllib.parse import parse_qs, urlsplit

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


def reset_sites(ws):
    """仅删除模拟器 Chrome 的美团、点评站点登录数据，不清理整个浏览器。"""
    # 按域名边界过滤，避免误删名称相似的其他网站。
    for cookie in ws.command('Network.getAllCookies')['cookies']:
        domain = cookie['domain'].lstrip('.')
        if any(domain == root or domain.endswith('.' + root) for root in ('meituan.com', 'dianping.com')):
            ws.command('Network.deleteCookies', {k: cookie[k] for k in ('name', 'domain', 'path')})
    # 仅清理排队和登录页的本地存储，保留缓存、其他网站及本地门店数据。
    for host in ('dp.dianping.com', 'mlogin.dianping.com', 'passport.meituan.com', 'login.meituan.com'):
        ws.command('Storage.clearDataForOrigin', {'origin': 'https://' + host, 'storageTypes': 'local_storage'})


def fill_phone(ws, phone):
    """仅向官方登录页的空白手机号框回填一次，不点击提交或操作验证码。"""
    # 在页面内再次检查来源，防止查询标签后页面发生跳转。
    script = r"""(() => {
      if (!['https://mlogin.dianping.com','https://passport.meituan.com','https://login.meituan.com','https://dp.dianping.com'].includes(location.origin)) return false;
      const input = Array.from(document.querySelectorAll('input')).find(el=>{
        const hint=[el.placeholder,el.name,el.id,el.autocomplete,el.getAttribute('aria-label')].join(' ');
        return ['text','tel','number'].includes(el.type) && el.offsetWidth && !el.disabled && !el.readOnly
          && /手机号|手机号码|mobile|phone|\btel\b/i.test(hint) && !/验证码|code|otp/i.test(hint);
      });
      if (!input || input.value) return false;
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(input,PHONE);
      input.dispatchEvent(new Event('input',{bubbles:true}));
      input.dispatchEvent(new Event('change',{bubbles:true}));
      return true;
    })()"""
    result = ws.command('Runtime.evaluate', {'expression': script.replace('PHONE', json.dumps(phone))})
    return result.get('result', {}).get('value') is True


def queue_status(ws):
    """仅在当前标签内匹配可见提示，避免上传或记录页面中的手机号、排队号码。"""
    hints = ['你离餐厅太远', '无法获取当前位置', '商家不支持扫码自助取号',
             '商家已关闭在线取号', '餐厅当前暂未排队', 'ERR_NETWORK_CHANGED',
             'No internet', '立即取号']
    # 只返回命中的固定提示。仅连接到浏览器不能说明可取号。
    script = """(() => {
        const text = document.body?.innerText || '';
        return %s.find(item => text.includes(item)) || '';
    })()""" % json.dumps(hints)
    hint = ws.command('Runtime.evaluate', {'expression': script, 'returnByValue': True}).get('result', {}).get('value')
    if hint in hints[:-1]:
        return 'error', '当前页面提示：' + hint
    if hint == '立即取号':
        return 'ready', '当前页面显示“立即取号”，请在模拟器中确认。'
    return 'unknown', '已连接本次标签页，尚未确认取号状态，请查看模拟器。'


class EmulatorController:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.worker = None
        self.status = {'phase': 'idle', 'message': '等待启动模拟器', 'attached': False}
        # 串行处理启动请求，防止同时点击时覆盖当前客户的任务。
        self.start_lock = threading.Lock()

    def get_status(self):
        with self.lock:
            return dict(self.status)

    def _set(self, **values):
        with self.lock:
            self.status.update(values)

    def start(self, config):
        with self.start_lock:
            self._start(config)

    def _start(self, config):
        self.stop_event.set()
        if self.worker and self.worker.is_alive():
            self.worker.join(timeout=2)
        self.stop_event = threading.Event()
        # 上一个任务必须已经停止，避免两个客户的登录操作交错。
        if self.worker and self.worker.is_alive():
            raise ValueError('上一次连接正在结束，请稍后重试')
        self._set(phase='starting', message='正在启动并连接模拟器…', attached=False)
        self.worker = threading.Thread(target=self._run, args=(config, self.stop_event), daemon=True)
        self.worker.start()

    def stop(self):
        self.stop_event.set()
        self._set(phase='idle', message='定位适配已停止；模拟器保持打开', attached=False)

    def _run(self, config, stop):
        # 仅记录本次任务成功建立的转发，避免启动失败时误删其他任务的端口。
        # 号码从配置中移走，不写入状态。仅短时保留用于首次回填。
        phone = config.pop('phone', '')
        reset = config.get('reset_login', False)
        target = None
        active_ws = None
        debug_port = None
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
            # 由 ADB 直接绑定可用端口，避开 Windows 保留范围和先探测再绑定的竞争。
            forward = [str(adb), '-s', serial, 'forward']
            port = run_adb_retry(forward + ['tcp:0', 'localabstract:chrome_devtools_remote']).stdout.strip()
            if not port.isdecimal() or not 1 <= int(port) <= 65535:
                raise RuntimeError('ADB 未返回有效的 Chrome 调试端口')
            debug_port = int(port)
            self._set(phase='connecting', message='正在打开排队网页…')
            # 仅将 Chrome 调到前台，避免通过临时网址猜测新标签或误用旧标签。
            open_command = ('am start -a android.intent.action.MAIN '
                            '-c android.intent.category.LAUNCHER -p com.android.chrome')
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
            # 不论是否重置登录，都只接受一次性标记命中的标签。
            expected = parse_qs(urlsplit(config['url']).query).get('dpShopId')
            last_contact = time.monotonic()
            opened_at = time.monotonic()
            local_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            disconnect_checks = 0
            while not stop.wait(2):
                # 等待登录超过两分钟即放弃回填，后续手动输入，不影响页面。
                if time.monotonic() - opened_at > 120:
                    phone = ''
                if not target and time.monotonic() - opened_at > 45:
                    raise RuntimeError('未找到本次打开的标签页，已停止等待，请重试')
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

                    self._set(phase='error', message='模拟器已断开，请点击“打开排队网页”重新启动。', attached=False)
                    return
                try:
                    # 每次轮询使用本次 ADB 实际分配的端口。
                    with local_opener.open(f'http://127.0.0.1:{debug_port}/json', timeout=3) as response:
                        pages = json.load(response)
                    last_contact = time.monotonic()
                except (OSError, ValueError):
                    # 调试接口持续离线时释放按钮，避免一直等待。
                    if time.monotonic() - last_contact > 40:
                        raise RuntimeError('Chrome 连接超时，请检查模拟器后重试')
                    self._set(phase='connecting', message='等待 Chrome 排队页启动…', attached=False)
                    continue
                # 由 Chrome 返回新标签的唯一 ID，不按列表顺序或同店 URL 匹配。
                if not target:
                    if stop.is_set():
                        return
                    try:
                        request = urllib.request.Request(f'http://127.0.0.1:{debug_port}/json/new?about:blank', method='PUT')
                        with local_opener.open(request, timeout=6) as response:
                            page = json.load(response)
                        target = page['id']
                        if not target or any(old.get('id') == target for old in pages):
                            raise ValueError('未创建独立标签')
                        active_ws = DevToolsSocket(page['webSocketDebuggerUrl'], timeout=5)
                        if stop.is_set():
                            return
                        if reset:
                            reset_sites(active_ws)
                        if stop.is_set():
                            return
                        # 首次导航前完成原有初始化，不二次加载排队页，保持同一条调试连接。
                        active_ws.command('Page.enable')
                        active_ws.command('Page.addScriptToEvaluateOnNewDocument',
                                          {'source': bridge_script(config['bridge_lat'], config['bridge_lon'])})
                        result = active_ws.command('Page.navigate', {'url': config['url']})
                        if result.get('errorText'):
                            raise RuntimeError('导航失败')
                        self._set(phase='connecting', message='正在核对本次排队页面…', attached=False)
                    except (OSError, ValueError, KeyError, RuntimeError):
                        raise RuntimeError('创建或打开新标签失败，请检查模拟器 Chrome 和网络') from None
                    continue
                if not any(p.get('id') == target for p in pages):
                    self._set(phase='idle', message='排队标签已关闭，可重新打开', attached=False)
                    return
                # Android 标签列表可能保留旧地址，直接读取当前标签实际网址。
                try:
                    url = active_ws.command('Runtime.evaluate', {'expression': 'location.href'})['result']['value']
                except (OSError, KeyError, RuntimeError, ValueError):
                    raise RuntimeError('本次标签连接中断，请重新打开排队网页') from None
                if stop.is_set():
                    return
                # 只在可信页面尝试输入，找不到合适的输入框时允许手动填写。
                if phone and not stop.is_set() and url.startswith((
                        'https://mlogin.dianping.com/', 'https://passport.meituan.com/',
                        'https://login.meituan.com/', 'https://dp.dianping.com/')):
                    try:
                        if fill_phone(active_ws, phone):
                            phone = ''
                    except (OSError, KeyError, RuntimeError, ValueError):
                        phone = ''
                if target and url.startswith(('https://mlogin.dianping.com/', 'https://passport.meituan.com/', 'https://login.meituan.com/')):
                    self._set(phase='login', message='请在模拟器核对手机号并完成登录，未回填时请手动输入', attached=False)
                    continue
                # 登录跳转、订单页与其他网站均不沿用上一次成功状态。
                if not url.startswith('https://dp.dianping.com/queue-take-order/queue/web/'):
                    self._set(phase='unknown', message='本次标签已跳转，请查看模拟器当前页面。', attached=False)
                    continue
                actual = parse_qs(urlsplit(url).query).get('dpShopId')
                if expected and actual != expected:
                    self._set(phase='unknown', message='当前页面门店编号缺失或不匹配，请核对门店。', attached=False)
                    continue
                try:
                    phase, message = queue_status(active_ws)
                    self._set(phase=phase, message=message, attached=True)
                except (OSError, KeyError, RuntimeError, ValueError):
                    raise RuntimeError('本次标签连接中断，请重新打开排队网页') from None
        except Exception as exc:
            self._set(phase='error', message=str(exc), attached=False)
        finally:
            # 仅断开自己的调试连接，不关闭顾客正在使用的 Chrome 标签。
            if active_ws is not None:
                active_ws.close()
            # 切换门店或异常退出时释放本次转发。设备断开时不让清理异常覆盖原始错误。
            if debug_port is not None:
                try:
                    subprocess.run(forward + ['--remove', f'tcp:{debug_port}'], capture_output=True, timeout=5)
                except (OSError, subprocess.TimeoutExpired):
                    pass


controller = EmulatorController()
