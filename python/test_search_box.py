"""Server-free checks for the search box workload."""
from contextlib import redirect_stdout
import hashlib
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import unittest

from search_box import books, report, score, texts, workload
from search_box.requests import SearchBoxAdapter


class SearchBoxTest(unittest.TestCase):
    def test_generated_texts(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            corpus = root / "books.jsonl"
            corpus.write_text("".join(
                json.dumps(dict(id=i, title=f"The Quiet Garden {i}", views=1)) + "\n"
                for i in range(96)), encoding="ascii")
            texts.generate(corpus, root, sessions=12, warmup=8, many=100)
            hashes = json.loads((root / "hashes.json").read_text(encoding="ascii"))
            digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest, "a22d07afaabd9a29e3afff83ec310a8b73a49ded98916e8fa8f921d3173dd98b")

            all_cells = list(workload.cells(root, smoke=True))
            warm, *measured = all_cells
            self.assertEqual(len(warm.lists), 16)
            self.assertEqual(len(measured), 10)
            assigned = {}
            for i, rows in enumerate(warm.lists):
                for row in rows:
                    key = row.draw, row.case["session"]
                    self.assertEqual(assigned.setdefault(key, i), i)
            seen = {row.text for rows in warm.lists for row in rows}
            for cell in measured[:6]:
                (rows,) = cell.lists
                for record in rows:
                    self.assertEqual(record.repeat, record.text in seen)
                    seen.add(record.text)

    def test_books_from_four_dumps(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            works, authors, reading, ratings, output = (root / name for name in
                                                        ("works", "authors", "reading", "ratings", "books"))
            works.write_text("".join(
                f"/type/work\t/works/{i}\t1\tdate\t" + json.dumps({
                    "title": f"Book {i}", "authors": [{"author": {"key": "/authors/a"}}],
                    "subjects": ["Nice   books"]}) + "\n" for i in (3, 2, 1)), encoding="ascii")
            authors.write_text('/type/author\t/authors/a\t1\tdate\t{"name":"A   Writer"}\n',
                               encoding="ascii")
            reading.write_text("/works/1\t/editions/1\n/works/2\t/editions/2\n", encoding="ascii")
            ratings.write_text("/works/1\t/editions/1\t5\n/works/3\t/editions/3\t3\n", encoding="ascii")
            books.build(works, authors, reading, ratings, output, limit=2)
            self.assertEqual(sorted(books.jsonl(output), key=lambda r: r["title"]), [
                {"id": "0", "title": "Book 1", "author": ["A Writer"],
                 "subjects": ["Nice books"], "views": 2},
                {"id": "1", "title": "Book 2", "author": ["A Writer"],
                 "subjects": ["Nice books"], "views": 1},
            ])

    def test_lists_balance_whole_ordered_sessions(self):
        groups = [[(session, key) for key in range(session % 8 + 1)] for session in range(112)]
        lists = workload.partition(groups, 16)
        self.assertEqual(lists, workload.partition(groups, 16))
        self.assertCountEqual([record for group in lists for record in group],
                              [record for group in groups for record in group])
        self.assertLessEqual(max(map(len, lists)) - min(map(len, lists)), 8)
        for group in groups:
            containing = [rows for rows in lists if group[0] in rows]
            self.assertEqual(len(containing), 1)
            rows = containing[0]
            start = rows.index(group[0])
            self.assertEqual(rows[start:start + len(group)], group)

    def test_sbwl_round_trip(self):
        adapter = SearchBoxAdapter("typesense", "cached")
        case = {"kind": "right"}
        rows = [[workload.Record("readers", "typing", case, "t", 1),
                 workload.Record("readers", "typing", case, "th", 2)],
                [workload.Record("alike", "typing", case, "a", 1)]]
        cell = workload.Cell("warm", "", "", rows)
        with TemporaryDirectory() as tmp:
            blob = Path(tmp) / "case.sbwl"
            workload.write_blob(cell, adapter, blob)
            data = BytesIO(blob.read_bytes())
            self.assertEqual(struct.unpack("<4sIIH", data.read(14)), (b"SBWL", 3, 3, 3))
            labels = [data.read(struct.unpack("<H", data.read(2))[0]).decode() for _ in range(3)]
            self.assertEqual(struct.unpack("<III", data.read(12)), (2, 2, 1))
            for expected in rows[0] + rows[1]:
                length, bucket = struct.unpack("<IH", data.read(6))
                label = f"{expected.draw}/{expected.work}/right/{expected.bucket}"
                self.assertEqual(labels[bucket], label)
                wire = data.read(length)
                request = adapter.build({"name": label}, (expected.text, True))
                self.assertEqual(wire, adapter.wire_bytes(request, adapter.host, adapter.port))
                self.assertIn(b"use_cache=true", wire)
            self.assertEqual(data.read(), b"")
            binary = os.environ.get("SEARCHBENCH_DRIVER")
            if binary:
                cpu = str(min(os.sched_getaffinity(0)))
                check = subprocess.run(
                    [binary, "--workload", str(blob), "--host", "127.0.0.1", "--port", "9204",
                     "--concurrency", "3", "--client-cores", cpu, "--server-pid", str(os.getpid()),
                     "--lists", "--repetitions", "1", "--warmup-seconds", "0", "--timeout", "1",
                     "--out", str(blob.with_suffix(".json"))],
                    capture_output=True, text=True, timeout=5)
                self.assertEqual(check.returncode, 2)
                self.assertIn("the workload has 2 lists", check.stderr)

    def test_typed_error_is_no_error(self):
        pages = {"luxir": b'{"docs":[{"id":"1"}]}', "meilisearch": b'{"hits":[{"id":"1"}],"query":"error"}',
                 "typesense": b'{"hits":[],"request_params":{"first_q":"error","q":"error"}}'}
        def fails(engine, page):
            return any((marker in page) == (kind == "present")
                       for kind, marker in SearchBoxAdapter(engine, "documented").fail_rules("search"))
        for engine, page in pages.items():
            self.assertFalse(fails(engine, page))
            self.assertTrue(fails(engine, b'{"message":"no such index"}'))
        self.assertTrue(fails("luxir", pages["luxir"] + b'\n{"error":{"kind":"internal"}}'))

    def test_scores_and_pooled_percentiles(self):
        case = {"text": "graden", "session": 1, "kind": "swapped letters",
                "mistake": 3, "want": ["8", "9"]}
        hit = {"ids": ["10", "9", "8"], "status": 200, "cutoff": False}
        records = [workload.Record("alike", "mistyped", case, text, len(text), i < 2)
                   for i, text in enumerate(("g", "gr", "gra", "grad", "grade", "graden"))]
        before, recovered = (score.score(records[i], hit) for i in (1, 3))
        self.assertEqual(recovered["rank"], 2)
        self.assertEqual(report.recovery([before, recovered]), (True, .5))
        self.assertEqual(report.recovery([before]), (False, 0))
        self.assertAlmostEqual(report.wilson(0, 10)[1], .2775328)
        self.assertAlmostEqual(report.wilson(10, 10)[0], .7224672)

        cell = workload.Cell("serial", "mistyped", "alike", [records])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "requests.ns"
            path.write_bytes(struct.pack("<6Q", 1_000_000, 2_000_000, 7_000_000,
                                         4_000_000, 0, 8_000_000))
            rep = dict(requests=5, errors=1, elapsed_s=1, server_cpu_s=.5, client_cpu_s=.25,
                       all_busy={"requests": 6, "elapsed_s": 1})
            summary = workload.summarize(cell, path, rep)
        self.assertEqual(summary["by_keys"]["all"][-2:], [[7, 8, 8], [4, 8, 8]])
        self.assertEqual(summary["by_keys"]["first-seen"][-1], [7, 8, 8])
        self.assertEqual(summary["by_kind"]["all"]["swapped letters"], [4, 8, 8])
        self.assertEqual(summary["repeated"], 2 / 6)


if __name__ == "__main__":
    unittest.main()
