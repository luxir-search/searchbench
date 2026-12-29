#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/engine-common.sh"
LUXIR_REPO=${LUXIR_REPO:-$ROOT/../luxir}
BIN=${LUXIR_BIN:-$LUXIR_REPO/build/gcc-release/bin/luxir}
DATA_DIR=$(engine_data_dir luxir)
mkdir -p "$DATA_DIR"
echo "luxir dataset: $SEARCHBENCH_DATASET" >&2
POSTURE_ARGS=()
if [[ ${SEARCHBENCH_LUXIR_DEFAULTS:-0} == 1 ]]; then
  POSTURE_ARGS=(--server.host=127.0.0.1)
else
  POSTURE=$(query_cache_posture) || exit 2
  POSTURE_ARGS=(--log-level=warn --store.checked-dir.sync=off)
  [[ $POSTURE != off ]] || POSTURE_ARGS+=(--query-cache-bytes=0)
fi
start_native_engine luxir "$BIN" \
  --server.http.port="$(engine_port luxir)" \
  --server.grpc.port=9401 \
  --store.backend=fs \
  --store.data-dir="$DATA_DIR" \
  "${POSTURE_ARGS[@]}" ${LUXIR_EXTRA_ARGS:-}
