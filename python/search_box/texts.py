"""Draw book sessions and make typing and finished-title lists."""
from itertools import accumulate
import json
import random
import re
import string
import unicodedata

from .books import jsonl
from driver import file_sha256 as sha256

DRAWS = ("readers", "alike")
LISTS = ("typing", "finished", "mistyped")
PHASES = {"measure": LISTS, "warm": LISTS, "many": LISTS[:2]}
LETTER = ("missing letter", "doubled letter", "added letter", "wrong letter", "swapped letters")
AUTHOR = ("title and last name", "full name and title")
KINDS = ("right", *LETTER, "missing word", "extra word", "joined words", "split word", *AUTHOR)
SIMPLE = re.compile(r"""[A-Za-z0-9 .,!?;:'"()&/\-]{1,50}""")
NAME = re.compile(r"[a-z]+( [a-z]+){1,2}")
KEYS = {c: (4 * x + offset, y)
        for y, (row, offset) in enumerate(zip(("qwertyuiop", "asdfghjkl", "zxcvbnm"), (0, 1, 3)))
        for x, c in enumerate(row)}
NEIGHBORS = {c: [k for k, (a, b) in KEYS.items() if k != c and abs(a - x) <= 4 and abs(b - y) <= 1]
             for c, (x, y) in KEYS.items()}


def title_key(title):
    folded = unicodedata.normalize("NFKD", title.casefold())
    return " ".join("".join(c if c.isalnum() else " " for c in folded
                            if c not in ".'\u2018\u2019\u02bc" and not unicodedata.category(c).startswith("M")).split())


def prefixes(text):
    return (text[:end] for end, char in enumerate(text, 1) if char != " ")


def edits(text, rng, titles, forbidden, kinds=KINDS):
    parts = list(re.finditer(r"[a-z0-9]+", text))
    letters = [m for m in parts if len(m[0]) >= 4 and m[0].isalpha()]
    positions = [i for m in letters for i in range(m.start(), m.end())]
    swaps = [i for m in letters for i in range(m.start(), m.end() - 1) if text[i] != text[i + 1]]
    spaces = [i for i, c in enumerate(text) if c == " "]
    splits = [i for m in parts for i in range(m.start() + 1, m.end())]
    replacements = (
        (positions, 1, lambda i: [""]),
        (positions, 1, lambda i: [text[i] * 2]),
        (positions + [m.end() for m in letters], 0,
         lambda i: [c for c in string.ascii_lowercase if c not in text[max(0, i - 1):i + 1]]),
        (positions, 1, lambda i: NEIGHBORS[text[i]][:]),
        (swaps, 2, lambda i: [text[i:i + 2][::-1]]),
        (spaces, 1, lambda i: [""]),
        (splits, 0, lambda i: [" "]),
    )
    rules = dict(zip((*LETTER, "joined words", "split word"), replacements))
    for kind in kinds:
        if kind not in rules:
            continue
        sites, skip, choices = rules[kind]
        for i in rng.sample(sites, len(sites)):
            letters_at_site = choices(i)
            rng.shuffle(letters_at_site)
            for subst in letters_at_site:
                edited = text[:i] + subst + text[i + skip:]
                if edited not in forbidden:
                    # Doubling produces its first extra keystroke after the original.
                    yield kind, edited, i + 1 + (kind == "doubled letter")
                    break
            else:
                continue
            break
    tokens = text.split()
    if "missing word" in kinds and len(tokens) >= 3:
        for i in rng.sample(range(len(tokens)), len(tokens)):
            edited = " ".join(tokens[:i] + tokens[i + 1:])
            if edited not in forbidden:
                yield "missing word", edited, None
                break
    if "extra word" in kinds and titles:
        for _ in range(100):
            other = rng.choice(titles)
            if other == text:
                continue
            word = rng.choice(other.split())
            if len(word) < 3 or not word.isalpha() or word in tokens:
                continue
            i = rng.randrange(len(tokens) + 1)
            edited = " ".join(tokens[:i] + [word] + tokens[i:])
            if edited not in forbidden:
                yield "extra word", edited, None
                return


def with_author(title, books):
    """Name the first author of the most read book with a plain name that shares no word with the title."""
    for _, _, authors in books:
        name = authors[0] if authors else ""
        if NAME.fullmatch(name) and not set(name.split()) & set(title.split()):
            want = [doc for _, doc, names in books if name in names]
            texts = f"{title} {name.split()[-1]}", f"{name} {title}"
            return [(kind, text, None, want) for kind, text in zip(AUTHOR, texts)]
    return []


def draw_sessions(pool, rng, n, draw, cap=False):
    if not pool:
        raise ValueError(f"no eligible titles left for the {draw} draw")
    if draw == "readers":
        return [title for title, _ in rng.choices(pool, cum_weights=list(accumulate(
            weight for _, weight in pool)), k=n)]
    distinct = list(dict.fromkeys(title for title, _ in pool))
    return rng.sample(distinct, min(n, len(distinct)) if cap else n)


def mistyped(batches):
    turn = 0
    for session, title, variants in batches:
        by_kind = {edit[0]: edit for edit in variants}
        for kind in LETTER[turn:] + LETTER[:turn]:
            if kind in by_kind:
                yield session, title, [by_kind[kind]]
                turn = (LETTER.index(kind) + 1) % len(LETTER)
                break


def many_cases(sample, rng, forbidden):
    cases = [("right", title, None) for title in sample]
    changed = 0
    for i in rng.sample(range(len(sample)), len(sample)):
        if changed == len(sample) // 2:
            break
        edit = next(edits(sample[i], rng, (), forbidden, rng.sample(LETTER, len(LETTER))), None)
        if edit:
            cases[i] = edit
            changed += 1
    if changed != len(sample) // 2:
        raise ValueError("too few throughput sessions admit a letter mistake")
    return [(i, title, [edit]) for i, (title, edit) in enumerate(zip(sample, cases))]


def generate(books, folder, sessions=1000, warmup=100, many=400_000):
    rng = random.Random(713)
    titles, pool = set(), []
    for book in jsonl(books):
        key = title_key(book["title"])
        titles.add(key)
        if book["views"] > 0 and SIMPLE.fullmatch(book["title"]) and 1 <= len(key.split()) <= 8:
            pool.append((key, book["views"]))
    others = list(dict.fromkeys(title for title, _ in pool))
    samples, wanted, used = {}, {}, set()
    for phase, n in zip(PHASES, (sessions, warmup, many)):
        source = [(title, weight) for title, weight in pool if title not in used]
        submitted = set()
        for draw in DRAWS:
            sample = draw_sessions(source, rng, n, draw, cap=phase == "many")
            used.update(sample)
            if phase == "many":
                samples[phase, draw] = many_cases(sample, rng, titles)
                continue
            batches = []
            for session, title in enumerate(sample):
                wanted.setdefault(title, [])
                variants = [("right", title, None), *edits(title, rng, others, titles)]
                batches.append((session, title, variants))
                submitted.update(text for _, text, _ in variants)
            samples[phase, draw] = batches
        titles.update(submitted)
    for book in jsonl(books):
        key = title_key(book["title"])
        if key in wanted:
            wanted[key].append((book["views"], str(book["id"]), list(map(title_key, book.get("author", ())))))
    for same_title in wanted.values():
        same_title.sort(key=lambda book: -book[0])
    folder.mkdir(parents=True, exist_ok=True)
    hashes = {"books.jsonl": sha256(books)}
    for (phase, draw), batches in samples.items():
        for workload in PHASES[phase]:
            path = folder / f"{phase}-{draw}-{workload}.jsonl"
            with path.open("w", encoding="ascii", newline="\n") as out:
                for session, title, variants in mistyped(batches) if workload == "mistyped" else batches:
                    books = wanted.get(title, [])
                    want = [doc for _, doc, _ in books]
                    rows = [(*edit, want) for edit in variants]
                    if workload == "finished":
                        rows += with_author(title, books)
                    for kind, text, mistake, want in rows:
                        if phase != "many" and workload == "typing" and kind != "right":
                            continue
                        case = dict(session=session, source=title, kind=kind, text=text,
                                    mistake=mistake, want=want)
                        out.write(json.dumps(case) + "\n")
            hashes[path.name] = sha256(path)
            print(f"{hashes[path.name]}  {path}")
    (folder / "hashes.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="ascii")
