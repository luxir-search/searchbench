"""Small stdlib HTTP helpers for streaming feeders."""

import http.client
import json


def exchange(conn, method, path, body=None, headers=None, *, chunked=False):
    conn.request(method, path, body=body, headers=headers or {}, encode_chunked=chunked)
    response = conn.getresponse()
    return response.status, response.read()


def checked_body(method, path, status, raw):
    if not 200 <= status < 300:
        raise RuntimeError(f"HTTP {status} {method} {path}: {raw[:1000].decode(errors='replace')}")
    return raw


def request_json(host, port, method, path, body=None, headers=None, timeout=120):
    conn = http.client.HTTPConnection(host, port, timeout=timeout)
    payload = None if body is None else json.dumps(body, separators=(",", ":")).encode()
    merged = {"Accept": "application/json"}
    if payload is not None:
        merged["Content-Type"] = "application/json"
    if headers:
        merged.update(headers)
    try:
        raw = checked_body(method, path, *exchange(conn, method, path, payload, merged))
        return json.loads(raw) if raw else {}
    finally:
        conn.close()


def request_bytes(host, port, method, path, body, content_type, timeout=120, headers=None):
    conn = http.client.HTTPConnection(host, port, timeout=timeout)
    merged = {"Content-Type": content_type, "Accept": "application/json"}
    if headers:
        merged.update(headers)
    try:
        raw = checked_body(method, path, *exchange(conn, method, path, body, merged))
        return json.loads(raw) if raw else {}
    finally:
        conn.close()


def stream_request(host, port, method, path, chunks, content_type, timeout=3600):
    conn = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        return checked_body(method, path, *exchange(
            conn, method, path, chunks, {"Content-Type": content_type}, chunked=True))
    finally:
        conn.close()
