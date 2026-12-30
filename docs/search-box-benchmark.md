# Search box benchmark

This workload compares Luxir, Meilisearch 1.60.2, and Typesense 30.2 on
Open Library book searches. It measures HTTP query latency and throughput,
server CPU, index load and compaction, memory, storage, and known-title
retrieval.

## Run

Get the works, authors, reading log, and ratings dumps from the same dated
snapshot. Preparation accepts gzip or plain TSV, hashes the four input files,
and writes the corpus and query lists to a new work directory.
[Open Library data dumps](https://openlibrary.org/developers/dumps)

```bash
scripts/build-driver.sh
engines/download.sh meilisearch
engines/download.sh typesense
PYTHONPATH=python python3 -m search_box prepare --work corpus/search-box \
  --works /path/to/works.txt.gz --authors /path/to/authors.txt.gz \
  --reading-log /path/to/reading-log.txt.gz --ratings /path/to/ratings.txt.gz

scripts/run-isolated.sh scripts/run-search-box.sh \
  --work corpus/search-box --results results/search-box
```

The downloads install native Linux amd64 releases. Set `MEILISEARCH_BIN` or
`TYPESENSE_BIN` to use an existing executable. Set `LUXIR_BIN` if Luxir is
outside the normal sibling release build. Installation checks Meilisearch's
published SHA-256 and Typesense's bundled binary checksum, and records a
local SHA-256 for each download. Build and download before entering the
namespace. The harness records the running executable's SHA-256 and
checks the reported version of the two pinned engines. Set CPU policy on the
host before starting the wrapper. `SERVER_CORES` and `CLIENT_CORES` override
Searchbench's CPU split. Full Luxir runs need four client CPUs for the
transport control.
[Isolated network runs](../README.md#isolated-network-runs)

The default run includes all seven rows. Use `-e luxir,meilisearch,typesense`
and `-s documented,inline,tuned,cached` to select subsets. `inline` selects
Luxir's `max_parallel: -2` request setting. `cached` selects Typesense's
documented row with `use_cache=true`. Each row starts a fresh server and
index. Choose a new results directory for each invocation.

Add `--smoke` to both preparation and the campaign for 20,000 books, 12
measured and 8 warm sessions per draw, about 1,280 parallel typing requests and
128 parallel finished requests per draw, and 8 seconds of rest per row.
Smoke runs omit the Luxir transport control. Preparation still reads the
four dumps.

Use `--no-relevance` for performance alone, and `--relevance-only` to load,
compact, and score without query timing, with a results directory of its own.

After each row its server is started again on its index, once to settle and
then three times on the clock. Typesense replays its log of the load in the
first of these starts and then takes a snapshot. The time runs from the start
of the process until all books are there and a page has the same ten ids as
before. The server has just stopped, so its files are still in the page cache.
The disk size is taken before that, so Typesense's includes the log of the load.
`python3 -m search_box restart --results DIR` does this for existing results,
within `scripts/run-isolated.sh`.

The campaign writes `REPORT.md`, manifests, workload blobs, native replay
results, and per-request latency files. Render it again with examples using
the original work directory.

~~~bash
PYTHONPATH=python python3 -m search_box report \
  --results results/search-box --work corpus/search-box
~~~

## Books and sessions

Each reading-log or ratings row adds one view to its work. The corpus selects
the million titled works with the most views, breaks ties by work key, and
shuffles them with seed 24 before assigning IDs. Author names and subjects
are arrays.

Seed 713 generates two draws. Readers sample with replacement weighted by
views. Alike samples distinct normalized titles uniformly. Eligible titles
are at most 50 characters and have one to eight words drawn from the ASCII
character set in `python/search_box/texts.py`. Query normalization drops
apostrophes and periods, lowercases letters, and separates words at other
punctuation. Known-title matching uses normalized titles with accent folding
and accepts every work with that title, and with that author if one is typed.

Each draw has 1,000 measured and 100 warm sessions. Typing sends every
non-space-ending prefix. Finished sends the exact title, one eligible
query per edit kind, and the title with its author: the last name after the
title, and the full name before it. The author is the first one of the title's
most read book whose name is two or three plain words that the title lacks. Mistyped typing rotates through eligible letter edits,
using one edit per title. An edit that produces a known title is discarded.

The parallel draws exclude measured and warm titles. Their source pools mix
exact titles and titles with one letter edit. For each draw the campaign
takes whole sessions through approximately 80,000 typing requests and
32,000 finished requests. The two draws run in separate cells. The driver
plays the same finite requests for each row. The harness assigns each
connection a balanced, shuffled list of whole sessions and preserves the
order of each session's requests. Replay buckets record draw, list, edit
kind, and number of non-space keys typed (1, 2, 3, or 4+).

## Measurements

- Load starts when the client sends the first batch and includes compaction
  and the visible count and last-ID checks. Luxir gets the whole file as one
  NDJSON stream, and Typesense gets batches over 32 connections. Meilisearch
  queues document tasks, may index on every server CPU, and has its task
  completion checked. Compaction uses a one-segment Luxir commit,
  Meilisearch's index compact task, or Typesense's database compact endpoint.
  The harness verifies Luxir's committed one-segment topology before replay.
- After compaction, the campaign waits for five consecutive seconds below
  5 percent of one server CPU. One warm pass with 16 connections precedes
  the single-connection typing, finished and mistyped cells, then the
  32-connection typing and finished cells. Each connection submits its list
  once, with one request in flight.
- Single-connection p50, p95 and p99 are nearest-rank percentiles over
  successful requests. The first-seen tables exclude text seen during warm-up
  or in earlier single-connection requests. The parallel throughput window
  ends when the first connection finishes its list. Its latency and CPU per
  attempt cover the whole replay. The successful throughput column is
  available for cells with zero replay failures.
- Peak RSS is the highest observed total in 100 ms process samples, with
  anonymous, file and shared memory from the same sample. Indexing ends for
  it when the server is quiet after the load. Rested RSS and
  allocated index file bytes are measured after 60 seconds of rest.
  A full Luxir row then records the c32/t4 health control on the same server.
- Relevance runs after all performance measurements. It sends each distinct
  wire query from the measured sessions once, over 16 connections, retains ordered IDs and cutoff
  flags, and reuses the answers for every corresponding session. Finished
  titles show first-place and top-five rates with 95% Wilson intervals.
  Mistyped typing shows whether a result recovered into the top five, with
  a 95% Wilson interval, and the mean untyped share of non-space keys
  from the edit to the end. Misses save zero keys.
- The example tables follow a rule, stated in the report: by kind of text, the
  most read books that only Luxir has in first place, and the most read ones
  that another run has there and Luxir does not.

## Request settings and non-equivalences

The settings are in `python/search_box/*.json`. Every query requests up to
ten hits with only the ID projected, with highlighting off. Ranking, analyzers,
candidate selection, and the amount of count work differ.

| Row | Prefixing and typo tolerance | Popularity and ranking |
| --- | --- | --- |
| Luxir documented and inline | Built-in instant search, default typo tolerance (one/two at 5/9 letters), prefixing off for finished titles | Title, author and subject name fields, popularity reference 20,000 |
| Meilisearch documented | Automatic prefixing, trailing space for finished titles, default typo tolerance (5/9) | Title, author, subjects, then views as the last ranking rule |
| Meilisearch tuned | Automatic prefixing, trailing space for finished titles, typo thresholds 3/6 | Changes ranking rule order and relaxes frequent words first |
| Typesense documented and cached | Prefixing off for finished titles, default typo thresholds (4/7) | Title, author, subjects, with views as the default sort field and after text match |
| Typesense tuned | Broadens typo and term-drop retry thresholds and always tries split/join | Max-weight text match, early token position, no matching-field-count boost |

Luxir and Meilisearch request estimated totals. Typesense counts the matches
of the search it performed and can return partial results on cutoff. An
absent cutoff flag is unknown for Meilisearch. Short pages can be valid.
The engines start with their cache defaults. Luxir's query cache is on.
Typesense's cached row requests the whole-response cache, which can reuse
identical requests. Luxir uses the default checked-directory sync policy.
[Meilisearch search API](https://www.meilisearch.com/docs/reference/api/search/search-with-post),
[Typesense search API](https://typesense.org/docs/30.2/api/search.html)

This workload covers synthetic ASCII known-title retrieval on local HTTP.
The Wilson intervals describe observed hit rates for sessions that can be
related by title or shared query text. RSS excludes unmapped file cache.
