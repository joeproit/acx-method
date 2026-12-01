"""Check that the tree matches the slice layout."""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXPECTED = {
    ".gitignore",
    ".gitignore",
    "DECISIONS.md",
    "README.md",
    "report.json",
    "acx_harness/__init__.py",
    "acx_harness/verifier.py",
    "acx_harness/ledger.py",
    "acx_harness/manifest.py",
    "acx_harness/panel.py",
    "acx_harness/seal.py",
    "schemas/ledger.schema.json",
    "schemas/manifest.schema.json",
    "tests/__init__.py",
    "tests/__init__.py",
    "tests/test_verifier.py",
    "tests/test_ledger.py",
    "tests/test_manifest.py",
    "tests/test_panel.py",
    "tests/test_seal.py",
    "tests/test_layout.py",
}

SKIP_DIRS = {"__pycache__", ".git"}


def walk():
    found = set()
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(".pyc"):
                continue
            rel = os.path.relpath(os.path.join(base, name), ROOT)
            found.add(rel.replace(os.sep, "/"))
    return found


class LayoutTests(unittest.TestCase):
    def test_nothing_missing(self):
        self.assertEqual(sorted(EXPECTED - walk()), [])

    def test_nothing_extra(self):
        self.assertEqual(sorted(walk() - EXPECTED), [])


if __name__ == "__main__":
    unittest.main()
