import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from parquet_vectors import CompactReader, snappy, hybrid, decode_file, materialize_parquet


def varint(value):
    out = bytearray()
    while value >= 128:
        out.append((value & 127) | 128); value >>= 7
    out.append(value)
    return bytes(out)


def compact(fields):
    out, previous = bytearray(), 0
    for field, kind, value in fields:
        out.append(((field-previous) << 4) | kind)
        previous = field
        if kind in (4, 5, 6):
            out.extend(varint((value << 1) ^ (value >> 63)))
        elif kind == 8:
            out.extend(varint(len(value))); out.extend(value)
        elif kind == 9:
            element, values = value
            out.append((min(len(values), 15) << 4) | element)
            if len(values) >= 15:
                out.extend(varint(len(values)))
            for v in values:
                if element == 12:out.extend(compact(v))
                elif element == 8:out.extend(varint(len(v)));out.extend(v)
                else:out.extend(varint(v << 1))
        elif kind == 12:
            out.extend(compact(value))
        elif kind not in (1, 2):
            raise AssertionError(kind)
    out.append(0)
    return bytes(out)


def literal(data):
    n = len(data)-1
    header = bytes([n << 2]) if n < 60 else bytes([(59+(n.bit_length()+7)//8) << 2]) + n.to_bytes((n.bit_length()+7)//8, 'little')
    return varint(len(data)) + header + data


def packed(values, width):
    groups = (len(values)+7)//8
    values = list(values) + [0]*(groups*8-len(values))
    body = b''.join(sum(v << (width*i) for i,v in enumerate(values[g:g+8])).to_bytes(width, 'little') for g in range(0,len(values),8))
    return varint(groups*2+1) + body


def page(values, reps, *, encoding=0, version=1, compressed=True, defs=None, omit_compression=False, index_width=2):
    n = len(reps)
    rep, definition = packed(reps, 1), packed(defs if defs is not None else [3]*n, 2)
    encoded = struct.pack('<'+'d'*len(values), *values) if encoding==0 else bytes([index_width])+packed(values,index_width)
    if version==1:
        raw = struct.pack('<I',len(rep))+rep+struct.pack('<I',len(definition))+definition+encoded
        body=literal(raw)
        sub=[(1,5,n),(2,5,encoding),(3,5,3),(4,5,3)]
        kind,field=0,5
    else:
        raw=rep+definition+encoded
        body=rep+definition+(literal(encoded) if compressed else encoded)
        sub=[(1,5,n),(2,5,0),(3,5,reps.count(0)),(4,5,encoding),(5,5,len(definition)),(6,5,len(rep)),(7,1 if compressed else 2,compressed)]
        if omit_compression:sub.pop()
        kind,field=3,8
    header=compact([(1,5,kind),(2,5,len(raw)),(3,5,len(body)),(field,12,sub)])
    return header+body,len(header)+len(raw)


def dictionary(values):
    raw=struct.pack('<'+'d'*len(values),*values);body=literal(raw)
    h=compact([(1,5,2),(2,5,len(raw)),(3,5,len(body)),(7,12,[(1,5,len(values)),(2,5,0)])])
    return h+body,len(h)+len(raw)


def parquet(path,pages,rows=2,dict_page=None,num_values=4,element_optional=True):
    all_pages=([dict_page] if dict_page else [])+pages
    chunk=b''.join(p[0] for p in all_pages)
    schema=[[(3,5,0),(4,8,b'schema'),(5,5,1)],[(3,5,1),(4,8,b'embedding'),(5,5,1)],[(3,5,2),(4,8,b'list'),(5,5,1)],[(1,5,5),(3,5,1 if element_optional else 0),(4,8,b'element')]]
    meta=[(1,5,5),(2,9,(5,[0,3,8])),(3,9,(8,[b'embedding',b'list',b'element'])),(4,5,1),(5,6,num_values),(6,6,sum(p[1] for p in all_pages)),(7,6,len(chunk)),(9,6,4+(len(dict_page[0]) if dict_page else 0))]
    if dict_page:meta.append((11,6,4))
    column=[(2,6,4),(3,12,meta)]
    group=[(1,9,(12,[column])),(2,6,len(chunk)),(3,6,rows)]
    foot=compact([(1,5,2),(2,9,(12,schema)),(3,6,rows),(4,9,(12,[group]))])
    path.write_bytes(b'PAR1'+chunk+foot+struct.pack('<I',len(foot))+b'PAR1')


class ParquetTests(unittest.TestCase):
    def test_snappy_copies_and_rejections(self):
        for encoded,expected in [(b'\x05\x00a\x01\x01',b'a'*5),
                                 (b'\x0a\x04ab\x1e\x02\x00',b'ab'*5),
                                 (b'\x05\x00a\x0f\x01\x00\x00\x00',b'a'*5)]:
            self.assertEqual(snappy(encoded,len(expected)),expected)
        self.assertEqual(snappy(literal(b'x'*300),300),b'x'*300)
        for encoded,size in [(b'\x05\x00a\x01\x00',5),(b'\x05\x00a\x01',5),(b'\x05\x00a',5),(literal(b'ab'),3)]:
            with self.assertRaises(ValueError):snappy(encoded,size)

    def test_compact_boolean_collection(self):
        # field 1 list<bool>[true,false], field 2 i32=7, STOP.
        reader = CompactReader(b'\x19\x21\x01\x02\x15\x0e\x00')
        self.assertEqual(reader.record(), {1:[True,False],2:7})
        self.assertEqual(reader.position, 7)

    def test_hybrid(self):
        self.assertEqual(list(hybrid(b'\x06\x02',2,3)),[2]*3)
        self.assertEqual(list(hybrid(packed([1,2,3],2),2,3)),[1,2,3])
        self.assertEqual(list(hybrid(b'\x06',0,3)),[0]*3)
        for data in (b'\x00',b'\x03',b'\x06\x04'):
            with self.assertRaises(ValueError):hybrid(data,2,3)

    def test_pages_and_float32(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';out=Path(tmp)/'matrix'
            for version,compressed in [(1,True),(2,True),(2,False)]:
                parquet(p,[page([.6,.8,1.,0.],[0,1,0,1],version=version,compressed=compressed)])
                stats=decode_file(p,out,2)
                self.assertEqual(stats['rows'],2)
                self.assertEqual(out.read_bytes(),struct.pack('<4f',.6,.8,1,0))
            # A V1 list crosses a dictionary-to-PLAIN page boundary.
            parquet(p,[page([0],[0],encoding=8),page([.8,1,0],[1,0,1])],dict_page=dictionary([.6,.8,1,0]))
            self.assertEqual(decode_file(p,out,2)['rows'],2)
            self.assertEqual(out.read_bytes(),struct.pack('<4f',.6,.8,1,0))
            for values,reps,defs in [([.6,.8,1,0],[0,0,1,1],None),([.6,.8,1,0],[0,1,0,1],[3,2,3,3]),([1e300,0,1,0],[0,1,0,1],None)]:
                parquet(p,[page(values,reps,defs=defs)])
                with self.assertRaises(ValueError):decode_file(p,out,2)
            parquet(p,[page([.6,.8,1,0],[0,1,0,1])],num_values=5)
            with self.assertRaisesRegex(ValueError,'num_values'):decode_file(p,out,2)

    def test_v2_default_compression_and_required_elements(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';out=Path(tmp)/'matrix'
            parquet(p,[page([1,0,0,1],[0,1,0,1],version=2,omit_compression=True,defs=[2]*4)],element_optional=False)
            self.assertEqual(decode_file(p,out,2)['rows'],2)
            parquet(p,[page([0]*4,[0,1,0,1],encoding=8,index_width=0)],dict_page=dictionary([.5]))
            self.assertEqual(decode_file(p,out,2,unit_norm=False)['rows'],2)
            self.assertEqual(out.read_bytes(),struct.pack('<4f',.5,.5,.5,.5))

    def test_ordered_holdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage=root/'stage';stage.mkdir()
            parquet(root/'a',[page([1,0,.6,.8],[0,1,0,1])])
            parquet(root/'b',[page([0,1,-1,0],[0,1,0,1])])
            common=dict(format='parquet',encoding='double-to-f32le',source_files=['a','b'],column=['embedding','list','element'],unit_norm=True)
            manifest={'dims':2,'document_count':3,'source_row_count':4,'vectors':{'docs':dict(common,start=0,count=3),'queries':dict(common,start=3,count=1)}}
            with patch.dict('os.environ',{'SEARCHBENCH_PARQUET_WORKERS':'2'}):
                docs,queries=materialize_parquet(manifest,root,stage,2,1)
            self.assertEqual(docs.read_bytes(),struct.pack('<4f',1,0,.6,.8))
            self.assertEqual(queries.read_bytes(),struct.pack('<2f',-1,0))
            self.assertEqual(set(p.name for p in stage.iterdir()),{'docs.vec','queries.vec'})
