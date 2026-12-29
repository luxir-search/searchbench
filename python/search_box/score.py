"""Untimed known-title retrieval, with one request per distinct wire query."""

from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
import json

from http_sync import exchange

from .texts import DRAWS, LISTS
from .workload import input_sessions

CONNECTIONS = 16


def score(record, answer):
    case = record.case
    mistake = case["mistake"]
    title = case["text"]
    total = len(title.replace(" ", ""))
    before = len(title[:mistake - 1].replace(" ", "")) if mistake else total
    wanted = set(case["want"])
    rank = next((i for i, doc in enumerate(answer["ids"], 1) if doc in wanted), None)
    return {
        "draw": record.draw, "workload": record.work, "session": case["session"],
        "kind": case["kind"], "text": record.text, "typed": record.typed,
        "after_mistake": bool(mistake and len(record.text) >= mistake),
        "left": total - record.typed, "from_mistake": total - before,
        "wanted": case["want"][0] if wanted else None, "rank": rank,
        **answer, "page": len(answer["ids"]),
    }


def fetch(adapter, conn, request):
    status = None
    try:
        status, raw = exchange(conn, request.method, request.path, request.body,
                               {**dict(adapter.headers), "Content-Type": "application/json",
                                "Accept": "application/json, application/x-ndjson"})
        if status != 200:
            raise RuntimeError(raw[:300].decode("utf-8", "replace"))
        ids, cutoff = adapter.parse_page(raw)
        return {"status": status, "ids": ids, "cutoff": cutoff}
    except (OSError, HTTPException, ValueError, TypeError, KeyError, RuntimeError) as error:
        conn.close()
        return {"status": status, "ids": [], "cutoff": None, "error": str(error)}


def measure(adapter, folder, path):
    records = [record for draw in DRAWS for work in LISTS
               for session in input_sessions(folder, "measure", draw, work) for record in session]
    requests = {}

    def key(record):
        return record.text, record.work != "finished"

    for record in records:
        requests.setdefault(key(record), adapter.build({"name": record.work}, key(record)))
    keys = list(requests)

    def ask(share):
        with adapter.connection() as conn:
            return [(k, fetch(adapter, conn, requests[k])) for k in share]

    with ThreadPoolExecutor(CONNECTIONS) as pool:
        answers = dict(pair for part in pool.map(ask, (keys[i::CONNECTIONS] for i in range(CONNECTIONS)))
                       for pair in part)
    with path.open("w", encoding="ascii") as out:
        for record in records:
            out.write(json.dumps(score(record, answers[key(record)]), separators=(",", ":")) + "\n")
    return {"distinct_requests": len(answers),
            "errors": sum("error" in row for row in answers.values())}
