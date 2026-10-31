import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from corpus_cache import sha256
import pin_vector_sources as pin


class PinTests(unittest.TestCase):
    def test_shared_sources_hash_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cache=root/'corpus/cache';cache.mkdir(parents=True)
            path=cache/'shared.zst';path.write_bytes(b'complete fixture')
            manifests={}
            for name in ('a','b'):
                (root/'corpora'/name).mkdir(parents=True)
                manifests[name]={'files':[{'source_file':path.name,'source_bytes':path.stat().st_size,'source_sha256':None}]}
            with patch.object(pin,'ROOT',root),patch.object(pin,'dataset_manifest',side_effect=lambda n:manifests[n]),patch.object(pin,'sha256',wraps=sha256) as hashed:
                pin.pin_datasets(['a','b'])
                self.assertEqual(hashed.call_count,1)
                pin.pin_datasets(['a','b'])
                self.assertEqual(hashed.call_count,1)
                Path(str(path)+'.part').touch()
                with self.assertRaisesRegex(ValueError,'not complete'):
                    pin.pin_datasets(['a','b'])
            self.assertEqual(json.loads((root/'corpora/a/manifest.json').read_text()),json.loads((root/'corpora/b/manifest.json').read_text()))
