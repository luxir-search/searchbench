"""Strict, stdlib-only Parquet reader for required DOUBLE values in embedding lists.

Only the pinned dataset's Snappy, dictionary/plain, v1/v2 page subset is supported.
This is intentionally not a general Parquet implementation.
"""
import array
from concurrent.futures import ProcessPoolExecutor
import math
import os
from pathlib import Path
import struct
import sys


class CompactReader:
    def __init__(self, data, position=0):
        self.data = data
        self.position = position

    def take(self, size):
        end = self.position + size
        if size < 0 or end > len(self.data):
            raise ValueError('truncated compact metadata')
        value = self.data[self.position:end]
        self.position = end
        return value

    def byte(self):
        return self.take(1)[0]

    def varint(self):
        value = 0
        for shift in range(0, 70, 7):
            b = self.byte()
            value |= (b & 127) << shift
            if b < 128:
                return value
        raise ValueError('oversized compact integer')

    def integer(self):
        n = self.varint()
        return (n >> 1) ^ -(n & 1)

    def value(self, kind, collection=False):
        if kind in (1, 2):
            if collection:
                kind = self.byte()
                if kind not in (1, 2):
                    raise ValueError('invalid compact collection boolean')
            return kind == 1
        if kind == 3:
            return struct.unpack('b', self.take(1))[0]
        if kind in (4, 5, 6):
            return self.integer()
        if kind == 7:
            return struct.unpack('<d', self.take(8))[0]
        if kind == 8:
            return self.take(self.varint())
        if kind in (9, 10):
            header = self.byte()
            count = header >> 4
            if count == 15:
                count = self.varint()
            if count > len(self.data):
                raise ValueError('invalid compact collection length')
            return [self.value(header & 15, collection=True) for _ in range(count)]
        if kind == 11:
            count = self.varint()
            if not count:
                return {}
            header = self.byte()
            return {self.value(header >> 4): self.value(header & 15, collection=True) for _ in range(count)}
        if kind == 12:
            return self.record()
        raise ValueError(f'unsupported compact type {kind}')

    def record(self):
        fields, previous = {}, 0
        while True:
            header = self.byte()
            if header == 0:
                return fields
            field = previous + (header >> 4) if header >> 4 else self.integer()
            if field in fields:
                raise ValueError('duplicate compact field')
            fields[field] = self.value(header & 15)
            previous = field


def footer(path):
    with open(path, 'rb') as source:
        if source.read(4) != b'PAR1':
            raise ValueError('not a Parquet file')
        source.seek(0, 2)
        size = source.tell()
        source.seek(-8, 2)
        length, magic = struct.unpack('<I4s', source.read(8))
        if magic != b'PAR1' or length > size - 12:
            raise ValueError('invalid Parquet footer')
        source.seek(size - length - 8)
        reader = CompactReader(source.read(length))
        metadata = reader.record()
        if metadata[1] not in (1, 2):
            raise ValueError('unsupported Parquet version')
        if reader.position != length:
            raise ValueError('trailing Parquet footer bytes')
        return metadata, size - length - 8


def snappy(data, expected):
    """Decode a raw Snappy block, including overlapping copies."""
    pos, size, shift = 0, 0, 0
    while True:
        if pos >= len(data) or shift > 28:
            raise ValueError('invalid Snappy length')
        b = data[pos]; pos += 1
        size |= (b & 127) << shift
        if b < 128:
            break
        shift += 7
    if size != expected:
        raise ValueError('Snappy length mismatch')
    out = bytearray()
    while pos < len(data):
        tag = data[pos]; pos += 1
        kind = tag & 3
        if kind == 0:
            length = tag >> 2
            if length < 60:
                length += 1
            else:
                width = length - 59
                if pos + width > len(data):
                    raise ValueError('truncated Snappy literal length')
                length = int.from_bytes(data[pos:pos+width], 'little') + 1
                pos += width
            if pos + length > len(data) or len(out) + length > size:
                raise ValueError('invalid Snappy literal')
            out.extend(data[pos:pos+length]); pos += length
        else:
            if kind == 1:
                if pos >= len(data):
                    raise ValueError('truncated Snappy copy')
                length = 4 + ((tag >> 2) & 7)
                offset = ((tag & 224) << 3) | data[pos]; pos += 1
            else:
                width = 2 if kind == 2 else 4
                if pos + width > len(data):
                    raise ValueError('truncated Snappy copy offset')
                length = 1 + (tag >> 2)
                offset = int.from_bytes(data[pos:pos+width], 'little'); pos += width
            end = len(out)
            if offset == 0 or offset > end or end + length > size:
                raise ValueError('invalid Snappy copy')
            start = end - offset
            if length <= offset:
                out.extend(out[start:start+length])
            else:
                pattern = out[start:end]
                out.extend((pattern * ((length + offset - 1) // offset))[:length])
    if len(out) != size:
        raise ValueError('short Snappy output')
    return out


def hybrid(data, width, count):
    """RLE/bit-packed hybrid without a length prefix; discard only final padding."""
    if not 0 <= width <= 32 or count < 0:
        raise ValueError('invalid hybrid shape')
    out = bytearray() if width <= 8 else array.array('I')
    pos = 0
    mask = (1 << width) - 1
    while len(out) < count:
        header, shift = 0, 0
        while True:
            if pos >= len(data) or shift > 63:
                raise ValueError('truncated hybrid run')
            b = data[pos]; pos += 1
            header |= (b & 127) << shift
            if b < 128:
                break
            shift += 7
        run = header >> 1
        if not run:
            raise ValueError('empty hybrid run')
        remaining = count - len(out)
        if header & 1:
            n = run * 8
            if n > remaining + 7 or pos + run * width > len(data):
                raise ValueError('invalid bit-packed run')
            for _ in range(run):
                packed = int.from_bytes(data[pos:pos+width], 'little'); pos += width
                for _ in range(min(8, count-len(out))):
                    out.append(packed & mask)
                    packed >>= width
        else:
            size = (width + 7) // 8
            if run > remaining or pos + size > len(data):
                raise ValueError('invalid RLE run')
            value = int.from_bytes(data[pos:pos+size], 'little'); pos += size
            if value > mask:
                raise ValueError('RLE value exceeds bit width')
            block = bytearray([value]) if width <= 8 else array.array('I', [value])
            out.extend(block * run)
    if pos != len(data):
        raise ValueError('trailing hybrid bytes')
    return out


def embedding_levels(schema, column):
    leaves, index = {}, 0
    def visit(path, definition, repetition):
        nonlocal index
        if index >= len(schema):
            raise ValueError('truncated Parquet schema')
        node = schema[index]; index += 1
        kind = node.get(3, 0)
        if kind not in (0, 1, 2):
            raise ValueError('invalid schema repetition type')
        definition += kind != 0
        repetition += kind == 2
        name = node[4].decode('utf-8')
        current = path + [name] if path is not None else []
        if 5 in node:
            for _ in range(node[5]):
                visit(current, definition, repetition)
        else:
            leaves[tuple(current)] = (node.get(1), definition, repetition)
    visit(None, 0, 0)
    if index != len(schema) or tuple(column) not in leaves:
        raise ValueError('invalid embedding schema path')
    physical, definition, repetition = leaves[tuple(column)]
    if physical != 5 or repetition != 1 or not 1 <= definition <= 3:
        raise ValueError('expected a single repeated DOUBLE embedding list')
    return definition, repetition


def doubles(data):
    if len(data) % 8:
        raise ValueError('invalid PLAIN DOUBLE byte length')
    values = array.array('d')
    values.frombytes(data)
    if sys.byteorder != 'little':
        values.byteswap()
    return values


def page_values(chunk, meta, dims, max_def, max_rep):
    reader = CompactReader(chunk)
    dictionary = None
    seen, uncompressed, data_pages = 0, 0, 0
    while reader.position < len(chunk):
        start = reader.position
        header = reader.record()
        kind, raw_size, compressed_size = header[1], header[2], header[3]
        if raw_size < 0 or compressed_size < 0:
            raise ValueError('invalid page size')
        header_size = reader.position - start
        body = reader.take(compressed_size)
        uncompressed += header_size + raw_size
        if 4 in header:
            import zlib
            if zlib.crc32(body) != header[4] & 0xffffffff:
                raise ValueError('Parquet page CRC mismatch')
        if kind == 2:
            dh = header[7]
            if dictionary is not None or data_pages or dh[2] != 0 or dh[1] < 1:
                raise ValueError('invalid/unsupported dictionary page')
            dictionary = doubles(snappy(body, raw_size))
            if len(dictionary) != dh[1]:
                raise ValueError('dictionary count mismatch')
            continue
        if kind == 0:
            dh = header[5]
            n, encoding = dh[1], dh[2]
            if dh[3] != 3 or dh[4] != 3:
                raise ValueError('only RLE/hybrid levels are supported')
            decoded = snappy(body, raw_size)
            pos, levels = 0, []
            for maximum in (max_rep, max_def):
                if pos + 4 > len(decoded):
                    raise ValueError('truncated level length')
                size, = struct.unpack_from('<I', decoded, pos); pos += 4
                if pos + size > len(decoded):
                    raise ValueError('truncated levels')
                levels.append(hybrid(decoded[pos:pos+size], maximum.bit_length(), n))
                pos += size
            reps, defs = levels
            encoded = decoded[pos:]
        elif kind == 3:
            dh = header[8]
            n, encoding = dh[1], dh[4]
            rep_size, def_size = dh[6], dh[5]
            level_size = rep_size + def_size
            if min(rep_size, def_size) < 0 or level_size > len(body) or level_size > raw_size:
                raise ValueError('invalid v2 level lengths')
            if dh[2] != 0 or seen % dims or n % dims or dh[3] != n // dims:
                raise ValueError('null or split rows in v2 page')
            reps = hybrid(body[:rep_size], max_rep.bit_length(), n)
            defs = hybrid(body[rep_size:level_size], max_def.bit_length(), n)
            encoded = snappy(body[level_size:], raw_size-level_size) if dh.get(7, True) else body[level_size:]
            if len(encoded) != raw_size-level_size:
                raise ValueError('v2 uncompressed values size mismatch')
        else:
            raise ValueError(f'unsupported Parquet page type {kind}')
        if n < 1 or seen + n > meta[5]:
            raise ValueError('invalid page value count')
        if defs.count(max_def) != n:
            raise ValueError('null/empty embedding lists or elements are unsupported')
        starts = range((-seen) % dims, n, dims)
        if reps.count(0) != len(starts) or reps.count(1) + len(starts) != n or any(reps[i] for i in starts):
            raise ValueError('embedding row does not have declared dimensions')
        if encoding == 0:
            values = doubles(encoded)
        elif encoding == 8:
            if dictionary is None or not encoded:
                raise ValueError('dictionary data without dictionary')
            indices = hybrid(encoded[1:], encoded[0], n)
            if indices and max(indices) >= len(dictionary):
                raise ValueError('dictionary index out of bounds')
            values = array.array('d', (dictionary[i] for i in indices))
        else:
            raise ValueError(f'unsupported value encoding {encoding}')
        if len(values) != n:
            raise ValueError('page value count mismatch')
        seen += n
        data_pages += 1
        yield values
    if seen != meta[5] or uncompressed != meta[6] or seen % dims:
        raise ValueError('column count/size mismatch')


def decode_file(path, output, dims, column=('embedding', 'list', 'element'), unit_norm=True):
    """Validate an entire embedding column and write its rows as raw float32."""
    metadata, footer_start = footer(path)
    max_def, max_rep = embedding_levels(metadata[2], column)
    total_rows, low, high = 0, math.inf, 0.
    if sum(g[3] for g in metadata[4]) != metadata[3]:
        raise ValueError('footer row count mismatch')
    with open(path, 'rb') as source, open(output, 'wb') as dest:
        for group in metadata[4]:
            matches = [c for c in group[1] if [s.decode() for s in c[3][3]] == list(column)]
            if len(matches) != 1 or matches[0].get(1):
                raise ValueError('missing or external embedding chunk')
            meta = matches[0][3]
            if meta[1] != 5 or meta[4] != 1 or any(e not in (0, 3, 8) for e in meta[2]):
                raise ValueError('unsupported embedding type/codec/encoding')
            if meta[5] != group[3] * dims:
                raise ValueError('footer num_values != rows * dimensions')
            offset = meta.get(11, meta[9])
            size = meta[7]
            if offset < 4 or size < 0 or offset + size > footer_start or not offset <= meta[9] < offset + size:
                raise ValueError('invalid embedding chunk offsets')
            source.seek(offset)
            chunk = source.read(size)
            if len(chunk) != size:
                raise ValueError('truncated embedding chunk')
            pending = array.array('f')
            group_rows = 0
            for values in page_values(chunk, meta, dims, max_def, max_rep):
                try:
                    pending.extend(array.array('f', values))
                except OverflowError as error:
                    raise ValueError('float32 overflow') from error
                end = len(pending) // dims * dims
                for i in range(0, end, dims):
                    row = pending[i:i+dims]
                    norm = math.sqrt(sum(x*x for x in row))
                    if not math.isfinite(norm) or (unit_norm and not .99 < norm < 1.01):
                        raise ValueError(f'invalid vector norm after float32 conversion: {norm}')
                    low, high = min(low, norm), max(high, norm)
                    group_rows += 1
                block = pending[:end]
                if sys.byteorder != 'little':
                    block.byteswap()
                dest.write(block.tobytes())
                pending = pending[end:]
            if pending or group_rows != group[3]:
                raise ValueError('decoded row count mismatch')
            total_rows += group_rows
    return {'rows': total_rows, 'values': total_rows*dims, 'norm_min': low, 'norm_max': high}


def _decode_job(job):
    source, target, dims, column, unit_norm = job
    return decode_file(source, target, dims, column, unit_norm)


def materialize_parquet(manifest, cache, stage, rows, nq):
    if sys.version_info < (3, 14):
        raise RuntimeError('Parquet vector preparation requires Python 3.14 or newer')
    specs = manifest['vectors']
    docs, queries = specs['docs'], specs['queries']
    if any(s['format'] != 'parquet' or s['encoding'] != 'double-to-f32le' for s in specs.values()):
        raise ValueError('unsupported mixed Parquet streams')
    for key in ('source_files', 'column', 'unit_norm'):
        if docs[key] != queries[key]:
            raise ValueError('Parquet streams must share one ordered source')
    if rows > docs['count'] or nq > queries['count']:
        raise ValueError('requested Parquet prefix exceeds declared split')
    if docs['start'] != 0 or queries['start'] != docs['count'] or queries['start'] + queries['count'] != manifest['source_row_count']:
        raise ValueError('invalid documents/query holdout split')
    if docs['count'] != manifest['document_count'] or len(set(docs['source_files'])) != len(docs['source_files']):
        raise ValueError('invalid Parquet document count/source order')
    dims = manifest['dims']
    ranges = [(0, rows), (queries['start'], queries['start']+nq)]
    selected, total = [], 0
    for index, filename in enumerate(docs['source_files']):
        path = cache / filename
        metadata, _ = footer(path)
        count = metadata[3]
        if count < 1:
            raise ValueError('empty Parquet source')
        if any(total < end and total+count > start for start, end in ranges):
            selected.append((path, stage / f'parquet-{index}.vec', total, count))
        total += count
    if total != manifest['source_row_count']:
        raise ValueError('Parquet source total row count mismatch')
    workers = int(os.environ.get('SEARCHBENCH_PARQUET_WORKERS', '2'))
    if workers < 1:
        raise ValueError('SEARCHBENCH_PARQUET_WORKERS must be positive')
    jobs = [(p, target, dims, docs['column'], docs['unit_norm']) for p, target, _, _ in selected]
    outputs = (stage / 'docs.vec', stage / 'queries.vec')
    # Bounded submission and ordered consumption: no full corpus in RAM or
    # unbounded completed worker files. Python 3.14 provides map(buffersize=...).
    with ProcessPoolExecutor(max_workers=workers) as pool, outputs[0].open('wb') as out_docs, outputs[1].open('wb') as out_queries:
        for (path, target, begin, count), result in zip(selected, pool.map(_decode_job, jobs, buffersize=workers)):
            if result['rows'] != count:
                raise ValueError('worker row count mismatch')
            with target.open('rb') as src:
                for (start, end), dest in zip(ranges, (out_docs, out_queries)):
                    lo, hi = max(start, begin), min(end, begin+count)
                    if lo >= hi:
                        continue
                    src.seek((lo-begin)*dims*4)
                    remaining = (hi-lo)*dims*4
                    while remaining:
                        block = src.read(min(8*1024*1024, remaining))
                        if not block:
                            raise ValueError('short worker matrix')
                        dest.write(block); remaining -= len(block)
            target.unlink()
    if outputs[0].stat().st_size != rows*dims*4 or outputs[1].stat().st_size != nq*dims*4:
        raise ValueError('materialized Parquet split size mismatch')
    return outputs
