#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ENGINE_DIR="$ROOT/engines"
CACHE_DIR="$ENGINE_DIR/cache"
VERSIONS="$ENGINE_DIR/versions.json"
mkdir -p "$CACHE_DIR"

read_version() {
  python3 - "$VERSIONS" "$1" "$2" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as source:
    print(json.load(source)[sys.argv[2]][sys.argv[3]])
PY
}

download() {
  local url=$1 out=$2
  if [[ -s "$out" ]]; then
    return
  fi
  local partial="$out.part"
  curl --fail --location --retry 3 --continue-at - --output "$partial" "$url"
  mv "$partial" "$out"
}

install_opensearch() {
  local version url signature_url key_url fingerprint archive key target gnupg actual
  version=$(read_version opensearch version)
  url=$(read_version opensearch url)
  signature_url=$(read_version opensearch signature_url)
  key_url=$(read_version opensearch signing_key_url)
  fingerprint=$(read_version opensearch signing_key_fingerprint)
  archive="$CACHE_DIR/${url##*/}"
  key="$CACHE_DIR/opensearch-release.pgp"
  gnupg="$CACHE_DIR/opensearch-gnupg"
  target="$ENGINE_DIR/opensearch-$version"

  download "$url" "$archive"
  download "$signature_url" "$archive.sig"
  download "$key_url" "$key"
  command -v gpg >/dev/null || { echo "gpg is required to verify OpenSearch" >&2; return 1; }
  mkdir -p "$gnupg"
  chmod 700 "$gnupg"
  GNUPGHOME="$gnupg" gpg --batch --import "$key" >/dev/null 2>&1
  actual=$(GNUPGHOME="$gnupg" gpg --batch --with-colons --fingerprint \
    | awk -F: '$1=="fpr" {print $10; exit}')
  [[ "$actual" == "$fingerprint" ]] \
    || { echo "OpenSearch signing-key fingerprint mismatch" >&2; return 1; }
  GNUPGHOME="$gnupg" gpg --batch --verify "$archive.sig" "$archive"
  (cd "$CACHE_DIR" && sha512sum "${archive##*/}" \
    > "${archive##*/}.sha512.local")
  if [[ ! -x "$target/bin/opensearch" ]]; then
    tar -xzf "$archive" -C "$ENGINE_DIR"
  fi
  test -x "$target/bin/opensearch"
}

install_elasticsearch() {
  local version url checksum_url archive checksum target
  version=$(read_version elasticsearch version)
  url=$(read_version elasticsearch url)
  checksum_url=$(read_version elasticsearch checksum_url)
  archive="$CACHE_DIR/${url##*/}"
  checksum="$archive.sha512"
  target="$ENGINE_DIR/elasticsearch-$version"

  download "$url" "$archive"
  download "$checksum_url" "$checksum"
  (cd "$CACHE_DIR" && sha512sum -c "$(basename "$checksum")")
  if [[ ! -x "$target/bin/elasticsearch" ]]; then
    tar -xzf "$archive" -C "$ENGINE_DIR"
  fi
  test -x "$target/bin/elasticsearch"
}

install_meilisearch() {
  local version url archive checksum target
  version=$(read_version meilisearch version)
  url=$(read_version meilisearch url)
  checksum=$(read_version meilisearch sha256)
  archive="$CACHE_DIR/${url##*/}-$version"
  target="$ENGINE_DIR/meilisearch-$version/bin"
  download "$url" "$archive"
  (cd "$CACHE_DIR" && sha256sum "${archive##*/}" > "${archive##*/}.sha256.local")
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum -c -
  mkdir -p "$target"
  install -m 755 "$archive" "$target/meilisearch"
}

install_typesense() (
  local version url archive target expected unpacked
  version=$(read_version typesense version)
  url=$(read_version typesense url)
  archive="$CACHE_DIR/${url##*/}"
  target="$ENGINE_DIR/typesense-$version/bin"
  download "$url" "$archive"
  (cd "$CACHE_DIR" && sha256sum "${archive##*/}" > "${archive##*/}.sha256.local")
  unpacked=$(mktemp -d "$CACHE_DIR/typesense-$version.XXXXXX")
  trap 'rm -rf -- "$unpacked"' EXIT
  tar -xzf "$archive" -C "$unpacked"
  expected=$(awk 'NR == 1 { print $1 }' "$unpacked/typesense-server.md5.txt")
  printf '%s  %s\n' "$expected" "$unpacked/typesense-server" | md5sum -c -
  mkdir -p "$target"
  install -m 755 "$unpacked/typesense-server" "$target/typesense-server"
)

case "${1:-all}" in
  opensearch) install_opensearch ;;
  elasticsearch) install_elasticsearch ;;
  all) install_opensearch; install_elasticsearch ;;
  meilisearch) install_meilisearch ;;
  typesense) install_typesense ;;
  # The newest official build of the next release (python/install_snapshot.py).
  opensearch-snapshot|elasticsearch-snapshot)
    PYTHONPATH="$ROOT/python" python3 "$ROOT/python/install_snapshot.py" "${1%-snapshot}" ;;
  *) echo "usage: $0 [all|opensearch|elasticsearch|opensearch-snapshot|elasticsearch-snapshot|meilisearch|typesense]" >&2
     exit 2 ;;
esac
