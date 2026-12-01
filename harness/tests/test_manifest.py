"""Tests for acx_harness.manifest. The data below is made up."""

import copy
import json
import os
import tempfile
import unittest

from acx_harness import manifest as m

EXAMPLE = {
    "faults": [
        {"id": "hook_001", "class": "S", "requirement_ids": ["EX-001"], "shared": True},
        {"id": "hook_002", "class": "C", "requirement_ids": ["EX-002", "EX-003"], "shared": False},
        {"id": "hook_003", "class": "E", "requirement_ids": [], "shared": False},
    ],
    "meta": {"seeder": "Example Person", "created": "2026-01-01", "ledger_hash": "0" * 64},
}


def doc():
    return copy.deepcopy(EXAMPLE)


class ValidateTests(unittest.TestCase):
    def rejects(self, d):
        with self.assertRaises(m.ManifestError):
            m.validate_manifest(d)

    def test_accepts_example(self):
        self.assertIs(m.validate_manifest(EXAMPLE), EXAMPLE)

    def test_empty_fault_list_is_valid(self):
        d = doc()
        d["faults"] = []
        m.validate_manifest(d)

    def test_top_level(self):
        self.rejects([])
        for name in m.TOP_FIELDS:
            d = doc()
            del d[name]
            self.rejects(d)
        d = doc()
        d["extra"] = 1
        self.rejects(d)
        d = doc()
        d["faults"] = {}
        self.rejects(d)

    def test_fault_fields(self):
        for name in m.FAULT_FIELDS:
            with self.subTest(name=name):
                d = doc()
                del d["faults"][0][name]
                self.rejects(d)
        d = doc()
        d["faults"][0]["extra"] = 1
        self.rejects(d)
        d = doc()
        d["faults"] = ["hook_001"]
        self.rejects(d)

    def test_fault_values(self):
        cases = [
            ("id", ""), ("id", "  "), ("id", 5),
            ("class", "X"), ("class", "s"), ("class", None),
            ("requirement_ids", "EX-001"), ("requirement_ids", [""]),
            ("requirement_ids", [1]), ("requirement_ids", ["a", "a"]),
            ("shared", 1), ("shared", "true"),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                d = doc()
                d["faults"][0][key] = value
                self.rejects(d)

    def test_every_class_accepted(self):
        for cls in m.CLASSES:
            with self.subTest(cls=cls):
                d = doc()
                d["faults"][1]["class"] = cls
                m.validate_manifest(d)

    def test_duplicate_fault_ids(self):
        d = doc()
        d["faults"][1]["id"] = "hook_001"
        self.rejects(d)

    def test_shared_error_class_rejected(self):
        d = doc()
        d["faults"][2]["shared"] = True
        self.rejects(d)

    def test_meta(self):
        for name in m.META_FIELDS:
            with self.subTest(name=name):
                d = doc()
                del d["meta"][name]
                self.rejects(d)
        for bad in ("", "abc", "A" * 64, "0" * 63, "0" * 65, 5):
            with self.subTest(bad=bad):
                d = doc()
                d["meta"]["ledger_hash"] = bad
                self.rejects(d)
        d = doc()
        d["meta"]["seeder"] = " "
        self.rejects(d)
        d = doc()
        d["meta"]["extra"] = 1
        self.rejects(d)
        d = doc()
        d["meta"] = []
        self.rejects(d)


class LoadTests(unittest.TestCase):
    def write(self, text):
        handle, path = tempfile.mkstemp(suffix=".json")
        self.addCleanup(os.remove, path)
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_loads(self):
        self.assertEqual(m.load_manifest(self.write(json.dumps(EXAMPLE))), EXAMPLE)

    def test_invalid_json(self):
        with self.assertRaises(m.ManifestError):
            m.load_manifest(self.write("{nope"))


class SchemaTests(unittest.TestCase):
    def test_schema_matches_code(self):
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "..", "schemas", "manifest.schema.json")
        if not os.path.exists(path):
            self.skipTest("manifest.schema.json not written yet")
        with open(path, encoding="utf-8") as f:
            schema = json.load(f)
        self.assertEqual(tuple(schema["required"]), m.TOP_FIELDS)
        fault = schema["properties"]["faults"]["items"]
        self.assertEqual(tuple(fault["required"]), m.FAULT_FIELDS)
        self.assertEqual(tuple(fault["properties"]["class"]["enum"]), m.CLASSES)
        meta = schema["properties"]["meta"]
        self.assertEqual(tuple(meta["required"]), m.META_FIELDS)


if __name__ == "__main__":
    unittest.main()
