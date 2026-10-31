# Vector benchmark definition

This benchmark measures Luxir bulk ingestion and one-segment approximate kNN search.
OpenSearch and Elasticsearch remain future reference engines. All timed HTTP
requests use the same native replay executable as the full-text baseline.
Preparation uses Python's standard library and a standalone C++20 numeric tool.
Jina zstd and OpenAI Parquet preparation require Python 3.14 or newer.
No Python packages are required.

## Corpus and preparation

The default (`--dataset cohere`) pinned source is luceneutil's scattered Cohere v3 English Wikipedia set:
1M document vectors and 200K query vectors, each 1024 little-endian float32
components without a header, with corresponding RFC 4180 CSV paragraphs.
The four URLs, byte sizes and SHA-256 values are in
`corpora/cohere/manifest.json`. Preparation reads only `corpus/cache/`; it
never downloads missing files. All four artifacts pass the shared size/hash
verification and `.sha256-ok` cache stamp check before use. The license note
records the supplied English Wikipedia/Cohere derivation; upstream license
terms, release identity and dump date have not been independently verified.

`-s 100k` selects the first 100,000 document rows, `-s 500k` the first
500,000 and `-s 1m` requests 1,000,000 rows. The benchmark selects the
smaller of the requested prefix and the manifest's `document_count`, and
records both counts in context and report. OpenAI3072 therefore uses 999,000
documents at `-s 1m`. At 3072 dimensions a one-segment 1M index needs two
12 GB vector copies during force-merge, more than a 31 GB tmpfs index root
allows, so the 3072-dimensional measurements use `-s 500k`.
Other limits, dimensions and query counts are validated rather than capped.
Ids are zero-based decimal row ordinals. CSV quoting, embedded newlines and
UTF-8 content survive the transform. The fields are id, title, text, url and
embedding. Title and text are indexed with Luxir's Unicode-word/lowercase
analyzer, url is stored without an index or column, and embedding is a
1024-dimensional vector with metric `ip`. There is no normalization on write.
These vectors are approximately unit length, so cosine ranks identically to
float32 precision; the benchmark and exact truth both use raw dot product.

Additional datasets use the same prefix sizes, query protocol, and one-segment
posture. `--dataset` selects:

| id | Source | Dimensions | Metric | Document/query prefix |
|---|---|---:|---|---|
| cohere | luceneutil Cohere v3 English Wikipedia | 1024 | ip | 100k or 1M / 1000 |
| sift | TexMex SIFT base/query fvecs | 128 | l2 | 100k or 1M / first 1000 of 10k |
| gist | TexMex GIST base/query fvecs | 960 | l2 | 100k or 1M / all 1000 |
| miracl768 | Rally Cohere MIRACL English documents-01 | 768 | cosine | first 100k or 1M / first 1000 of 2863 |
| nq1536 | Rally OpenAI NQ ada-002 base64 corpus | 1536 | cosine | first 100k or 1M / first 1000 of 3452 |
| jina256 | Rally Jina v5-small MS MARCO v2, truncated | 256 | cosine | first 100k or 1M / first 1000 of 10k |
| jina384 | same sources, truncated | 384 | cosine | first 100k or 1M / first 1000 of 10k |
| jina512 | same sources, truncated | 512 | cosine | first 100k or 1M / first 1000 of 10k |
| jina1024 | same sources, full dimensionality | 1024 | cosine | first 100k or 1M / first 1000 of 10k |
| openai3072 | Supabase OpenAI text-embedding-3-large DBpedia | 3072 | ip | first 100k or 999k / last 1000 held out |


Each `corpora/<id>/manifest.json` records cache filenames, source URLs, byte
sizes and SHA-256 pins. TexMex archives come from
`ftp://ftp.irisa.fr/local/texmex/corpus/{sift,gist}.tar.gz`. Rally document
sources are `https://rally-tracks.elastic.co/cohere-miracl-en-corpus-22-12/cohere-documents-01.json.bz2`
and `https://rally-tracks.elastic.co/openai_vector/open_ai_corpus-initial-indexing_base64.json.bz2`.
Rally queries are pinned to elastic/rally-tracks revision
`2c4b5281ef82e5b98f291f9a16f572eed47bd0fd`, paths `cohere_vector/queries.json`
and `openai_vector/queries.json.bz2`. File hashes pin the downloaded bytes;
upstream dataset licenses, redistribution rights and underlying content
attribution obligations have not been independently verified. A null pin
marks a source not yet verified, and preparation refuses it. After adding a
dataset and downloading its sources, `python3 python/pin_vector_sources.py
--dataset ID` hashes the completed local files, verifies existing pins
without replacing them, and publishes the manifest atomically; it never
downloads.

MIRACL uses cosine despite Rally declaring max_inner_product for these
unnormalized multilingual-22-12 embeddings. Cosine reflects the intended
user declaration and the earlier 768-dimensional measurement. Ada-002
vectors are unit length and also declare cosine. Documents in every non-Cohere dataset contain only id and embedding. JSON sources stop after the requested
prefix; tar streams read only the required vector members. Each manifest
describes its document and query stream format and encoding. NQ declares
`base64-f32be` for document vectors and `unit_norm: true` for both streams;
the generic reader applies those declarations. All vectors
must be finite and dimensionally valid; cosine vectors must be nonzero.
GIST provides the high-dimensional descriptor corpus for probing unrotated
PQ's weakness; `--codec pq-m120` gives 120 code bytes versus roughly 132
bytes for 960-dimensional one-bit RaBitQ, while default L2 PQ caps m at 32.

Jina uses `https://rally-tracks.elastic.co/msmarco-jina-10m-vector/jina-documents-01.json.zst`
(the first 1M of 2.5M rows) and `msmarco-jina-10m-vector/queries.json.bz2`
at the same Rally revision pinned above. Python's `compression.zstd` streams
only the requested document prefix. Each variant has a self-contained manifest
referencing the same two cache files. Pin them together to hash shared files once:

```bash
python3 python/pin_vector_sources.py --dataset jina256 jina384 jina512 jina1024
```

The 1024-dimensional Jina v5-small embeddings are Matryoshka-trained. Truncating
them provides a controlled 256/384/512-dimensional bracket using the same
corpus, model and queries, rather than confounding dimension with a different
embedding family. Stream declarations validate `source_dims: 1024` and unit
norm before retaining the manifest's `truncate` prefix. Truncated vectors must
remain nonzero. They are stored as prefixes; cosine search and cosine truth
both account for the new norms, equivalent to renormalizing the prefixes.
Truth and preparation identities include the truncation. Jina v5-small's model
license is CC-BY-NC-4.0; these datasets are for benchmark-only use. MS MARCO
content redistribution and attribution obligations have not been independently
verified.

OpenAI3072 sources are the 26 `dbpedia_openai_3_large_<00..25>.parquet` files
from `Supabase/dbpedia-openai-3-large-1M`, pinned to Hugging Face revision
`7a37e770f07b5e22ae68786271320e60e3d3a321`. The dataset declares MIT; underlying
DBpedia content obligations have not been independently verified. File order
is manifest order. Documents are rows [0, 999000); queries are rows
[999000, 1000000), with no overlap even when a smaller document prefix is used.
The manifest declares IP and requires unit-length source vectors.

```bash
python3 python/pin_vector_sources.py --dataset openai3072
scripts/run-vector.sh --dataset openai3072 -s 1m --prepare
```

Preparation reads only each Parquet file's embedding column chunk. Its strict
stdlib reader supports the pinned subset: Compact Thrift metadata, Snappy,
DOUBLE list elements, dictionary/PLAIN values, data pages v1/v2 and RLE/bit-packed
hybrid levels. Null or empty lists/elements, unsupported encodings and malformed
row shapes fail. The physical values are DOUBLE despite the dataset README's
float32 description. They are converted to little-endian float32 with finite,
unit-norm and per-row dimension checks; footer element counts must equal rows
× 3072. Page-spanning lists and dictionary-to-PLAIN fallback are supported.
The reader source participates in preparation identity.

Two worker processes decode files by default; `SEARCHBENCH_PARQUET_WORKERS`
sets a positive worker count. Submission is bounded and results are consumed
in source order. Worker matrices and the combined document matrix live only
in staging and are removed as they are consumed or after truth generation.
Prepared query matrices remain with the published artifact. The cache holds
only pinned Parquet source files; there is no separate conversion step or
non-stdlib dependency.

The numeric helper uses shortest round-tripping float32 decimals. Preparation
streams CSV rows and vector JSON arrays without materializing the corpus in
memory. Output is atomically published and SHA-256 checked on reuse. Corpus
identity includes the complete manifest (including stream encoding and validation
rules), row and query counts, transform source, and numeric helper source and
binary hashes. All datasets use the same staged directory publication path.
Cohere raw matrices are read in place from the verified cache, without copying
the document or query matrix into staging. Rebuild a stale helper before preparation.

Ground truth exhaustively scores the first 1,000 queries over the selected
prefix and caches exact top-100 ids next to the corpus. It uses double
accumulation of float32 products, descending raw inner product, and ascending
ordinal for ties. L2 ranks ascending squared distance; cosine divides the
double-accumulated dot product by both double-precision norms and ranks
descending. It does not call an engine. Sixteen independent query workers
share the document matrix (about 4.1 GB at 1M); no approximate pruning or
quantization occurs. The computation is O(documents * queries * dimensions).
The truth identity includes transformed corpus and query-matrix hashes, query
count, metric, and numeric helper source/binary. Complete source-file pins are
in the preparation identity. The source query
CSV is verified for provenance but is not needed by queries.

## Feed and maintenance

`--codec default` (the default) leaves `ann` empty, so the engine's own
defaults apply. `--codec pq` declares `ann: {"codec":"pq"}` and `--codec
pq-mN` also sets `ann.pq.m`; N must be positive and divide the
dimensionality. `--codec rabitq` declares `ann: {"codec":"rabitq"}` with
automatic bits, and `--codec rabitqN` also sets `rabitq.bits: N` (1 to 9).
Each codec has a separate dataset identity. No other codec, training or
quantization settings are changed.

After schema installation an empty commit selects the concrete overlay name
`vec.embedding`. This activates merge-time builds before ingestion, including
when no segment is yet large enough for training. The shared Luxir feeder
uses 16 record-aligned concurrent streams, allow_dups, and one final durable
commit selecting the same overlay with `wait_for_merges:true`. The activation
commit contains no documents and is outside the feeder's reported elapsed
interval. Small segments may legitimately remain flat during feed.

Feed wall time and docs/s include ingestion, merges and the final commit;
final commit time is also reported separately. The outer feed record includes
schema setup and activation overhead. Before/after `/_stats?segments=true`
snapshots preserve `service.vector_build` counts, outcome counts, duration
count and accumulated seconds, including attempts that skip ineligible small
segments. They are build-attempt metrics, not a count of trained overlays.
Accumulated duration is task time and can overlap wall time. CPU seconds and
sampled peak total/anonymous RSS use the existing /proc collection. The server
log is retained. Missing metric fields mean unavailable, never zero.

Force-merge is separately timed maintenance with max_segments=1,
wait_for_merges=true and the same overlay selection. Before every query cell
and after replay the harness asserts one committed, quiescent segment, the
expected document count, and its vec.embedding overlay. An absent overlay is
an error, even though Luxir could fall back to exact scanning.

Indexes are separated by corpus, schema/codec, physical layout, feeder source,
and selected Luxir binary SHA-256. `LUXIR_BIN` selects either A/B binary.
Use `--refeed` for ingestion comparisons; otherwise matching indexes can be
reused and the report explicitly omits a new feed measurement. Existing data
is archived on refeed. Result directories are mandatory and must be new.

## Queries and recall

Each cell requests k=10 or k=100 and returns ids only. It runs the complete
1,000-query prefix at concurrency 1 and the full-text default of 8, with one
native replay thread. The default search knobs form one cell; explicit nprobe
settings 16, 64 and 256 form the sweep. Override with `--nprobes LIST` and
retain that declared choice in result cell identities. `--refine LIST` adds a
`refine_candidates` axis: `default` keeps Luxir's default candidate selection
(a k-derived count for PQ, error-bound selection for RaBitQ), `k` pins a
count of k, and a count pins that count. Counts below a cell's k are
skipped, since Luxir clamps them up to k. A `k` cell measures codes-only
recall, since rescoring the k returned hits only reorders them. Non-default
cells carry an `-rf` name suffix. `--concurrency LIST` (default 1,8) selects
the concurrency cells.

Measured recall@10 for the default IVF+PQ build:

| Vectors | nprobe 16 | nprobe 64 | nprobe 256 | default |
|---|---:|---:|---:|---:|
| 100k | 0.925 | 0.989 | 0.9998 | 0.984 |
| 1M | 0.88 | 0.97 | 0.997 | 0.98 |

The sweep spans the 0.85 to 0.99 range at both sizes, and the default nprobe
(relative to sqrt(live vectors)) holds about 0.98 from 100k to 1M. Recall is
not reproducible to the last digit across refeeds of the same binary. The
training sample is a fixed stride over ordinals in merge order, and merge
order depends on how the concurrent feed streams interleave. Three 1M refeeds
of one binary spread recall at nprobe 16 over about 0.6 points and the
higher-probe cells over at most 0.4 points. Treat smaller A/B recall differences as
noise unless repeated refeeds separate them.

The functional smoke explores the first 100 queries over 10k vectors, without
timing, at nprobe 4,8,16,32,64,100.

Before timing, every query response is parsed and checked for errors,
warnings, exactly k unique in-range ids, and ids-only projection. Recall@k is
set overlap with the first k ground-truth ids divided by k, averaged equally
over the 1,000 queries. Validation ids and per-query recalls are retained.
The native driver then checks HTTP status, engine failure markers and the
complete prevalidated ordered docs array on every response. Any changed,
missing or additional id fails the cell. Thus the reported recall applies to
the timed replies as well. SBWL version 2 carries per-request expected payload
markers; ordinary workloads retain version 1. Request lengths are uint32,
and 1024-float bodies are exercised by the smoke.

Defaults are two 20-second repetitions, sequential query order and a
one-second native connection warmup. Repetitions typically agree within 1 to
2% at these latencies, and a 1M campaign runs in about 15 minutes. QPS aggregates completed requests over
measured elapsed time; latency histograms include p50/p90/p99/p999. Raw native
repetitions retain client/server CPU. The report includes feed/maintenance,
recall, QPS and latency, and the shared c32/t4 health control after the search
cells in the same server session. Control QPS and provenance are checked.
Contexts record actual startup, binary hashes, CPU sets, OS, network namespace,
corpus identity and serving topology. Controls are transport diagnostics and
do not correct search QPS.

## Running

Build only Searchbench tools and prepare both sizes outside the isolated
network. No Luxir build or download is performed by these commands:

```bash
cmake --build driver/build --target bench_replay vector_tool -j2
scripts/run-vector.sh -s 100k --prepare
scripts/run-vector.sh -s 1m --prepare
scripts/run-vector.sh --dataset sift -s 1m --prepare
```

For each size and binary use a separate new result directory, matching CPU,
network and cache settings. Set/restore CPU policy outside the wrapper using
the README workflow. The index follows `SEARCHBENCH_DATA_ROOT` (about 4.8 GB
at 1M), so point it at tmpfs and delete it after the run. For example:

```bash
LUXIR_BIN=/opt/code/searchbench-bins/luxir-20261028-fe83c142/luxir \
  scripts/run-isolated.sh scripts/run-vector.sh -s 100k --refeed \
  --outdir results/vector-100k-before
LUXIR_BIN=/opt/code/searchbench-bins/luxir-20261028-2a3c6877/luxir \
  scripts/run-isolated.sh scripts/run-vector.sh -s 100k --refeed \
  --outdir results/vector-100k-after
LUXIR_BIN=/opt/code/searchbench-bins/luxir-20261028-fe83c142/luxir \
  scripts/run-isolated.sh scripts/run-vector.sh -s 1m --refeed \
  --outdir results/vector-1m-before
LUXIR_BIN=/opt/code/searchbench-bins/luxir-20261028-2a3c6877/luxir \
  scripts/run-isolated.sh scripts/run-vector.sh -s 1m --refeed \
  --outdir results/vector-1m-after
```

The functional-only loopback smoke uses `--smoke --outdir NEW_DIRECTORY` with
the after binary. It uses a 10,000-row slice, exact truth for 1,000 queries,
an untimed probe exploration, and two request-count-limited replay cells
(k10/default and k100/nprobe64), followed by a report. Its timings are not
performance results. The server is stopped and its scratch index deleted.

## Not yet measured

Reference engines, hybrid/filter workloads, multi-segment search, updates,
broad codec tuning, cache-cold search, recall confidence
intervals and dataset-general ranking quality are not measured here.

## Decision log

- Keep RFC 4180 parsing in Python and float serialization/exhaustive scoring in
  a native helper, rather than parsing 1B floats or doing dot products in Python.
  This keeps the CSV path small and the numeric work practical without numpy.
- Use ordinal ids rather than wiki_id/paragraph_id: row ordinals directly join
  source vectors, transformed documents and engine-independent ground truth.
- Use double accumulation and ordinal tie breaking for reproducible exact
  ranking rather than inheriting an engine's SIMD rounding/tie behavior.
- Activate a concrete overlay selector on an empty commit rather than waiting
  for the final commit or relying on a wildcard to activate an unseen field.
  This enables the intended bulk-loader merge behavior from the start.
- Preserve ordinary feed topology and time force-merge separately rather than
  optimizing inside feed. This separates ingestion work from query preparation.
- Use a separate campaign entry point rather than adding vector branches to
  run-baseline.sh's text task board. It shares datasets, schema, feed, adapters,
  driver serialization/replay, samplers, contexts, controls and report modules;
  its task axis is k/probes/recall rather than text classes and count agreement.
- Add per-record expected payloads to the existing replay format rather than
  introducing a vector-only load generator. This validates every timed reply
  with the same transport and percentile machinery as full-text tasks.
- Use two 20-second repetitions and three probe settings rather than long
  windows over a fine sweep. Repetitions typically agree within 1 to 2% and the three
  settings span the useful recall range, so the shorter campaign keeps binary
  A/Bs routine. Concurrency/thread posture stays at the full-text default plus
  a serial cell; the functional smoke instead caps request count.
- Use binary-specific datasets and mandatory new output directories rather
  than sharing an index across the A/B. Reuse is useful for queries; --refeed
  is required to measure both arms' overlay construction and ingestion.
- Retain complete metric snapshots rather than inferring overlay build time
  from commit wall time. Build-attempt durations can overlap and include skips.
- Calibrate the probe sweep from 100k and 1M campaigns rather than the 10k
  smoke, whose list count is too small to predict larger recall.
- Keep the cell/context execution contract inside this entry point for now.
  A broader harness refactor should expose it as one reusable driver primitive;
  provenance and control matching belong to that contract alongside
  serialization and replay, so new workloads must keep those identities
  compatible.

- Stage new corpus, queries and truth in one directory and atomically rename it.
  This avoids publishing a mixture of generations after interrupted preparation.
  Raw Cohere matrices are read directly from the verified cache; other sources
  use temporary document matrices removed after exact scoring.
