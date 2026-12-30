"""Render native replay timing, untimed relevance, and resources as Markdown."""
from collections import Counter, defaultdict
import csv
from html import escape
from itertools import groupby
import math
from statistics import mean, median

from controls import health_control_lines
from results_io import load_result
from .books import jsonl, sha256
from .texts import DRAWS, KINDS, LETTER, LISTS
from .workload import CLIENTS, KEYS

EXAMPLE_RUNS = ("luxir/documented/inline", "meilisearch/documented", "meilisearch/tuned",
                "typesense/documented", "typesense/tuned")
EXAMPLE_GROUPS = (("Luxir only", 5), ("Luxir wrong", 3))
DASH = "-"


def wilson(hits, n):
    if not n:
        return None
    p, z = hits / n, 1.959963984540054
    weight = 1 + z * z / n
    middle = (p + z * z / (2 * n)) / weight
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / weight
    return max(0, middle - radius), min(1, middle + radius)


def interval(hits, n):
    if not n:
        return DASH
    low, high = wilson(hits, n)
    return f"{hits / n:.1%} [{low:.1%}, {high:.1%}]"


def latency(ms):
    return " / ".join(f"{x:.{2 if x < 10 else 1}f}" for x in ms) if ms else DASH


def recovery(rows):
    for row in rows:
        if row["after_mistake"] and (row["rank"] or 99) <= 5:
            return True, row["left"] / row["from_mistake"]
    return False, 0.0


def table(out, title, headers, rows, level=2):
    print(f"{'#' * level} {title}\n", file=out)
    for row in (headers, ("---",) * len(headers), *rows):
        print("| " + " | ".join(map(str, row)) + " |", file=out)
    print(file=out)


def paired(out, title, headers, data, level=2):
    if data:
        table(out, title, (*headers, *DRAWS),
              [(*row, *(values.get(draw, DASH) for draw in DRAWS)) for row, values in data.items()], level)


def count_errors(row, counts):
    status, error, cutoff = row["status"], row.get("error") is not None, row["cutoff"]
    page = status == 200 and not error
    counts["http"] += status is not None and status != 200
    counts["other"] += status is None or (status == 200 and bool(error))
    counts["cutoff"] += cutoff is True
    counts["unknown"] += page and cutoff is None
    counts["short"] += page and row["page"] < 10


def summarize_relevance(label, rows, tables, examples):
    for (work, draw), group in groupby(rows, key=lambda r: (r["workload"], r["draw"])):
        counts, ranks, recoveries = Counter(), defaultdict(list), {}
        for row in group:
            counts["total"] += 1
            count_errors(row, counts)
            if work == "finished":
                ranks[row["kind"]].append(row["rank"] or 99)
            if work == "mistyped":
                key = row["kind"], row["session"]
                if not recoveries.get(key, (False, 0))[0]:
                    recoveries[key] = recovery((row,))
            if examples is not None and draw == "readers" and work == "finished":
                examples.setdefault((row["kind"], row["text"]), row)
        keys = ("total", "http", "other", "cutoff", "unknown", "short")
        tables["relevance_flags"][label, work][draw] = tuple(counts[k] for k in keys)
        for kind in KINDS if work == "finished" else ():
            values = ranks[kind]
            one, five = (interval(sum(rank <= k for rank in values), len(values)) for k in (1, 5))
            tables["finished"][label, kind][draw] = f"{len(values)} / {one} / {five}"
        if work == "mistyped":
            by_kind = defaultdict(list)
            for (kind, _), result in recoveries.items():
                by_kind[kind].append(result)
                by_kind["all"].append(result)
            for kind in ("all", *LETTER):
                values = by_kind[kind]
                found = interval(sum(hit for hit, _ in values), len(values))
                saved = f"{mean(share for _, share in values):.1%}" if values else DASH
                tables["mistyped"][label, kind][draw] = f"{len(values)} / {found} / {saved}"


def summarize_timing(meta, tables):
    label = meta["run"]
    for cell in meta.get("cells", []):
        phase, work, draw = (cell[key] for key in ("phase", "work", "draw"))
        n, errors = cell["requests"], cell["errors"]
        tables["cpu"][label, work, phase][draw] = f"{1000 * cell['server_cpu_s'] / n:.3f}"
        if phase == "parallel":
            window = cell["all_busy"]
            rate = window["requests"] / window["elapsed_s"]
            good = DASH if errors else f"{rate:.1f}"
            tables["parallel"][label, work][draw] = (
                f"{window['elapsed_s']:.2f} / {rate:.1f} / {good} / {latency(cell['latency_ms'])}")
            tail = n - window["requests"]
        else:
            tail = 0
            tables["repeat"][work, draw][label] = cell["repeated"]
            for scope, by_keys in cell["by_keys"].items():
                tables["latency"][scope, work, draw][label] = [latency(ms) for ms in by_keys]
        tables["timing_flags"][label, work, phase][draw] = n, errors, tail


def example_groups(examples):
    """By kind and group: the cases on which only Luxir, or another run but not Luxir, has the book first."""
    groups = defaultdict(list)
    for key in set.intersection(*(set(examples[run]) for run in EXAMPLE_RUNS)):
        rows = [examples[run][key] for run in EXAMPLE_RUNS]
        if any(r["status"] != 200 or r.get("error") or r["cutoff"] is True for r in rows):
            continue
        luxir, *others = [r["rank"] == 1 for r in rows]
        if luxir != any(others):
            groups[key[0], luxir].append((key[1], rows))
    return groups


def show_examples(out, corpus, examples):
    print("## Example results\n", file=out)
    if not all(run in examples for run in EXAMPLE_RUNS):
        print("Examples require the runs " + ", ".join(EXAMPLE_RUNS) + ".\n", file=out)
        return
    groups = example_groups(examples)
    shown = {doc for group in groups.values() for _, rows in group
             for doc in (rows[0]["wanted"], *(r["ids"][0] for r in rows if r["ids"]))}
    books = {str(b["id"]): b for b in jsonl(corpus) if str(b["id"]) in shown}

    def cell(doc, rank=None):
        book = books[doc]
        title = escape(book["title"]).replace("|", "&#124;")
        return f"{title} ({book['views']})" + (f", wanted at {rank}" if rank else "")

    print("From the finished queries of the readers draw, for every kind of text: the five whose wanted book has "
          "the most readers of those on which only Luxir has it first, and the three of those on which Luxir does "
          "not and another run does. Each cell shows the first result with its number of readers, and the "
          "place of the wanted book if it is on the page.\n", file=out)
    for won, (name, size) in zip((True, False), EXAMPLE_GROUPS):
        table_rows = []
        for kind in KINDS:
            group = sorted(groups[kind, won], key=lambda case: (-books[case[1][0]["wanted"]]["views"], case[0]))
            for text, rows in group[:size]:
                table_rows.append((f"{kind} ({len(group)})", text, cell(rows[0]["wanted"]),
                                   *(cell(r["ids"][0], r["rank"]) if r["ids"] else DASH for r in rows)))
        table(out, name, ("Text (cases)", "Typed", "Wanted (readers)", *EXAMPLE_RUNS), table_rows, level=3)


def starts(path):
    if not path.exists():
        return DASH
    return f"{median(load_result(path)['restart_s']):.2f}"


def rss(meta, key):
    values = meta.get(key) or {}
    return " / ".join(f"{values[k] * 1024 / 1e6:.1f}" if k in values else DASH
                      for k in ("VmRSS", "RssAnon", "RssFile", "RssShmem"))


def header(out, manifests):
    first = manifests[0]
    host = first.get("host") or {}
    cores = first.get("core_split") or {}
    versions = []
    for run in manifests:
        v = run.get("version", {})
        versions.append(f"{run['run'].split('/')[0]} {v.get('pkgVersion', v.get('version', 'unavailable'))}")
    print("# Search box benchmark\n", file=out)
    if host:
        print(f"**Host** {host['hostname']}, {host['cpu_count']} logical CPUs, {host['platform']}. "
              f"**Network** {host['network']['mode']}.  ", file=out)
    print(f"**Date (UTC)** {first['date'][:10]}. **Books** {first['load']['expected']}.  ", file=out)
    if cores:
        print(f"**Server CPUs** {cores['server']}. **Client CPUs** {cores['client']}.  ", file=out)
    print("**Versions** " + ", ".join(dict.fromkeys(versions)) + "\n", file=out)


def peaks(path, meta):
    """The highest memory until the server was quiet after loading, and from then on."""
    if not path.exists() or "quiet_s" not in meta:
        return DASH, DASH
    split = meta["load"]["seconds"] + meta["quiet_s"]
    highest = [None, None]
    with path.open(encoding="ascii") as rows:
        for row in csv.DictReader(rows):
            kib = {name: int(row[name + "_kb"]) for name in ("VmRSS", "RssAnon", "RssFile", "RssShmem")}
            part = float(row["elapsed_s"]) >= split
            if not highest[part] or kib["VmRSS"] > highest[part]["VmRSS"]:
                highest[part] = kib
    return tuple(rss({"peak": kib}, "peak") if kib else DASH for kib in highest)


def render(directory, out, corpus=None):
    files = sorted(directory.glob("*/run.json"))
    if not files:
        raise ValueError("no run manifests in the results directory")
    manifests = [load_result(path) for path in files]
    hashes = manifests[0]["inputs"]["files"]
    if any(meta["inputs"]["files"] != hashes for meta in manifests):
        raise ValueError("results use different benchmark inputs")
    if corpus and sha256(corpus) != hashes["books.jsonl"]:
        raise ValueError("example corpus differs from the measured corpus")
    tables = defaultdict(lambda: defaultdict(dict))
    resources, examples = [], {}
    for meta, path in zip(manifests, files):
        requests = path.with_name("relevance.jsonl")
        label = meta["run"]
        summarize_timing(meta, tables)
        if "relevance" in meta:
            cases = examples.setdefault(label, {}) if corpus and label in EXAMPLE_RUNS else None
            summarize_relevance(label, jsonl(requests), tables, cases)
        load = meta["load"]
        elapsed = f"{load['seconds']:.2f}" if "seconds" in load else DASH
        compact = f"{load['compact_s']:.2f}" if "compact_s" in load else DASH
        cpu = f"{load['cpu_s']:.2f}" if "cpu_s" in load else DASH
        quiet = f"{meta['quiet_s']:.0f} ({meta['quiet_status']})" if "quiet_s" in meta else DASH
        disk = f"{meta['disk_bytes'] / 1e6:.1f}" if "disk_bytes" in meta else DASH
        last = {True: "yes", False: "no"}.get(load.get("last_visible"), DASH)
        resources.append((label, f"{load.get('loaded', DASH)} / {load['expected']}", last, elapsed, compact, cpu,
                          quiet, *peaks(path.with_name("memory.csv"), meta), rss(meta, "idle_kib"), disk, starts(path.with_name("restart.json"))))

    header(out, manifests)
    if tables["latency"]:
        print("## Single-client latency (p50 / p95 / p99 ms)\n", file=out)
    for scope, scope_label in (("first-seen", "First-seen"), ("all", "All requests")):
        for work in LISTS:
            for draw in DRAWS:
                data = tables["latency"][scope, work, draw]
                if not data:
                    continue
                shares = tables["repeat"][work, draw].values()
                low, high = min(shares), max(shares)
                repeated = f"{low:.1%}" if low == high else f"{low:.1%} to {high:.1%}"
                table(out, f"{scope_label} / {work} / {draw} ({repeated} repeated)", ("Run", *KEYS),
                      [(label, *cells) for label, cells in data.items()], level=3)
    paired(out, f"{CLIENTS} clients (all-busy elapsed / attempts per s / successful per s / whole-run p50 / p99 ms)",
           ("Run", "List"), tables["parallel"])
    paired(out, "Server CPU ms per attempt", ("Run", "List", "Phase"), tables["cpu"])
    paired(out, "Finished titles (n / first / top five with 95% Wilson intervals)",
           ("Run", "Text"), tables["finished"])
    paired(out, "Typing with a mistake (n / ever in top five with 95% Wilson interval / mean keys saved)",
           ("Run", "Mistake"), tables["mistyped"])
    table(out, "Resources (MB, RSS total / anonymous / file / shared)",
          ("Run", "Loaded / expected", "Last visible", "Load s", "Compact s", "Load CPU s",
           "Quiet wait s", "Peak RSS indexing", "Peak RSS searching", "Rested RSS", "Disk", "Restart s"),
          resources)
    if examples:
        show_examples(out, corpus, examples)
    for meta, path in zip(manifests, files):
        if meta.get("timed_queries") and not meta["inputs"]["smoke"] and meta["engine"] == "luxir":
            print(f"## Transport control for {meta['run']}\n", file=out)
            query_contexts = [{**meta, **cell} for cell in meta["cells"]]
            print("\n".join(health_control_lines(path.parent, queries=query_contexts)), file=out)
            print(file=out)
    print("## Errors and request flags\n", file=out)
    for name, title, headers in (
        ("timing_flags", "Replay total / failed / completed after the all-busy window",
         ("Run", "List", "Phase")),
        ("relevance_flags", "Relevance total / non-200 / transport or decode / cut off / cutoff unknown / short page",
         ("Run", "List")),
    ):
        flags = {key: {draw: " / ".join(map(str, counts)) for draw, counts in values.items()}
                 for key, values in tables[name].items()}
        paired(out, title, headers, flags, level=3)
    for meta in manifests:
        label, failures = meta["run"], len(meta["load"]["errors"])
        if failures or meta.get("error"):
            print(f"- {label} failed. See its run.json.", file=out)
