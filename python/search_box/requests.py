"""Search settings, wire requests, and response fields for the books index."""

from contextlib import closing
from http.client import HTTPConnection
import json
from pathlib import Path
from urllib.parse import urlencode

from adapters import BaseAdapter, Request
from http_sync import checked_body, exchange

HOST = "127.0.0.1"
COLLECTION = "/collections/books"
INDEX = "/indexes/books"
PORTS = {"luxir": 9400, "meilisearch": 9203, "typesense": 9204}
ROWS = {
    "luxir": ("documented", "inline"),
    "meilisearch": ("documented", "tuned"),
    "typesense": ("documented", "tuned", "cached"),
}
PAGE_FIELDS = {"luxir": "docs", "meilisearch": "hits", "typesense": "hits"}


def run_label(engine, setting):
    if engine == "luxir":
        suffix = "default" if setting == "documented" else setting
        return f"luxir/documented/{suffix}"
    return "typesense/documented (caches=on)" if setting == "cached" else f"{engine}/{setting}"


class SearchBoxAdapter(BaseAdapter):
    def __init__(self, engine, setting, host=HOST, port=None):
        super().__init__("books")
        if setting not in ROWS[engine]:
            raise ValueError(f"unknown {engine} setting: {setting}")
        self.engine = engine
        self.setting = setting
        self.path = Path(__file__).with_name(engine + ".json")
        self.spec = json.loads(self.path.read_text(encoding="ascii"))
        mode = setting if setting == "tuned" else "documented"
        self.mode = self.spec[mode]
        overrides = self.spec.get("search_overrides", {}).get(setting, {})
        self.search = {**self.mode["search"], **overrides}
        self.headers = tuple(self.spec.get("headers", {}).items())
        self.host = host
        self.port = port or PORTS[engine]

    def build(self, entry, item):
        text, prefix = item
        params = self.search.copy()
        label = entry["name"]
        if self.engine == "luxir":
            query = {**params["query"]["instant_query"], "q": text}
            if not prefix:
                query.update(self.mode["finished"])
            params["query"] = {"instant_query": query}
            return self.encode("POST", COLLECTION + "/_search", params, label, text)
        params["q"] = text
        if self.engine == "meilisearch":
            if not prefix:
                params["q"] += self.mode["finished_suffix"]
            return self.encode("POST", INDEX + "/search", params, label, text)
        if not prefix:
            params.update(self.mode["finished"])
        return Request("GET", COLLECTION + "/documents/search?" + urlencode(params), b"", label, text)

    def fail_rules(self, shape):
        # Meilisearch and Typesense report errors by HTTP status, and repeat the typed text in the page.
        rules = (("absent", f'"{PAGE_FIELDS[self.engine]}":'.encode("ascii")),)
        return (*rules, ("present", b'"error":')) if self.engine == "luxir" else rules

    def parse_page(self, raw):
        page = json.loads(raw)
        hits = page[PAGE_FIELDS[self.engine]]
        if self.engine == "typesense":
            return [str(hit["document"]["id"]) for hit in hits], page.get("search_cutoff")
        cutoff = page.get("degraded") if self.engine == "meilisearch" else False
        return [str(hit["id"]) for hit in hits], cutoff

    def connection(self, timeout=60):
        return closing(HTTPConnection(self.host, self.port, timeout=timeout, blocksize=1 << 20))

    def api(self, conn, method, path, body=None, content_type="application/json", *, raw=False):
        if isinstance(body, dict):
            body = json.dumps(body, separators=(",", ":")).encode()
        headers = {**dict(self.headers), "Content-Type": content_type}
        data = checked_body(method, path, *exchange(conn, method, path, body, headers))
        return data if raw else (json.loads(data) if data else {})
