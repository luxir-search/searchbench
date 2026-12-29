#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/engine-common.sh"
BIN=$(python3 "$ROOT/python/installs.py" binary typesense)
DATA_DIR=$(engine_data_dir typesense)
mkdir -p "$DATA_DIR"
start_native_engine typesense "$BIN" \
  --data-dir="$DATA_DIR" --api-key=local-benchmark-key \
  --api-address=127.0.0.1 --api-port="$(engine_port typesense)" \
  --peering-address=127.0.0.1 --peering-port=9205 --enable-cors=false
