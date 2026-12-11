"""Small dependency-free Chrome DevTools WebSocket client for localhost."""

from __future__ import annotations

import base64
import json
import secrets
import socket
import struct
from urllib.parse import urlparse


class DevToolsSocket:
    def __init__(self, url: str, timeout: float = 5.0):
        parsed = urlparse(url)
        if parsed.scheme != "ws" or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise ValueError("仅支持本机 DevTools 连接")
        self.sock = socket.create_connection((parsed.hostname, parsed.port or 80), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buffer = bytearray()
        self.next_id = 1
        key = base64.b64encode(secrets.token_bytes(16)).decode("ascii")
        request = (
            f"GET {parsed.path} HTTP/1.1\r\n"
            f"Host: {parsed.hostname}:{parsed.port or 80}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(request.encode("ascii"))
        response = bytearray()
        while b"\r\n\r\n" not in response:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("DevTools 握手失败")
            response.extend(chunk)
        headers, extra = response.split(b"\r\n\r\n", 1)
        if not headers.startswith(b"HTTP/1.1 101"):
            raise ConnectionError("DevTools 拒绝 WebSocket 连接")
        self.buffer.extend(extra)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _read(self, size: int) -> bytes:
        while len(self.buffer) < size:
            chunk = self.sock.recv(max(4096, size - len(self.buffer)))
            if not chunk:
                raise ConnectionError("DevTools 连接已断开")
            self.buffer.extend(chunk)
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result

    def _send_frame(self, opcode: int, data: bytes):
        length = len(data)
        head = bytearray([0x80 | opcode])
        if length < 126:
            head.append(0x80 | length)
        elif length < 65536:
            head.append(0x80 | 126)
            head.extend(struct.pack("!H", length))
        else:
            head.append(0x80 | 127)
            head.extend(struct.pack("!Q", length))
        mask = secrets.token_bytes(4)
        head.extend(mask)
        self.sock.sendall(head + bytes(byte ^ mask[i % 4] for i, byte in enumerate(data)))

    def _receive_frame(self) -> tuple[int, bytes]:
        first, second = self._read(2)
        opcode = first & 0x0F
        size = second & 0x7F
        if size == 126:
            size = struct.unpack("!H", self._read(2))[0]
        elif size == 127:
            size = struct.unpack("!Q", self._read(8))[0]
        mask = self._read(4) if second & 0x80 else None
        data = self._read(size)
        if mask:
            data = bytes(byte ^ mask[i % 4] for i, byte in enumerate(data))
        return opcode, data

    def command(self, method: str, params: dict | None = None) -> dict:
        ident = self.next_id
        self.next_id += 1
        self._send_frame(1, json.dumps({"id": ident, "method": method, "params": params or {}}).encode("utf-8"))
        while True:
            opcode, data = self._receive_frame()
            if opcode == 9:
                self._send_frame(10, data)
                continue
            if opcode == 8:
                raise ConnectionError("DevTools 已关闭连接")
            if opcode != 1:
                continue
            message = json.loads(data)
            if message.get("id") == ident:
                if "error" in message:
                    raise RuntimeError(str(message["error"]))
                return message.get("result", {})
