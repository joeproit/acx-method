"""Tests for acx_harness.ledger. The entry below is a made-up example only."""

import copy
import json
import os
import tempfile
import unittest

from acx_harness import ledger

# Example entry, not a real requirement of any standard.
EXAMPLE = {
    "id": "EX-001",
    "source_doc": "EXAMPLE-DOC",
    "source_section": "0.0",
    "source_text": "The widget has to be blue.",
    "statement": "The widget MUST be blue.",
    "tier": "T1",
    "readers_agreed": 2,
    "falsifiable": True,
}


def entry(**changes):
    out = copy.deepcopy(EXAMPLE)
    out.update(changes)
    return out


class LoadTests(unittest.TestCase):
    def write(self, data):
        handle, path = tempfile.mkstemp(suffix=".json")
        self.addCleanup(os.remove, path)
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))
        return path

    def test_loads_valid_ledger(self):
        second = entry(id="EX-002", tier="T3", readers_agreed=0, falsifiable=False)
        result = ledger.load_ledger(self.write([EXAMPLE, second]))
        self.assertEqual([e["id"] for e in result], ["EX-001", "EX-002"])

    def test_empty_ledger_is_valid(self):
        self.assertEqual(ledger.load_ledger(self.write([])), [])

    def test_rejects_invalid_json(self):
        with self.assertRaises(ledger.LedgerError):
            ledger.load_ledger(self.write("{not json"))

    def test_rejects_non_array(self):
        with self.assertRaises(ledger.LedgerError):
            ledger.load_ledger(self.write(EXAMPLE))


class ValidateTests(unittest.TestCase):
    def rejects(self, entries):
        with self.assertRaises(ledger.LedgerError):
            ledger.validate_ledger(entries)

    def test_duplicate_ids(self):
        self.rejects([entry(), entry()])

    def test_unknown_tier(self):
        for tier in ("T0", "T5", "t1", "", None, 1):
            with self.subTest(tier=tier):
                self.rejects([entry(tier=tier)])

    def test_every_tier_accepted(self):
        for tier in ledger.TIERS:
            with self.subTest(tier=tier):
                ledger.validate_ledger([entry(tier=tier)])

    def test_empty_statement(self):
        for text in ("", "   ", "\n"):
            with self.subTest(text=text):
                self.rejects([entry(statement=text)])

    def test_empty_id(self):
        self.rejects([entry(id="")])

    def test_missing_field(self):
        for name in ledger.FIELDS:
            with self.subTest(name=name):
                bad = entry()
                del bad[name]
                self.rejects([bad])

    def test_unknown_field(self):
        self.rejects([entry(extra="x")])

    def test_wrong_types(self):
        self.rejects([entry(statement=5)])
        self.rejects([entry(source_doc=None)])
        self.rejects([entry(readers_agreed="2")])
        self.rejects([entry(readers_agreed=True)])
        self.rejects([entry(readers_agreed=-1)])
        self.rejects([entry(falsifiable="yes")])
        self.rejects([entry(falsifiable=1)])

    def test_entry_not_an_object(self):
        self.rejects(["EX-001"])
        self.rejects([None])

    def test_not_a_list(self):
        self.rejects({"id": "EX-001"})


class SchemaTests(unittest.TestCase):
    def test_schema_matches_code(self):
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "..", "schemas", "ledger.schema.json")
        with open(path, encoding="utf-8") as f:
            schema = json.load(f)
        item = schema["items"]
        self.assertEqual(tuple(item["required"]), ledger.FIELDS)
        self.assertEqual(set(item["properties"]), set(ledger.FIELDS))
        self.assertEqual(tuple(item["properties"]["tier"]["enum"]), ledger.TIERS)
        self.assertFalse(item["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
