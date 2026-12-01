"""Tests for acx_harness.panel. The manifest below is made up."""

import json
import unittest

from acx_harness import panel as p
from acx_harness.seal import canonical_bytes


def make_manifest(n=60):
    faults = []
    for i in range(n):
        cls = "SCOE"[i % 4]
        faults.append({"id": "hook_%03d" % i, "class": cls,
                       "requirement_ids": [], "shared": False})
    faults[0]["shared"] = True          # class S
    faults[4]["shared"] = True          # class S
    return {"faults": faults,
            "meta": {"seeder": "x", "created": "2026-01-01", "ledger_hash": "0" * 64}}


MANIFEST = make_manifest()
SHARED = {f["id"] for f in MANIFEST["faults"] if f["shared"]}
E_IDS = {f["id"] for f in MANIFEST["faults"] if f["class"] == "E"}


class PanelTests(unittest.TestCase):
    def test_default_size(self):
        self.assertEqual(len(p.build_panel(MANIFEST, 1)), 5)
        self.assertEqual(len(p.build_panel(MANIFEST, 1, size=3)), 3)

    def test_members_are_frozensets(self):
        for member in p.build_panel(MANIFEST, 1):
            self.assertIsInstance(member, frozenset)

    def test_deterministic(self):
        a = p.panel_bytes(p.build_panel(MANIFEST, 7))
        b = p.panel_bytes(p.build_panel(MANIFEST, 7))
        self.assertEqual(a, b)

    def test_different_seeds_differ(self):
        a = p.panel_bytes(p.build_panel(MANIFEST, 1))
        b = p.panel_bytes(p.build_panel(MANIFEST, 2))
        self.assertNotEqual(a, b)

    def test_shared_in_every_member(self):
        for seed in range(5):
            for member in p.build_panel(MANIFEST, seed):
                self.assertTrue(SHARED <= member)

    def test_error_class_never_present(self):
        for seed in range(20):
            for member in p.build_panel(MANIFEST, seed):
                self.assertFalse(member & E_IDS)

    def test_members_only_hold_known_ids(self):
        known = {f["id"] for f in MANIFEST["faults"]}
        for member in p.build_panel(MANIFEST, 3):
            self.assertTrue(member <= known)

    def test_fraction_extremes(self):
        drawable = {f["id"] for f in MANIFEST["faults"] if f["class"] != "E"}
        for member in p.build_panel(MANIFEST, 1, fraction=0.0):
            self.assertEqual(member, SHARED)
        for member in p.build_panel(MANIFEST, 1, fraction=1.0):
            self.assertEqual(member, drawable)

    def test_fraction_is_roughly_respected(self):
        big = make_manifest(4000)
        drawable = [f for f in big["faults"] if f["class"] != "E" and not f["shared"]]
        members = p.build_panel(big, 11, size=1)
        share = len(members[0] - {f["id"] for f in big["faults"] if f["shared"]}) / len(drawable)
        self.assertTrue(0.35 < share < 0.45, share)

    def test_input_order_does_not_matter(self):
        shuffled = dict(MANIFEST)
        shuffled["faults"] = list(reversed(MANIFEST["faults"]))
        self.assertEqual(p.panel_bytes(p.build_panel(MANIFEST, 5)),
                         p.panel_bytes(p.build_panel(shuffled, 5)))

    def test_panel_bytes_is_sorted_canonical_json(self):
        members = p.build_panel(MANIFEST, 5)
        raw = p.panel_bytes(members)
        parsed = json.loads(raw.decode("utf-8"))
        self.assertEqual(parsed, [sorted(m) for m in members])
        self.assertEqual(raw, canonical_bytes(parsed))

    def test_manifest_not_modified(self):
        before = json.dumps(MANIFEST, sort_keys=True)
        p.build_panel(MANIFEST, 4)
        self.assertEqual(json.dumps(MANIFEST, sort_keys=True), before)


if __name__ == "__main__":
    unittest.main()


class SeedAndSharedTests(unittest.TestCase):
    def test_seed_must_be_an_integer(self):
        for seed in ("1", b"1", 1.0, True, None):
            with self.subTest(seed=seed):
                with self.assertRaises(TypeError):
                    p.build_panel(MANIFEST, seed)

    def test_integer_seeds_accepted(self):
        for seed in (0, 1, -5, 2 ** 70):
            with self.subTest(seed=seed):
                self.assertEqual(len(p.build_panel(MANIFEST, seed)), 5)

    def test_shared_error_class_never_reaches_a_member(self):
        bad = {"faults": [
            {"id": "hook_001", "class": "E", "requirement_ids": [], "shared": True},
            {"id": "hook_002", "class": "S", "requirement_ids": [], "shared": False},
        ], "meta": {}}
        for member in p.build_panel(bad, 1, fraction=1.0):
            self.assertNotIn("hook_001", member)
