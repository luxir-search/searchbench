#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/engine-common.sh"
BIN=$(python3 "$ROOT/python/installs.py" binary meilisearch)
DATA_DIR=$(engine_data_dir meilisearch)
INDEX_THREADS=$(PYTHONPATH="$ROOT/python" python3 -c '
import sys
from cpu_layout import parse_cpu_list
print(len(parse_cpu_list(sys.argv[1])))
' "$SERVER_CORES")
mkdir -p "$DATA_DIR"
start_native_engine meilisearch "$BIN" \
  --http-addr="127.0.0.1:$(engine_port meilisearch)" \
  --db-path="$DATA_DIR/db" --dump-dir="$DATA_DIR/dumps" --snapshot-dir="$DATA_DIR/snap" \
  --master-key=local-benchmark-key --env=production --no-analytics \
  --http-payload-size-limit=500MB --max-indexing-threads="$INDEX_THREADS" --log-level=WARN
