"""Tests for acx_harness.seal."""

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from acx_harness import seal as s

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


class CanonicalTests(unittest.TestCase):
    def test_key_order_does_not_matter(self):
        a = {"b": 1, "a": {"y": 2, "x": 3}}
        b = {"a": {"x": 3, "y": 2}, "b": 1}
        self.assertEqual(s.canonical_bytes(a), s.canonical_bytes(b))
        self.assertEqual(s.seal(a), s.seal(b))

    def test_exact_form(self):
        self.assertEqual(s.canonical_bytes({"b": [True, None], "a": 1}),
                         b'{"a":1,"b":[true,null]}')

    def test_no_trailing_newline(self):
        self.assertFalse(s.canonical_bytes({"a": 1}).endswith(b"\n"))

    def test_non_ascii_kept_as_utf8(self):
        self.assertEqual(s.canonical_bytes({"k": "é"}),
                         '{"k":"é"}'.encode("utf-8"))

    def test_known_digests(self):
        self.assertEqual(
            s.seal({"a": 1, "b": [True, None]}),
            hashlib.sha256(b'{"a":1,"b":[true,null]}').hexdigest())
        self.assertEqual(
            s.seal({"k": "é"}),
            "0ca09f1dffb485d259fc791100d48ad7ae9c17f52a2bb07b608c0e28fbca34a1")

    def test_digest_shape(self):
        d = s.seal({})
        self.assertEqual(len(d), 64)
        self.assertEqual(d, d.lower())

    def test_value_change_changes_digest(self):
        self.assertNotEqual(s.seal({"a": 1}), s.seal({"a": 2}))

    def test_mixed_key_types_raise_seal_error(self):
        with self.assertRaises(s.SealError):
            s.canonical_bytes({1: "a", "b": 2})

    def test_unserialisable_value_raises_seal_error(self):
        with self.assertRaises(s.SealError):
            s.canonical_bytes({"a": object()})

    def test_rejects_non_finite(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(s.SealError):
                    s.canonical_bytes({"a": bad})


class CommandLineTests(unittest.TestCase):
    def write(self, text):
        handle, path = tempfile.mkstemp(suffix=".json")
        self.addCleanup(os.remove, path)
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_prints_hash_only(self):
        path = self.write('{ "b": 1,\n  "a": 2 }\n')
        out = io.StringIO()
        with redirect_stdout(out):
            code = s.main([path])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), s.seal({"a": 2, "b": 1}) + "\n")

    def test_whitespace_in_file_does_not_matter(self):
        a = self.write('{"a":1,"b":2}')
        b = self.write('{\n  "b": 2,\n  "a": 1\n}\n')
        out_a, out_b = io.StringIO(), io.StringIO()
        with redirect_stdout(out_a):
            s.main([a])
        with redirect_stdout(out_b):
            s.main([b])
        self.assertEqual(out_a.getvalue(), out_b.getvalue())

    def test_wrong_argument_count(self):
        for argv in ([], ["a", "b"]):
            with self.subTest(argv=argv):
                err = io.StringIO()
                with redirect_stderr(err):
                    code = s.main(argv)
                self.assertNotEqual(code, 0)
                self.assertIn("usage", err.getvalue())

    def test_missing_and_invalid_file(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertNotEqual(s.main(["/no/such/file.json"]), 0)
            self.assertNotEqual(s.main([self.write("{nope")]), 0)
        self.assertNotIn("Traceback", err.getvalue())

    def test_module_entry_point(self):
        path = self.write('{"a": 1}')
        done = subprocess.run(
            [sys.executable, "-m", "acx_harness.seal", path],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, s.seal({"a": 1}) + "\n")


if __name__ == "__main__":
    unittest.main()
