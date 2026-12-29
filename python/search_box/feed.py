"""Load and compact the books index."""

from itertools import islice
import json
from threading import Lock
import time

from feed_rest import send_chunks
from sampler import process_cpu_s
from .books import jsonl
from .requests import COLLECTION, INDEX

BATCH_DOCS = 5000
FEED_CONNECTIONS = 32
NDJSON = "application/x-ndjson"


def prepare_luxir(books, output):
    with output.open("w", encoding="utf-8") as out:
        for book in jsonl(books):
            row = dict(id=book["id"], title_name=book["title"], author_names=book["author"],
                       subjects_names=book["subjects"], views_i=book["views"])
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


def batches(path):
    with path.open("rb") as source:
        while batch := list(islice(source, BATCH_DOCS)):
            yield b"".join(batch), len(batch)


def wait_task(call, accepted):
    path = f"/tasks/{accepted['taskUid']}"
    deadline = time.monotonic() + 3600
    while time.monotonic() < deadline:
        task = call("GET", path)
        if task["status"] == "succeeded":
            return
        if task["status"] in ("failed", "canceled"):
            raise RuntimeError(f"{path} {task['status']}: {task.get('error')}")
        time.sleep(0.1)
    raise RuntimeError(f"{path} timed out")


def check_luxir(result):
    if result.get("status") not in (None, "ok") or result.get("error") or result.get("errors"):
        raise RuntimeError(f"Luxir update failed: {result}")


def send_batch(adapter, batch):
    with adapter.connection(timeout=600) as conn:
        rows = adapter.api(conn, "POST", COLLECTION + "/documents/import?action=create",
                           batch, "text/plain", raw=True).splitlines()
    count = batch.count(b"\n")
    if len(rows) != count:
        raise RuntimeError(f"Typesense import returned {len(rows)} statuses for {count} docs")
    for row in map(json.loads, rows):
        if row.get("success") is not True:
            raise RuntimeError(f"Typesense import rejected a book: {row}")
    return 0


def visibility(adapter, call, last_id):
    if adapter.engine == "luxir":
        count = call("POST", COLLECTION + "/_search",
                     {"query": "*:*", "limit": 0, "count_limit": -1})["found"]
        final = call("POST", COLLECTION + "/_mget?format=docs",
                     {"ids": [last_id], "fields": ["id"]}, raw=True)
        return count, any(str(row.get("id")) == last_id for row in map(json.loads, final.splitlines()))
    if adapter.engine == "meilisearch":
        count = call("GET", INDEX + "/stats")["numberOfDocuments"]
        path = INDEX
    else:
        count = call("GET", COLLECTION)["num_documents"]
        path = COLLECTION
    return count, str(call("GET", path + f"/documents/{last_id}")["id"]) == last_id


def load(adapter, path, expected, last_id, pid, result):
    engine = adapter.engine
    with adapter.connection(timeout=600) as conn:
        def call(*args, **kwargs):
            return adapter.api(conn, *args, **kwargs)

        if engine == "meilisearch":
            wait_task(call, call("POST", "/indexes", {"uid": "books", "primaryKey": "id"}))
            wait_task(call, call("PATCH", INDEX + "/settings", adapter.mode["index"]))
        elif engine == "typesense":
            call("POST", "/collections", adapter.mode["index"])

        before = started = None
        clock_lock = Lock()

        def start_clock():
            nonlocal before, started
            with clock_lock:
                if started is None:
                    before = process_cpu_s(pid)
                    started = time.monotonic()

        def send(batch):
            start_clock()
            return send_batch(adapter, batch)

        if engine == "luxir":
            with path.open("rb") as stream:
                start_clock()
                for row in call("POST", COLLECTION + "/_update", stream, NDJSON, raw=True).splitlines():
                    check_luxir(json.loads(row))
        elif engine == "meilisearch":
            tasks = []
            for batch, _ in batches(path):
                start_clock()
                tasks.append(call("POST", INDEX + "/documents", batch, NDJSON))
            for task in tasks:
                wait_task(call, task)
        else:
            send_chunks(batches(path), FEED_CONNECTIONS, send)
        if started is None:
            raise ValueError("empty books corpus")

        compact_started = time.monotonic()
        if engine == "luxir":
            check_luxir(call("POST", COLLECTION + "/_update",
                            {"commit": {"max_segments": 1, "wait_for_merges": True}}))
        elif engine == "meilisearch":
            wait_task(call, call("POST", INDEX + "/compact"))
        else:
            compact = call("POST", "/operations/db/compact")
            if compact.get("success", True) is not True:
                raise RuntimeError(f"Typesense compaction failed: {compact}")
        result["compact_s"] = time.monotonic() - compact_started

        count, visible = visibility(adapter, call, last_id)
        result.update(loaded=count, last_visible=visible, seconds=time.monotonic() - started,
                      cpu_s=process_cpu_s(pid) - before)
    if count != expected or not visible:
        raise RuntimeError(f"loaded {count}/{expected}, last document visible: {visible}")
