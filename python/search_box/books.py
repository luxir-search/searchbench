"""Build a shuffled JSONL corpus from four Open Library dumps."""
from collections import Counter
from contextlib import closing
import gzip
import json
import random
import sqlite3
from tempfile import TemporaryDirectory
from driver import file_sha256 as sha256


def rows(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rb") as source:
        for line in source:
            yield line.rstrip(b"\r\n").split(b"\t")


def jsonl(path):
    with path.open(encoding="utf-8") as source:
        yield from map(json.loads, source)


def line(value):
    return " ".join(value.split()) if isinstance(value, str) else ""


def work_rows(path, readers):
    for _, key, _, _, body in rows(path):
        views = readers.get(key)
        if not views:
            continue
        work = json.loads(body)
        title = line(work.get("title"))
        if title:
            authors = [entry.get("author") for entry in work.get("authors") or []
                       if isinstance(entry, dict)]
            keys = [entry.get("key") if isinstance(entry, dict) else entry for entry in authors]
            subjects = [line(s) for s in work.get("subjects") or [] if isinstance(s, str)]
            yield key, views, title, " ".join(k for k in keys if isinstance(k, str)), json.dumps(subjects)


def build(works, authors, reading_log, ratings, output, limit=1_000_000):
    readers = Counter(row[0] for path in (reading_log, ratings) for row in rows(path)
                      if row[0].startswith(b"/works/"))
    with TemporaryDirectory(dir=output.parent) as tmp, closing(sqlite3.connect(tmp + "/works.db")) as db:
        db.execute("PRAGMA journal_mode=OFF")  # This database is discarded on exit.
        db.execute("CREATE TABLE works (key BLOB UNIQUE, views INT, title TEXT, authors TEXT, subjects TEXT)")
        db.executemany("INSERT INTO works VALUES (?, ?, ?, ?, ?)", work_rows(works, readers))
        del readers
        db.execute("""CREATE TABLE selected AS SELECT views, title, authors, subjects FROM works
                      ORDER BY views DESC, key LIMIT ?""", (limit,))
        ids = [rowid for rowid, in db.execute("SELECT rowid FROM selected ORDER BY rowid")]
        if len(ids) != limit:
            raise ValueError(f"found {len(ids)} titled works with readers, expected {limit}")
        names = {key.encode(): "" for keys, in db.execute("SELECT authors FROM selected")
                 for key in keys.split()}
        for _, key, _, _, body in rows(authors):
            if key in names:
                names[key] = line(json.loads(body).get("name"))
        random.Random(24).shuffle(ids)
        with output.open("w", encoding="utf-8", newline="\n") as out:
            for i, rowid in enumerate(ids):
                views, title, keys, subjects = db.execute(
                    "SELECT * FROM selected WHERE rowid = ?", (rowid,)).fetchone()
                author = [names[k] for k in keys.encode().split() if names[k]]
                out.write(json.dumps(dict(id=str(i), title=title, author=author,
                                          subjects=json.loads(subjects), views=views), ensure_ascii=False) + "\n")
    print(f"{sha256(output)}  {output}")
