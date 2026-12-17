"""Launch the loopback server with the bundled Windows Python runtime."""
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# 临时避开 Windows 保留端口，确保启动检测和浏览器打开同一个服务。
URL = 'http://127.0.0.1:18790'


def ready():
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(URL + '/api/status', timeout=1) as response:
            return response.status == 200
    except OSError:
        return False


def main():
    if ready():
        webbrowser.open(URL)
        return 0
    process = subprocess.Popen([sys.executable, str(ROOT / 'server.py')], cwd=ROOT)
    try:
        for _ in range(60):
            if process.poll() is not None:
                return process.returncode or 1
            if ready():
                webbrowser.open(URL)
                print('Keep this window open. Press Ctrl+C to stop.')
                return process.wait()
            time.sleep(0.25)
        print('Server startup timed out.')
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=10)


if __name__ == '__main__':
    sys.exit(main())
