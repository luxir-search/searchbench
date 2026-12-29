"""Prepare inputs and run the search box benchmark."""

import argparse
from datetime import datetime, timezone
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from types import SimpleNamespace

from adapters import make_adapter
from controls import control_mismatches, record_health_control
from cpu_layout import current_cpu_sets, format_cpu_list, parse_cpu_list
from driver import (file_sha256, git_dirty, git_head_at, host_config, process_startup_config,
                    replay_binary, run_replay, server_session, source_file_config)
from installs import load_versions
from network_namespace import network_namespace
from query_cache import observed_query_cache
from results_io import load_result, write_context
from sampler import ProcSampler, process_cpu_s, process_rss_kb
from topology_probe import assert_quiescent_topology, index_topology

from . import books, feed, report, restart, score, texts, workload
from .requests import ROWS, SearchBoxAdapter, run_label

ROOT = Path(__file__).resolve().parents[2]
DUMPS = ("works", "authors", "reading_log", "ratings")
CLIENT_THREADS = 4
LUXIR_ADMIN = 2  # the default admin port is this far above the search port
ROW_ERRORS = (OSError, RuntimeError, ValueError, KeyError, HTTPException,
              subprocess.SubprocessError)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="ascii")


def prepare(args):
    work = args.work.resolve()
    work.mkdir(parents=True)
    dumps = [getattr(args, name).resolve(strict=True) for name in DUMPS]
    limit, sessions, warm, many = (20_000, 12, 8, 100) if args.smoke else (1_000_000, 1000, 100, 400_000)
    corpus = work / "books.jsonl"
    books.build(*dumps, corpus, limit)
    texts.generate(corpus, work / "texts", sessions, warm, many)
    feed.prepare_luxir(corpus, work / "books-luxir.jsonl")
    write_json(work / "inputs.json", {
        "smoke": args.smoke, "documents": limit,
        "dumps": {name: source_file_config(path) for name, path in zip(DUMPS, dumps)},
        "files": {"books-luxir.jsonl": file_sha256(work / "books-luxir.jsonl"),
                  **json.loads((work / "texts/hashes.json").read_text(encoding="ascii"))},
    })


def verify_inputs(work):
    inputs = json.loads((work / "inputs.json").read_text(encoding="ascii"))
    names = {"books.jsonl", "books-luxir.jsonl"}
    names.update(f"{phase}-{draw}-{kind}.jsonl" for phase, kinds in texts.PHASES.items()
                 for draw in texts.DRAWS for kind in kinds)
    if inputs["files"].keys() != names:
        raise ValueError("prepared input manifest has missing or unexpected files")
    for name, digest in inputs["files"].items():
        path = (work if name.startswith("books") else work / "texts") / name
        if file_sha256(path) != digest:
            raise ValueError(f"prepared input has changed: {path}")
    return inputs


def cpu_split():
    server, client = current_cpu_sets()
    allowed = os.sched_getaffinity(0)
    split = {}
    for role, default in (("server", server), ("client", client)):
        variable = role.upper() + "_CORES"
        cpus = parse_cpu_list(os.environ.get(variable) or format_cpu_list(default))
        if not cpus or not cpus <= allowed:
            raise ValueError(f"{variable} must name CPUs within the current affinity mask")
        split[role] = os.environ[variable] = format_cpu_list(cpus)
    if len(allowed) > 1 and parse_cpu_list(split["server"]) & parse_cpu_list(split["client"]):
        raise ValueError("SERVER_CORES and CLIENT_CORES must be disjoint")
    split["client_allowed_before"] = sorted(allowed)
    split["client_allowed_after"] = sorted(parse_cpu_list(split["client"]))
    return split


def wait_quiet(pid, timeout):
    started = previous = time.monotonic()
    before, quiet_since = process_cpu_s(pid), started
    while previous - started < timeout:
        time.sleep(1)
        now, current = time.monotonic(), process_cpu_s(pid)
        if current - before >= .05 * (now - previous):
            quiet_since = now
        if now - quiet_since >= 5:
            return now - started, "quiet"
        previous, before = now, current
    return previous - started, "timeout"


def disk_bytes(data):
    sizes = {}
    for path in data.rglob("*"):
        info = path.lstat()
        if stat.S_ISREG(info.st_mode):
            sizes[info.st_dev, info.st_ino] = info.st_blocks * 512
    return sum(sizes.values())


def server_version(adapter, releases):
    with adapter.connection() as conn:
        version = adapter.api(conn, "GET", adapter.spec["version_path"])
    actual = version.get("pkgVersion", version.get("version"))
    if not isinstance(actual, str) or not actual:
        raise RuntimeError(f"{adapter.engine} did not report a version: {version}")
    if adapter.engine in releases:
        expected = releases[adapter.engine]["version"]
        if actual != expected:
            raise RuntimeError(f"{adapter.engine} serves {actual}, expected {expected}")
    return version


def replay_cells(cells, blobs, directory, adapter, pid, split, source, meta):
    for cell, blob in zip(cells, blobs):
        count = len(cell.lists)
        args = SimpleNamespace(host=adapter.host, port=adapter.port, concurrency=count,
                               threads=min(count, CLIENT_THREADS, len(split["client_allowed_after"])),
                               client_cores=split["client"], timeout=60, server_pid=pid)
        latency = directory / f"{cell.name}.ns" if cell.phase != "warm" else None
        print(f"{meta['run']} {cell.name}", flush=True)
        output = directory / f"{cell.name}.json"
        raw = run_replay(ROOT, args, adapter, "search", blob, output, lists=True,
                         latencies=latency, executable=source)
        if raw["lists"] != count or raw["warmup"] is not None:
            raise RuntimeError(f"{cell.name}: unexpected replay mode")
        (rep,) = raw["repetitions"]
        if rep["requests"] + rep["errors"] != sum(map(len, cell.lists)):
            raise RuntimeError(f"{cell.name}: replay did not attempt every request")
        window = rep["all_busy"]
        if (not 0 < window["requests"] <= rep["requests"]
                or not 0 < window["elapsed_s"] <= rep["elapsed_s"]):
            raise RuntimeError(f"{cell.name}: invalid all-busy window")
        if latency is None:
            if rep["errors"]:
                raise RuntimeError(f"warm-up failed. See {output}")
            output.unlink()
            continue
        meta["cells"].append({"phase": cell.phase, "work": cell.work, "draw": cell.draw,
                              "created_at_utc": timestamp(),
                              **workload.summarize(cell, latency, rep)})


def health_control(directory, context, meta, adapter, pid, split):
    if record_health_control("luxir", pid, adapter.port, directory, server_cores=split["server"]):
        raise RuntimeError("Luxir health control failed")
    (path,) = (directory / "controls").glob("luxir-HEALTH*.json")
    control = load_result(path)
    qps = control.get("aggregate", {}).get("repetition_qps_median")
    mismatches = control_mismatches(control, [{**context, **cell} for cell in meta["cells"]])
    if not qps or not math.isfinite(qps) or qps <= 0 or mismatches:
        raise RuntimeError("invalid Luxir health control: " + ", ".join(mismatches))
    meta["health_qps"] = qps


def run_row(args, adapter, directory, inputs, split, context, cells):
    engine = adapter.engine
    directory.mkdir()
    meta = {"run": run_label(engine, adapter.setting), "date": timestamp(),
            "timed_queries": bool(cells), "cells": [],
            "load": {"expected": inputs["documents"], "errors": []}}
    row_context = {**context, "engine": engine, "settings": {
        "index": adapter.mode["index"], "search": adapter.search,
        "finished": adapter.mode.get("finished"), "finished_suffix": adapter.mode.get("finished_suffix"),
        "response_cache": "on" if adapter.setting == "cached" else None,
        "settings_file": source_file_config(adapter.path),
    }}
    data = directory / "data" / engine / "search-box"
    env = {**os.environ, "SEARCHBENCH_DATASET": data.name,
           "SEARCHBENCH_DATA_ROOT": str(directory / "data"),
           "SEARCHBENCH_SERVER_LOG": str(directory / "server.log"),
           "SEARCHBENCH_LUXIR_DEFAULTS": "1", "LUXIR_EXTRA_ARGS": ""}
    print(f"{meta['run']} preparing workloads", flush=True)
    blobs = [directory / f"{cell.name}.sbwl" for cell in cells]
    sampler = None
    starting = False
    try:
        meta["workloads"] = {cell.name: workload.write_blob(cell, adapter, path)
                             for cell, path in zip(cells, blobs)}
        print(f"{meta['run']} starting and loading", flush=True)
        starting = True
        pid = int(subprocess.check_output([ROOT / "scripts" / f"start-{engine}.sh"],
                                          text=True, env=env))
        row_context["host"] = host_config(pid)
        if network_namespace(pid) != network_namespace():
            raise RuntimeError(f"{engine} started outside the campaign network namespace")
        actual_cpus = format_cpu_list(os.sched_getaffinity(pid))
        if actual_cpus != split["server"]:
            raise RuntimeError(f"{engine} started on CPUs {actual_cpus}, expected {split['server']}")
        row_context["server_session"] = server_session(pid)
        startup = process_startup_config(engine, pid)
        row_context["engine_config"] = {
            "startup": startup, "binary": startup["executable"],
            "binary_sha256": file_sha256(f"/proc/{pid}/exe"),
            "observed_cpus_allowed_list": actual_cpus,
        }
        if cells:
            sampler = ProcSampler(pid, str(directory / "memory.csv"))
            sampler.start()
        version = server_version(adapter, load_versions())
        row_context["engine_config"]["version"] = version.get("pkgVersion", version.get("version"))
        meta["version"] = version
        corpus = args.work / ("books-luxir.jsonl" if engine == "luxir" else "books.jsonl")
        try:
            feed.load(adapter, corpus, inputs["documents"], str(inputs["documents"] - 1),
                      pid, meta["load"])
        except ROW_ERRORS as error:
            meta["load"]["errors"].append(str(error))
            raise
        if cells:
            if engine == "luxir":
                cache = observed_query_cache(engine, adapter.host, adapter.port + LUXIR_ADMIN, "books")
                row_context["engine_config"]["query_cache"] = cache
                if cache != "on":
                    raise RuntimeError(f"the Luxir query cache is {cache or 'unknown'}, not on")
            print(f"{meta['run']} waiting for quiet", flush=True)
            meta["quiet_s"], meta["quiet_status"] = wait_quiet(pid, 30 if args.smoke else 600)
            if meta["quiet_status"] != "quiet":
                raise RuntimeError("server did not become quiet")
            if engine == "luxir":
                topology = index_topology(make_adapter("luxir", "books"), adapter.host,
                                          adapter.port + LUXIR_ADMIN, timeout=60)
                row_context["index_topology"] = topology
                assert_quiescent_topology(topology, expected_segments=1)
                if topology["live_docs"] != inputs["documents"] or topology["deleted_docs"]:
                    raise RuntimeError("Luxir segment counts differ from the books corpus")
            replay_cells(cells, blobs, directory, adapter, pid, split,
                         context["source_files"]["replay_driver"], meta)
            meta["rest_s"] = 8 if args.smoke else 60
            print(f"{meta['run']} resting for {meta['rest_s']} seconds", flush=True)
            time.sleep(meta["rest_s"])
            meta["idle_kib"] = process_rss_kb(pid)
            meta["disk_bytes"] = disk_bytes(data)
            meta["memory"] = memory = sampler.stop()
            sampler = None
            meta["peak_kib"] = memory["peak_rss_kb"]
            if memory["error"] or not memory["samples"]:
                raise RuntimeError(f"memory sampling failed: {memory['error']}")
            if engine == "luxir" and not args.smoke:
                health_control(directory, row_context, meta, adapter, pid, split)
        if not args.no_relevance:
            print(f"{meta['run']} relevance", flush=True)
            meta["relevance"] = score.measure(adapter, args.work / "texts", directory / "relevance.jsonl")
    except ROW_ERRORS as error:
        meta["error"] = str(error)
        print(f"{meta['run']}: {error}", file=sys.stderr, flush=True)
    finally:
        if sampler:
            meta["memory"] = sampler.stop()
            meta["peak_kib"] = meta["memory"]["peak_rss_kb"]
        try:
            if starting:
                subprocess.run([ROOT / "scripts" / f"stop-{engine}.sh"], check=True, env=env)
        except subprocess.CalledProcessError as error:
            meta["error"] = f"shutdown failed: {error}"
            raise
        finally:
            meta["context"] = write_context(directory, engine, row_context)
            write_json(directory / "run.json", meta)
    return bool(meta.get("error") or any(cell["errors"] for cell in meta["cells"])
                or meta.get("relevance", {}).get("errors"))


def restart_row(adapter, directory):
    label = run_label(adapter.engine, adapter.setting)
    print(f"{label} restarting", flush=True)
    try:
        restart.measure(adapter, directory)
        return False
    except ROW_ERRORS as error:
        print(f"{label} restart: {error}", file=sys.stderr, flush=True)
        return True


def restart_rows(results):
    require_isolation()
    rows = {run_label(engine, setting): (engine, setting) for engine in ROWS for setting in ROWS[engine]}
    return int(any([restart_row(SearchBoxAdapter(*rows[load_result(path)["run"]]), path.parent)
                    for path in sorted(results.glob("*/run.json"))]))


def selected_rows(engines, settings):
    result = [(engine, setting) for engine in engines for setting in ROWS[engine]
              if settings is None or setting in settings]
    if not result:
        raise ValueError("no rows match the engine and setting selection")
    return result


def require_isolation():
    if (os.environ.get("SEARCHBENCH_NETWORK_MODE") != "isolated-loopback"
            or os.environ.get("SEARCHBENCH_NETWORK_NAMESPACE") != network_namespace()):
        raise ValueError("run the campaign through scripts/run-isolated.sh")


def campaign(args):
    require_isolation()
    if next((ROOT / "run").glob("*.pid"), None):
        raise ValueError("stop the existing Searchbench engines before starting this campaign")
    args.work = args.work.resolve()
    inputs = verify_inputs(args.work)
    if args.smoke != inputs["smoke"]:
        raise ValueError("--smoke must match the prepared inputs")
    rows = selected_rows(args.engines, args.settings)
    split = cpu_split()
    cells = [] if args.relevance_only else list(workload.cells(args.work / "texts", args.smoke))
    if (cells and not args.smoke and any(engine == "luxir" for engine, _ in rows)
            and len(split["client_allowed_after"]) < 4):
        raise ValueError("the Luxir health control requires at least four CLIENT_CORES")
    source_files = {"replay_driver": source_file_config(replay_binary(ROOT))} if cells else {}
    context = {"inputs": inputs, "core_split": split, "source_files": source_files, "host": host_config(),
               "harness": {"version": git_head_at(ROOT), "version_dirty": git_dirty(ROOT)},
               "list_seed": workload.LIST_SEED}
    os.sched_setaffinity(0, split["client_allowed_after"])
    output = args.results.resolve()
    output.mkdir(parents=True)
    failed = False
    try:
        for index, (engine, setting) in enumerate(rows, 1):
            adapter = SearchBoxAdapter(engine, setting)
            directory = output / f"{index:02d}-{engine}-{setting}"
            row_failed = run_row(args, adapter, directory, inputs, split, context, cells)
            if cells and not row_failed and not args.no_relevance:
                row_failed = restart_row(adapter, directory)
            failed |= row_failed
    finally:
        if list(output.glob("*/run.json")):
            render(output, args.work / "books.jsonl")
    return int(failed)


def render(output, corpus):
    with (output / "REPORT.md").open("w", encoding="ascii", errors="xmlcharrefreplace") as out:
        report.render(output, out, corpus)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    prep = modes.add_parser("prepare", help="build books and texts before entering the namespace")
    prep.add_argument("--work", type=Path, required=True)
    prep.add_argument("--smoke", action="store_true")
    for name in DUMPS:
        prep.add_argument("--" + name.replace("_", "-"), type=Path, required=True)

    run = modes.add_parser("run", help="start, load, measure, and stop each selected row")
    run.add_argument("--work", type=Path, required=True)
    run.add_argument("--results", type=Path, required=True)
    run.add_argument("-e", "--engines", type=lambda value: value.split(","), default=tuple(ROWS))
    run.add_argument("-s", "--settings", type=lambda value: value.split(","))
    run.add_argument("--smoke", action="store_true")
    relevance = run.add_mutually_exclusive_group()
    relevance.add_argument("--no-relevance", action="store_true")
    relevance.add_argument("--relevance-only", action="store_true")

    again = modes.add_parser("restart", help="time a new start of each server in a results directory")
    again.add_argument("--results", type=Path, required=True)

    board = modes.add_parser("report", help="render an existing results directory")
    board.add_argument("--results", type=Path, required=True)
    board.add_argument("--work", type=Path)

    args = parser.parse_args()
    try:
        if args.mode == "prepare":
            prepare(args)
        elif args.mode == "run":
            if (set(args.engines) - ROWS.keys() or len(set(args.engines)) != len(args.engines)
                    or set(args.settings or ()) - {setting for group in ROWS.values() for setting in group}):
                parser.error("select known engines once and use documented, inline, tuned, or cached settings")
            return campaign(args)
        elif args.mode == "restart":
            return restart_rows(args.results.resolve())
        else:
            render(args.results, args.work / "books.jsonl" if args.work else None)
    except ROW_ERRORS as error:
        print(f"search box: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
