#!/usr/bin/env python3
"""Loopback-only website for selecting a queue location and QR URL."""

from __future__ import annotations

import json
import math
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import parse_qs, quote, urlencode, urlparse
import urllib.request

from emulator_control import controller
import store_db

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / 'static'
QR_BINARY = ROOT / 'runtime/qrdecode'
DEFAULT = {'store': 'liangzhu',
           'url': 'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1026636351087097&src=8&dpShopIdEncrypt=qB4r17717aa40eb994e267a537935c70620ee8e63d7690a26106e19e772ff72029d4db27vxu5',
           'lon': 120.058247, 'lat': 30.360548}
MIME = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
        '.js': 'text/javascript; charset=utf-8', '.png': 'image/png',
        '.svg': 'image/svg+xml'}


def validate_url(url):
    parsed = urlparse(url.strip())
    if parsed.scheme != 'https' or parsed.hostname not in {
        'm.dianping.com', 'dp.dianping.com', 'www.dianping.com',
        'h5.dianping.com', 'i.meituan.com', 'www.meituan.com'}:
        raise ValueError('仅支持美团或大众点评的 HTTPS 排队网址')
    return url.strip()


# 两个入口共享内置门店编号，排除新增门店占位项。
BUILTINS = {'jinanchentian', 'liangzhu', 'yinlong', 'chengbei', 'qianwan', 'erqi', 'zhengdong', 'wuhan', 'luoyang', 'nangang', 'longwen', 'xiamen', 'changqing', 'wuxi', 'chengdu', 'haizhou', 'tianyu', 'tongzhou', 'jinhua', 'tongcheng', 'other'} - {'other'}


def validate_config(value):
    if not isinstance(value, dict):
        raise ValueError('请求格式错误')
    store = value.get('store')
    # 新增门店需同步加入后端允许列表，确保前端选择后可以正常提交。
    if store != 'other' and store not in BUILTINS:
        raise ValueError('请选择已知门店')
    output = {'url': validate_url(str(value.get('url', '')))}
    if store == 'liangzhu' and ('2KPcCdmJ3Vs' in output['url'] or 'dpShopId=1923018176' in output['url']):
        raise ValueError('所填网址属于萧山银隆广场店，不能用于良渚永旺店')
    if store == 'yinlong' and 'dpShopId=1026636351087097' in output['url']:
        raise ValueError('所填网址属于余杭良渚永旺店，不能用于萧山银隆广场店')
    # 将新店编号加入交叉校验，防止误用其他已保存门店的网址。
    known_ids = {'jinanchentian': '1276588339', 'liangzhu': '1026636351087097', 'yinlong': '1923018176',
                 'chengbei': '1023221758923918', 'qianwan': '1022778862167065',
                 'erqi': '1241370467',
                 'zhengdong': '852761458', 'wuhan': '1873759237',
                 'luoyang': '1024083987825180', 'nangang': '1028362172250321',
                 'longwen': '1025369071718466', 'xiamen': '1028783959136255',
                 'changqing': '1010328026053892',
                 'wuxi': '1024072439025749', 'chengdu': '1022782919137075',
                 'haizhou': '1807910227', 'tianyu': '1028358169430846',
                 'tongzhou': '1023220928578913', 'jinhua': '1030072306778061', 'tongcheng': '1030930531263260'}
    if store in known_ids:
        for known_store, shop_id in known_ids.items():
            if store != known_store and f'dpShopId={shop_id}' in output['url']:
                raise ValueError('所填网址属于另一家已保存的门店，请核对后再打开')
    # 号码仅交给当前启动任务，不写入门店、状态接口或日志。
    phone = value.get('phone', '')
    reset = value.get('resetLogin', False)
    if not isinstance(phone, str) or (phone and not re.fullmatch(r'1[3-9][0-9]{9}', phone)):
        raise ValueError('请输入有效的 11 位手机号')
    if not isinstance(reset, bool) or (phone and not reset):
        raise ValueError('切换手机号请勾选重置登录')
    output.update(phone=phone, reset_login=reset)
    output['store'] = store
    for key, low, high in [('lon', -180, 180), ('lat', -90, 90),
                           ('wgs_lon', -180, 180), ('wgs_lat', -90, 90)]:
        try:
            number = float(value[key])
        except (TypeError, ValueError, KeyError):
            raise ValueError(f'{key} 必须是有效数字')
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError(f'{key} 超出有效范围')
        output[key] = number
    # These shops' queue distance checks match WGS-84 device coordinates.
    # Keep the map in GCJ-02, but pass the corresponding WGS-84 position to its H5 bridge.
    shop_id = next(iter(parse_qs(urlparse(output['url']).query).get('dpShopId', [])), '')
    if shop_id in {'852761458', '1030072306778061'}:
        output['bridge_lon'], output['bridge_lat'] = output['wgs_lon'], output['wgs_lat']
    else:
        output['bridge_lon'], output['bridge_lat'] = output['lon'], output['lat']
    return output


SHARE_HOSTS = {'dpurl.cn', 'm.dianping.com', 'w.dianping.com',
               'dp.dianping.com', 'h5.dianping.com', 'i.meituan.com',
               'www.meituan.com'}
KNOWN_SHOPS = {
    'k6EqSkU9ZFfXFWTS': {
        'shop_id': '1026636351087097',
        'queue_url': DEFAULT['url'],
    },
    'k1g87InwdkEvhDuf': {
        'shop_id': '1923018176',
        'queue_url': 'https://m.dianping.com/hobbit/9/2KPcCdmJ3Vs',
    },
}
KNOWN_LOCATIONS = {
    '1030930531263260': {'lon': 116.337566, 'lat': 40.072030, 'name': '北京华联同成街商场参考点'},
    '1030072306778061': {'lon': 119.676563, 'lat': 29.090858, 'name': '金华金东万达广场参考点'},
    '1026636351087097': {'lon': 120.058247, 'lat': 30.360548, 'name': '余杭良渚永旺店'},
    '1923018176': {'lon': 120.268275, 'lat': 30.171037, 'name': '萧山银隆广场店'},
    '1023221758923918': {'lon': 120.113049, 'lat': 30.351997, 'name': '城北万象城店'},
    '1022778862167065': {'lon': 120.380251, 'lat': 30.286651, 'name': '龙湖钱湾天街参考点'},
    '1241370467': {'lon': 113.661854, 'lat': 34.754929, 'name': '二七万象城店'},
    '852761458': {'lon': 113.761862, 'lat': 34.766052, 'name': '郑东万象城北区参考点'},
    '1873759237': {'lon': 114.280583, 'lat': 30.599217, 'name': '武汉万象城参考点'},
    '1024083987825180': {'lon': 112.449540, 'lat': 34.674579, 'name': '洛阳中州万达广场参考点'},
    '1028362172250321': {'lon': 126.700128, 'lat': 45.754858, 'name': '红博会展购物广场参考点'},
    '1025369071718466': {'lon': 117.688417, 'lat': 24.516790, 'name': '漳州龙文吾悦广场参考点'},
    '1028783959136255': {'lon': 118.111010, 'lat': 24.472250, 'name': '厦门万象城参考点'},
    '1010328026053892': {'lon': 116.819508, 'lat': 36.556395, 'name': '紫薇路2567号参考点'},
    '1024072439025749': {'lon': 120.279693, 'lat': 31.511699, 'name': '无锡万象城西区参考点'},
    '1022782919137075': {'lon': 104.115527, 'lat': 30.649556, 'name': '成都万象城A馆参考点'},
    '1807910227': {'lon': 119.185196, 'lat': 34.598651, 'name': '海州苏宁店'},
    '1028358169430846': {'lon': 113.339996, 'lat': 23.135703, 'name': '天娱广场参考点'},
    '1023220928578913': {'lon': 116.734717, 'lat': 39.904110, 'name': '首开通州万象汇参考点'},
}


def shared_address(raw):
    match = re.search(r'【地址[：:]([^】]{4,180})】', raw)
    return match.group(1).strip() if match else ''


def geocode_address(address):
    """Optional GCJ-02 lookup; Amap requires the user's own Web Service key."""
    key = os.environ.get('AMAP_WEB_SERVICE_KEY', '').strip()
    if not key or not address:
        return None
    params = urlencode({'key': key, 'address': address, 'output': 'JSON'})
    request = urllib.request.Request(
        'https://restapi.amap.com/v3/geocode/geo?' + params,
        headers={'User-Agent': 'QueueMapAssistant/1.0'})
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            result = json.load(response)
        if str(result.get('status')) != '1' or not result.get('geocodes'):
            return None
        first = result['geocodes'][0]
        if first.get('level') in {'省', '市', '区县', '乡镇', '村庄'}:
            return None
        lon, lat = (float(part) for part in first['location'].split(','))
        if not (72 <= lon <= 138 and 0 <= lat <= 56):
            return None
        return {'lon': lon, 'lat': lat, 'location_source': 'amap',
                'matched_address': first.get('formatted_address', '')}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def share_result(shop_id, queue_url, raw):
    result = {'shop_id': shop_id, 'queue_url': queue_url,
              'onsite_params': 'src=8' in queue_url or '/hobbit/' in queue_url}
    address = shared_address(raw)
    if address:
        result['address'] = address
    known = KNOWN_LOCATIONS.get(shop_id)
    if known:
        result.update({'lon': known['lon'], 'lat': known['lat'],
                       'location_source': 'saved', 'location_name': known['name']})
    elif address:
        result.update(geocode_address(address) or {})
    return result


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.hostname not in SHARE_HOSTS or parsed.scheme not in {'http', 'https'}:
            raise ValueError('分享链接跳转到不支持的网站')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def resolve_share(raw):
    raw = re.sub(r'(https?)\\://', r'\1://', raw)
    match = re.search(r'https?://[^\s\]<>]+', raw)
    if not match:
        raise ValueError('请粘贴包含网址的门店分享文字')
    url = match.group(0).replace('\\', '').rstrip(').,，。')
    parsed = urlparse(url)
    if parsed.hostname not in SHARE_HOSTS or parsed.scheme not in {'http', 'https'}:
        raise ValueError('只支持美团或大众点评的门店分享链接')
    # A Dianping shopinfo UUID does not always reveal its numeric ID without login.
    # Known mappings come from the user's shop share links and queue QR.
    uuid = parsed.path.removeprefix('/shopinfo/') if parsed.hostname == 'm.dianping.com' else ''
    if uuid in KNOWN_SHOPS:
        known = KNOWN_SHOPS[uuid]
        return share_result(known['shop_id'], known['queue_url'], raw)
    headers = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) Chrome/119 Mobile Safari/537.36'}
    try:
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({}), SafeRedirect()).open(
                    urllib.request.Request(url, headers=headers), timeout=12) as response:
                final = response.geturl()
        except OSError:
            # Some networks require a proxy. Use a fresh Request because proxy
            # handlers can mutate it; keep the same redirect host checks.
            with urllib.request.build_opener(SafeRedirect()).open(
                    urllib.request.Request(url, headers=headers), timeout=12) as response:
                final = response.geturl()
    except (OSError, ValueError) as exc:
        raise ValueError('无法打开门店分享链接：' + str(exc)[:120])
    candidates = [url, final]
    for candidate in list(candidates):
        params = parse_qs(urlparse(candidate).query)
        candidates.extend(params.get('url', []))
        candidates.extend(params.get('scheme', []))
    shop_id = None
    encrypted_id = None
    for candidate in candidates:
        parsed = urlparse(candidate)
        params = parse_qs(parsed.query)
        if parsed.scheme == 'imeituan':
            shop_id = next(iter(params.get('poiId', [])), None)
            encrypted_id = next(iter(params.get('poiIdEncrypt', [])), None)
        elif parsed.scheme == 'dianping':
            shop_id = next(iter(params.get('id', [])), None)
        else:
            shop_id = next(iter(params.get('dpShopId', []) or params.get('poiId', [])), None)
            encrypted_id = next(iter(params.get('dpShopIdEncrypt', []) or params.get('poiIdEncrypt', [])), None)
            if not shop_id:
                match = re.search(r'/shop/(\d+)', parsed.path)
                shop_id = match.group(1) if match else None
        if shop_id and shop_id.isdigit():
            break
    if not shop_id or not shop_id.isdigit():
        raise ValueError('分享链接未暴露数字门店编号；请使用美团的门店分享链接')
    queue_url = 'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=' + quote(shop_id)
    if encrypted_id and re.fullmatch(r'[A-Za-z0-9_-]{20,200}', encrypted_id):
        queue_url += '&src=8&dpShopIdEncrypt=' + quote(encrypted_id)
    return share_result(shop_id, queue_url, raw)


def decode_qr(data):
    if not QR_BINARY.exists() or QR_BINARY.stat().st_mtime < (ROOT / 'qrdecode.swift').stat().st_mtime:
        result = subprocess.run(['swiftc', str(ROOT / 'qrdecode.swift'), '-o', str(QR_BINARY)],
                                capture_output=True, text=True, timeout=90)
        if result.returncode:
            raise RuntimeError('二维码识别组件编译失败：' + result.stderr[:250])
    with tempfile.NamedTemporaryFile(suffix='.png') as image:
        image.write(data)
        image.flush()
        result = subprocess.run([str(QR_BINARY), image.name], capture_output=True,
                                text=True, timeout=30)
    if result.returncode:
        raise ValueError(result.stderr.strip() or '未识别到二维码')
    values = [x.strip() for x in result.stdout.splitlines() if x.strip()]
    if not values:
        raise ValueError('未识别到二维码')
    return values


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print('%s - %s' % (self.address_string(), format % args), flush=True)

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/api/status':
            self.send_json(200, {'status': controller.get_status(), 'default': DEFAULT})
            return
        if self.path == '/api/stores':
            self.send_json(200, {'custom_stores': store_db.list_custom_stores(), 'flags': store_db.queue_flags()})
            return
        path = self.path.split('?', 1)[0]
        if path == '/':
            path = '/index.html'
        file = (STATIC / path.lstrip('/')).resolve()
        if not file.is_relative_to(STATIC) or not file.is_file():
            self.send_error(404)
            return
        data = file.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', MIME.get(file.suffix, 'application/octet-stream'))
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        try:
            origin = self.headers.get('Origin')
            # 按实际监听端口校验本机来源，换端口后仍只允许本机页面提交请求。
            port = self.server.server_port
            if origin and origin not in {f'http://127.0.0.1:{port}', f'http://localhost:{port}'}:
                self.send_json(403, {'error': '仅允许本地网页调用'})
                return
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > 20_000_000:
                raise ValueError('请求内容为空或图片超过 20 MB')
            data = self.rfile.read(length)
            if self.path == '/api/decode':
                values = decode_qr(data)
                self.send_json(200, {'values': values})
            elif self.path == '/api/resolve-store':
                result = resolve_share(str(json.loads(data).get('share', '')))
                self.send_json(200, result)
            elif self.path == '/api/geocode':
                # 仅接收有限长度的城市和地址；高德接口使用已有密钥，绝不返回密钥。
                payload = json.loads(data)
                city = payload.get('city', '')
                address = payload.get('address', '')
                if not isinstance(city, str) or not isinstance(address, str):
                    raise ValueError('城市和地址必须是文字')
                city, address = city.strip(), address.strip()
                if not city or not address or len(city) > 30 or len(address) > 180:
                    raise ValueError('请填写有效的城市和详细地址')
                if not os.environ.get('AMAP_WEB_SERVICE_KEY', '').strip():
                    raise ValueError('未配置高德 Web 服务 API Key，请配置后重启服务，或在地图手动选点')
                # 分享地址可能已经含城市，避免重复拼接。
                full_address = address if city in address else city + address
                result = geocode_address(full_address)
                if not result:
                    raise ValueError('未取得可靠坐标：请检查城市、地址、网络及高德 Key 权限，或手动选点')
                self.send_json(200, result)
            # 单独写入排队状态，不覆盖门店原有字段。
            elif self.path == '/api/queue-flag':
                payload = json.loads(data)
                if not isinstance(payload, dict):
                    raise ValueError('请求格式错误')
                store_db.mark_queue(payload.get('id'), payload.get('state'), BUILTINS)
                self.send_json(200, {'flags': store_db.queue_flags()})
            elif self.path == '/api/start':
                config = validate_config(json.loads(data))
                controller.start(config)
                self.send_json(200, {'status': controller.get_status()})
            elif self.path == '/api/stop':
                controller.stop()
                self.send_json(200, {'status': controller.get_status()})
            elif self.path == '/api/stores':
                payload = json.loads(data)
                store_id = str(payload.get('id', ''))
                record = store_db.upsert_custom_store(store_id, payload)
                self.send_json(200, {'id': store_id, 'store': record, 'custom_stores': store_db.list_custom_stores()})
            elif self.path == '/api/stores/import':
                payload = json.loads(data)
                stores = store_db.import_custom_stores(payload.get('stores', {}))
                self.send_json(200, {'custom_stores': stores})
            elif self.path == '/api/stores/update':
                payload = json.loads(data)
                store_id = str(payload.get('id', ''))
                record = store_db.update_custom_store(store_id, payload)
                self.send_json(200, {'id': store_id, 'store': record, 'custom_stores': store_db.list_custom_stores()})
            elif self.path == '/api/stores/delete':
                payload = json.loads(data)
                store_id = str(payload.get('id', ''))
                deleted = store_db.delete_custom_store(store_id)
                self.send_json(200, {'deleted': deleted, 'custom_stores': store_db.list_custom_stores()})
            else:
                self.send_error(404)
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {'error': str(exc)})
        except Exception as exc:
            self.send_json(500, {'error': str(exc)})


if __name__ == '__main__':
    store_db.init_db()
    # Windows 暂时保留了 8790，改用与启动器一致的本机端口。
    server = ThreadingHTTPServer(('127.0.0.1', 18790), Handler)
    print(f'排队地图助手：http://127.0.0.1:{server.server_port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        controller.stop()
        server.server_close()
