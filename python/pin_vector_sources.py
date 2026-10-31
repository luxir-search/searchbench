#!/usr/bin/env python3
"""Explicitly pin completed local vector downloads; never fetch source data."""
import argparse
import json
from pathlib import Path
from corpus_cache import sha256, verify_file
from vector_datasets import DATASETS, ROOT, dataset_manifest


def pin_datasets(names):
    manifests = {name: dataset_manifest(name) for name in names}
    entries = {}
    for manifest in manifests.values():
        for entry in manifest['files']:
            entries.setdefault(entry['source_file'], []).append(entry)
    # Check every source before hashing or changing any pin. Shared Jina files
    # are hashed only once when pinning all four dimensional variants together.
    for filename in entries:
        path = ROOT / 'corpus/cache' / filename
        if not path.is_file() or Path(str(path) + '.part').exists():
            raise ValueError(f'source not complete: {path}')
    for filename, references in entries.items():
        path = ROOT / 'corpus/cache' / filename
        sizes = {e['source_bytes'] for e in references if e['source_bytes'] is not None}
        hashes = {e['source_sha256'] for e in references if e['source_sha256'] is not None}
        if len(sizes) > 1 or len(hashes) > 1:
            raise ValueError(f'conflicting shared source pins: {filename}')
        before = path.stat()
        size = next(iter(sizes), before.st_size)
        if size != before.st_size:
            raise ValueError(f'source size mismatch: {filename}')
        if hashes:
            digest = next(iter(hashes))
        else:
            digest = sha256(path)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise RuntimeError(f'source changed while hashing: {path}')
            Path(str(path) + '.sha256-ok').write_text(digest + '\n')
        verify_file(path, size, digest)
        for entry in references:
            entry.update(source_bytes=size, source_sha256=digest)
    for name, manifest in manifests.items():
        target = ROOT / 'corpora' / name / 'manifest.json'
        part = target.with_suffix('.json.part')
        part.write_text(json.dumps(manifest, indent=2) + '\n')
        part.replace(target)
        print(f'Pinned and verified {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', required=True, nargs='+', choices=DATASETS)
    args = parser.parse_args()
    try:
        pin_datasets(args.dataset)
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
