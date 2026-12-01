"""Tests for acx_harness.verifier: the plain path and the fault hooks."""

import base64
import hashlib
import hmac
import json
import unittest

from acx_harness import verifier as v

KEY = b"k" * 32
NOW = 1000

DUP_HEADER = b'{"alg":"HS256","alg":"HS256"}'


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def make(header, payload, key=KEY, raw_header=None, raw_payload=None):
    """Build a token. raw_header/raw_payload bypass JSON encoding of a part."""
    head = raw_header if raw_header is not None else json.dumps(header).encode()
    body = raw_payload if raw_payload is not None else json.dumps(payload).encode()
    signing = b64(head) + "." + b64(body)
    sig = hmac.new(key, signing.encode("ascii"), hashlib.sha256).digest()
    return signing + "." + b64(sig)


GOOD = make({"alg": "HS256"}, {"sub": "x"})
EXPIRED_TOKEN = make({"alg": "HS256"}, {"exp": 1})
BAD_ALG_TOKEN = make({"alg": "HS512"}, {})
DUP_TOKEN = make(None, {}, raw_header=DUP_HEADER)


class RaisingRegistry:
    """Stand-in registry where any read at all is a bug."""

    def _boom(self, *args, **kwargs):
        raise AssertionError("registry was read")

    __getitem__ = __iter__ = get = _boom


class UnfaultedTests(unittest.TestCase):
    def check(self, token, reason, now=NOW):
        res = v.verify(token, KEY, frozenset(), now)
        self.assertEqual(res.reason, reason)
        self.assertEqual(res.accepted, reason == v.OK)

    def test_accepts_valid(self):
        self.check(GOOD, v.OK)

    def test_malformed_structure(self):
        self.check("a.b", v.MALFORMED_STRUCTURE)
        self.check("a.b.c.d", v.MALFORMED_STRUCTURE)

    def test_bad_base64url(self):
        self.check(GOOD + "=", v.BAD_BASE64URL)   # stray padding on the sig
        self.check("a+b.c.d", v.BAD_BASE64URL)    # standard, not url-safe
        self.check("a.b.c", v.BAD_BASE64URL)      # too short to decode

    def test_bad_header_json(self):
        for raw in (b"[1]", b"not json", b"\xff\xfe"):
            with self.subTest(raw=raw):
                self.check(make(None, {}, raw_header=raw), v.BAD_HEADER_JSON)

    def test_duplicate_header_member(self):
        self.check(DUP_TOKEN, v.DUPLICATE_HEADER_MEMBER)

    def test_bad_alg(self):
        for header in ({"alg": "none"}, {"alg": "HS512"}, {}, {"alg": 5}):
            with self.subTest(header=header):
                self.check(make(header, {}), v.BAD_ALG)

    def test_crit_invalid(self):
        for crit in ([], "x", [""], [1], ["alg"], ["x", "alg"]):
            with self.subTest(crit=crit):
                self.check(make({"alg": "HS256", "crit": crit}, {}),
                           v.CRIT_INVALID)

    def test_crit_unsupported(self):
        self.check(make({"alg": "HS256", "crit": ["ext"]}, {}),
                   v.CRIT_UNSUPPORTED)

    def test_bad_signature(self):
        self.check(make({"alg": "HS256"}, {}, key=b"z" * 32), v.BAD_SIGNATURE)

    def test_bad_payload_json(self):
        self.check(make({"alg": "HS256"}, None, raw_payload=b"[1]"),
                   v.BAD_PAYLOAD_JSON)

    def test_time_claims(self):
        self.check(make({"alg": "HS256"}, {"exp": 1000}), v.EXPIRED)
        self.check(make({"alg": "HS256"}, {"exp": 1001}), v.OK)
        self.check(make({"alg": "HS256"}, {"nbf": 1001}), v.NOT_YET_VALID)
        self.check(make({"alg": "HS256"}, {"nbf": 1000}), v.OK)
        # bool and str are not ints, so neither claim fires
        self.check(make({"alg": "HS256"}, {"exp": True}), v.OK)
        self.check(make({"alg": "HS256"}, {"exp": "1"}), v.OK)

    def test_reasons_are_closed_set(self):
        for token in (GOOD, "a", "a.b.c"):
            res = v.verify(token, KEY, frozenset(), NOW)
            self.assertIn(res.reason, v.REASONS)


class HookTests(unittest.TestCase):
    def test_empty_faults_never_reads_registry(self):
        registry = RaisingRegistry()
        self.assertTrue(v.verify(GOOD, KEY, frozenset(), NOW, registry=registry).accepted)
        self.assertFalse(v.verify("a.b", KEY, frozenset(), NOW, registry=registry).accepted)

    def test_three_hooks_registered(self):
        self.assertEqual(
            set(v.REGISTRY), {"test_hook_a", "test_hook_b", "test_hook_c"})

    def test_hooks_use_distinct_decision_points(self):
        points = {point for point, _ in v.REGISTRY.values()}
        self.assertEqual(len(points), len(v.REGISTRY))
        self.assertLessEqual(points, v.DECISION_POINTS)

    def reason_for(self, token, faults):
        return v.verify(token, KEY, frozenset(faults), NOW).reason

    def test_hook_a_only_touches_its_point(self):
        self.assertEqual(self.reason_for(BAD_ALG_TOKEN, []), v.BAD_ALG)
        self.assertEqual(self.reason_for(BAD_ALG_TOKEN, ["test_hook_a"]), v.OK)
        self.assertEqual(self.reason_for(EXPIRED_TOKEN, ["test_hook_a"]), v.EXPIRED)
        self.assertEqual(self.reason_for(DUP_TOKEN, ["test_hook_a"]),
                         v.DUPLICATE_HEADER_MEMBER)

    def test_hook_b_only_touches_its_point(self):
        self.assertEqual(self.reason_for(EXPIRED_TOKEN, []), v.EXPIRED)
        self.assertEqual(self.reason_for(EXPIRED_TOKEN, ["test_hook_b"]), v.OK)
        self.assertEqual(self.reason_for(BAD_ALG_TOKEN, ["test_hook_b"]), v.BAD_ALG)

    def test_hook_c_only_touches_its_point(self):
        self.assertEqual(self.reason_for(DUP_TOKEN, []), v.DUPLICATE_HEADER_MEMBER)
        self.assertEqual(self.reason_for(DUP_TOKEN, ["test_hook_c"]), v.OK)
        self.assertEqual(self.reason_for(EXPIRED_TOKEN, ["test_hook_c"]), v.EXPIRED)


if __name__ == "__main__":
    unittest.main()