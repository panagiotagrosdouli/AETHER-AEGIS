import hashlib
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = importlib.util.spec_from_file_location(
    "verify_dataset", Path(__file__).resolve().parents[1] / "scripts/verify_dataset.py"
)
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class VerifyDatasetTests(unittest.TestCase):
    def test_integrity(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sample").write_bytes(b"fixture")
            record = {"path": "sample", "bytes": 7,
                      "sha256": hashlib.sha256(b"fixture").hexdigest()}
            self.assertEqual(verify.verify_files(root, [record]), 1)
            for files in ([], [record, record], [dict(record, path="../outside")],
                          [dict(record, bytes=8)], [dict(record, sha256="0" * 64)]):
                with self.assertRaises(ValueError):
                    verify.verify_files(root, files)
