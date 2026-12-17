"""Local SQLite persistence for user-saved custom stores."""

from __future__ import annotations

from contextlib import contextmanager
import math
from pathlib import Path
import re
import sqlite3
import threading
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'data' / 'queuemap.db'
_LOCK = threading.Lock()

ALLOWED_QUEUE_HOSTS = {
    'm.dianping.com', 'dp.dianping.com', 'www.dianping.com',
    'h5.dianping.com', 'i.meituan.com', 'www.meituan.com',
}


@contextmanager
def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Ensure the custom_stores table exists."""
    with _LOCK, _connect() as conn:
        # 手动标记独立存放，内置和自存门店均可设置，不改变门店原始数据。
        conn.execute("CREATE TABLE IF NOT EXISTS queue_flags (id TEXT PRIMARY KEY, state TEXT NOT NULL)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS custom_stores (
                id TEXT PRIMARY KEY,
                shop_id TEXT NOT NULL,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                url TEXT NOT NULL,
                lon REAL,
                lat REAL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def _validate_store_id(store_id: str) -> str:
    if not isinstance(store_id, str) or not re.fullmatch(r'custom_\d+', store_id):
        raise ValueError('无效的自定义门店编号')
    return store_id


def _validate_url(url: str) -> str:
    value = str(url or '').strip()
    parsed = urlparse(value)
    if parsed.scheme != 'https' or parsed.hostname not in ALLOWED_QUEUE_HOSTS:
        raise ValueError('仅支持美团或大众点评的 HTTPS 排队网址')
    return value


def _validate_coords(lon, lat) -> tuple[float | None, float | None]:
    if lon is None and lat is None:
        return None, None
    if lon is None or lat is None:
        raise ValueError('经纬度必须同时填写或同时留空')
    try:
        lon_f = float(lon)
        lat_f = float(lat)
    except (TypeError, ValueError):
        raise ValueError('经纬度必须是有效数字')
    if not (math.isfinite(lon_f) and math.isfinite(lat_f)):
        raise ValueError('经纬度必须是有效数字')
    if not (-180 <= lon_f <= 180 and -90 <= lat_f <= 90):
        raise ValueError('经纬度超出有效范围')
    return lon_f, lat_f


def _normalize_city(city: str) -> str:
    text = str(city or '').strip()[:30]
    if not text:
        return '待分类'
    if text == '待分类' or text.endswith(('市', '区', '县', '盟', '州')):
        return text
    return text + '市'


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        'name': row['name'],
        'city': row['city'],
        'url': row['url'],
        'lon': row['lon'],
        'lat': row['lat'],
    }


def list_custom_stores() -> dict[str, dict]:
    init_db()
    with _LOCK, _connect() as conn:
        rows = conn.execute(
            'SELECT id, name, city, url, lon, lat FROM custom_stores ORDER BY updated_at DESC, created_at DESC'
        ).fetchall()
    return {row['id']: _row_to_dict(row) for row in rows}


def upsert_custom_store(store_id: str, payload: dict) -> dict:
    init_db()
    sid = _validate_store_id(store_id)
    if not isinstance(payload, dict):
        raise ValueError('门店数据格式错误')
    name = str(payload.get('name', '')).strip()[:100]
    if not name:
        raise ValueError('门店名称不能为空')
    city = _normalize_city(payload.get('city', ''))
    url = _validate_url(payload.get('url', ''))
    lon, lat = _validate_coords(payload.get('lon'), payload.get('lat'))
    shop_id = sid.removeprefix('custom_')
    with _LOCK, _connect() as conn:
        conn.execute(
            """
            INSERT INTO custom_stores (id, shop_id, name, city, url, lon, lat)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                city = excluded.city,
                url = excluded.url,
                lon = excluded.lon,
                lat = excluded.lat,
                updated_at = CURRENT_TIMESTAMP
            """,
            (sid, shop_id, name, city, url, lon, lat),
        )
        row = conn.execute(
            'SELECT id, name, city, url, lon, lat FROM custom_stores WHERE id = ?',
            (sid,),
        ).fetchone()
        conn.commit()
    return _row_to_dict(row)


def update_custom_store(store_id: str, payload: dict) -> dict:
    init_db()
    sid = _validate_store_id(store_id)
    if not isinstance(payload, dict):
        raise ValueError('更新参数格式错误')
    with _LOCK, _connect() as conn:
        existing = conn.execute(
            'SELECT id, name, city, url, lon, lat FROM custom_stores WHERE id = ?',
            (sid,),
        ).fetchone()
        if not existing:
            raise ValueError('未找到该自定义门店')
        name = existing['name']
        city = existing['city']
        lon = existing['lon']
        lat = existing['lat']
        if 'name' in payload:
            candidate = str(payload['name'] or '').strip()[:100]
            if not candidate:
                raise ValueError('门店名称不能为空')
            name = candidate
        if 'city' in payload:
            city_raw = str(payload['city'] or '').strip()[:30]
            if not city_raw:
                raise ValueError('城市不能为空')
            city = _normalize_city(city_raw)
        if 'lon' in payload or 'lat' in payload:
            lon, lat = _validate_coords(payload.get('lon'), payload.get('lat'))
        conn.execute(
            """
            UPDATE custom_stores
            SET name = ?, city = ?, lon = ?, lat = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (name, city, lon, lat, sid),
        )
        row = conn.execute(
            'SELECT id, name, city, url, lon, lat FROM custom_stores WHERE id = ?',
            (sid,),
        ).fetchone()
        conn.commit()
    return _row_to_dict(row)


def delete_custom_store(store_id: str) -> bool:
    init_db()
    sid = _validate_store_id(store_id)
    with _LOCK, _connect() as conn:
        # 删除门店时同步清理标记，避免重新添加后继承旧状态。
        conn.execute('DELETE FROM queue_flags WHERE id = ?', (sid,))
        cursor = conn.execute('DELETE FROM custom_stores WHERE id = ?', (sid,))
        conn.commit()
        return cursor.rowcount > 0


def import_custom_stores(items: dict) -> dict[str, dict]:
    """One-time safe import of legacy localStorage records without overwriting existing DB entries."""
    init_db()
    if not isinstance(items, dict):
        return list_custom_stores()
    existing = set(list_custom_stores().keys())
    for sid, record in items.items():
        if sid in existing:
            continue
        try:
            upsert_custom_store(sid, record)
        except ValueError:
            continue
    return list_custom_stores()


def queue_flags():
    """只返回人工设置的状态，未设置的门店默认待确认。"""
    with _LOCK, _connect() as conn:
        return dict(conn.execute('SELECT id, state FROM queue_flags'))


def mark_queue(sid, state, builtin):
    """只接受已有门店和固定的三种状态，恢复待确认时删除标记。"""
    if not isinstance(sid, str) or state not in ('yes', 'no', 'unknown'):
        raise ValueError('门店或状态无效')
    with _LOCK, _connect() as conn:
        if sid not in builtin and not conn.execute('SELECT 1 FROM custom_stores WHERE id=?', (sid,)).fetchone():
            raise ValueError('门店不存在')
        if state == 'unknown':
            conn.execute('DELETE FROM queue_flags WHERE id=?', (sid,))
        else:
            conn.execute('INSERT OR REPLACE INTO queue_flags(id,state) VALUES(?,?)', (sid,state))
