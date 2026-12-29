"""Build finite connection lists and reduce the driver's per-request latencies."""

from collections import defaultdict
from heapq import heapify, heapreplace
from itertools import chain, groupby
import math
import random
import struct
from typing import NamedTuple

from driver import file_sha256, materialize_workload

from .books import jsonl
from .texts import DRAWS, LISTS, prefixes

LIST_SEED = 713
CLIENTS = 32
KEYS = ("1", "2", "3", "4+", "3+", "all")


class Record(NamedTuple):
    draw: str
    work: str
    case: dict
    text: str
    typed: int
    repeat: bool = False

    @property
    def bucket(self):
        return KEYS[min(self.typed, 4) - 1]


def sessions(case_file, draw, work):
    for _, cases in groupby(jsonl(case_file), key=lambda row: row["session"]):
        yield [
            Record(draw, work, case, text, len(text.replace(" ", "")))
            for case in cases
            for text in ((case["text"],) if work == "finished" else prefixes(case["text"]))
        ]


def partition(groups, count):
    """Balance whole sessions by request count, then shuffle each list."""
    if len(groups) < count:
        raise ValueError(f"need at least {count} sessions, got {len(groups)}")
    groups = sorted(groups, key=len, reverse=True)
    loads = [(0, i) for i in range(count)]
    heapify(loads)
    lists = [[] for _ in loads]
    for group in groups:
        size, i = loads[0]
        lists[i].append(group)
        heapreplace(loads, (size + len(group), i))
    rng = random.Random(LIST_SEED)
    for group_list in lists:
        rng.shuffle(group_list)
    return [list(chain.from_iterable(group_list)) for group_list in lists]


def first_seen(records, seen):
    for record in records:
        yield record._replace(repeat=record.text in seen)
        seen.add(record.text)


def slice_sessions(groups, budget):
    """Take a fixed prefix of the draw, cutting only between sessions."""
    total = 0
    for group in groups:
        yield group
        total += len(group)
        if total >= budget:
            break


class Cell(NamedTuple):
    phase: str
    work: str
    draw: str
    lists: list

    @property
    def name(self):
        return "-".join(part for part in (self.phase, self.draw, self.work) if part)


def input_sessions(folder, phase, draw, work):
    return sessions(folder / f"{phase}-{draw}-{work}.jsonl", draw, work)


def cells(folder, smoke):
    warm = defaultdict(list)
    for draw in DRAWS:
        for work in LISTS:
            for group in input_sessions(folder, "warm", draw, work):
                warm[draw, group[0].case["session"]].extend(group)
    warm_lists = partition(list(warm.values()), 16)
    seen = {record.text for rows in warm_lists for record in rows}
    yield Cell("warm", "", "", warm_lists)
    for draw in DRAWS:
        for work in LISTS:
            (records,) = partition(list(input_sessions(folder, "measure", draw, work)), 1)
            yield Cell("serial", work, draw, [list(first_seen(records, seen))])
    budgets = (1280, 128) if smoke else (80_000, 32_000)
    for draw in DRAWS:
        for work, budget in zip(LISTS, budgets):
            groups = list(slice_sessions(input_sessions(folder, "many", draw, work), budget))
            yield Cell("parallel", work, draw, partition(groups, CLIENTS))


def write_blob(cell, adapter, path):
    workload = [
        ({"name": f"{r.draw}/{r.work}/{r.case['kind']}/{r.bucket}"},
         (r.text, r.work != "finished"))
        for r in chain.from_iterable(cell.lists)
    ]
    lengths = list(map(len, cell.lists))
    _, _, examples = materialize_workload(workload, adapter, adapter.host, adapter.port, path,
                                          list_lengths=lengths)
    return {"sha256": file_sha256(path), "list_lengths": lengths,
            "representative_requests": examples}


def read_latencies(path):
    data = path.read_bytes()
    if len(data) % struct.calcsize("<Q"):
        raise ValueError(f"partial latency record in {path}")
    return (ns for ns, in struct.iter_unpack("<Q", data))


def percentiles(values, points=(.50, .95, .99)):
    if not values:
        return None
    ordered = sorted(values)
    return [ordered[math.ceil(p * len(ordered)) - 1] / 1e6 for p in points]


def summarize(cell, path, rep):
    records = list(chain.from_iterable(cell.lists))
    values = list(read_latencies(path))
    errors = values.count(0)
    if (len(values) != len(records) or rep["requests"] + errors != len(records)
            or rep["errors"] != errors):
        raise RuntimeError(f"{cell.name}: replay counts and latency samples disagree")
    summary = {key: rep[key] for key in ("errors", "elapsed_s", "server_cpu_s", "client_cpu_s", "all_busy")}
    summary["requests"] = len(records)
    summary["latency_ms"] = percentiles([ns for ns in values if ns], (.50, .99))
    timings = defaultdict(list)
    by_kind = defaultdict(list)
    for record, ns in zip(records, values):
        if not ns:
            continue
        scopes = ("all", "first-seen") if cell.phase == "serial" and not record.repeat else ("all",)
        for scope in scopes:
            by_kind[scope, record.case["kind"]].append(ns)
            if cell.phase != "serial":
                continue
            timings[scope, record.bucket].append(ns)
            timings[scope, "all"].append(ns)
            if record.typed >= 3:
                timings[scope, "3+"].append(ns)
    summary["by_kind"] = {
        scope: {kind: percentiles(ns) for (group, kind), ns in by_kind.items() if scope == group}
        for scope in ("all", "first-seen")
    }
    if cell.phase != "serial":
        return summary
    summary["repeated"] = sum(record.repeat for record in records) / len(records)
    summary["by_keys"] = {
        scope: [percentiles(timings[scope, key]) for key in KEYS]
        for scope in ("all", "first-seen")
    }
    return summary
