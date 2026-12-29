"""Start a loaded server again and time its first right answer from all books."""

from functools import partial
from http.client import HTTPException
import json
import signal
import subprocess
import time

from http_sync import exchange
from .feed import visibility

STARTS = 3
TIMEOUT = 600
PAUSE = .002


def first_answer(adapter, request, wanted, last_id, process):
    """Wait until all books are there and the page has the ids recorded with this index before."""
    headers = {**dict(adapter.headers), "Content-Type": "application/json"}
    deadline = time.monotonic() + TIMEOUT
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"{adapter.engine} exited with status {process.returncode}")
        try:
            with adapter.connection(TIMEOUT) as conn:
                status, raw = exchange(conn, request.method, request.path, request.body or None, headers)
                if (status == 200 and adapter.parse_page(raw)[0] == wanted
                        and visibility(adapter, partial(adapter.api, conn), last_id) == (int(last_id) + 1, True)):
                    return
        except (OSError, HTTPException, RuntimeError, ValueError, KeyError):
            pass
        time.sleep(PAUSE)
    raise RuntimeError(f"{adapter.engine} gave no right answer in {TIMEOUT} seconds")


def start(adapter, argv, cpus, request, wanted, last_id, log, then=None):
    began = time.monotonic()
    process = subprocess.Popen(["taskset", "-c", cpus, *argv], stdout=log, stderr=log)
    try:
        first_answer(adapter, request, wanted, last_id, process)
        seconds = time.monotonic() - began
        if then:
            then()
        return seconds
    finally:
        process.send_signal(signal.SIGTERM)
        process.wait(TIMEOUT)


def measure(adapter, directory):
    """The first start is not timed: Typesense then finishes its log of the load and takes a snapshot."""
    meta = json.loads((directory / "run.json").read_text(encoding="utf-8"))
    context = json.loads((directory / meta["context"]).read_text(encoding="utf-8"))
    argv = context["engine_config"]["startup"]["argv"]
    with (directory / "relevance.jsonl").open(encoding="utf-8") as rows:
        row = next(row for row in map(json.loads, rows)
                   if row["workload"] == "typing" and row["typed"] > 3 and row["page"] == 10)
    request = adapter.build({"name": "restart"}, (row["text"], True))
    then = None
    if adapter.engine == "typesense":
        target = directory / "snapshot"

        def then():
            with adapter.connection(TIMEOUT) as conn:
                adapter.api(conn, "POST", f"/operations/snapshot?snapshot_path={target}")
    with (directory / "restart.log").open("ab") as log:
        cpus = context["core_split"]["server"]
        same = adapter, argv, cpus, request, row["ids"], str(meta["load"]["expected"] - 1), log
        start(*same, then)
        result = {"text": row["text"], "restart_s": [start(*same) for _ in range(STARTS)]}
    (directory / "restart.json").write_text(json.dumps(result, indent=1) + "\n", encoding="ascii", errors="xmlcharrefreplace")
