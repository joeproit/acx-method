"""Compact HS256 verifier with switchable fault hooks.

With an empty fault set the plain path runs and the hook registry is never
touched. The hook identifiers are neutral on purpose: they say nothing about
what they do.
"""

import base64
import binascii
import hashlib
import hmac
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class Result:
    accepted: bool
    reason: str

OK = "OK"
MALFORMED_STRUCTURE = "MALFORMED_STRUCTURE"
BAD_BASE64URL = "BAD_BASE64URL"
BAD_HEADER_JSON = "BAD_HEADER_JSON"
DUPLICATE_HEADER_MEMBER = "DUPLICATE_HEADER_MEMBER"
BAD_ALG = "BAD_ALG"
CRIT_INVALID = "CRIT_INVALID"
CRIT_UNSUPPORTED = "CRIT_UNSUPPORTED"
BAD_SIGNATURE = "BAD_SIGNATURE"
BAD_PAYLOAD_JSON = "BAD_PAYLOAD_JSON"
EXPIRED = "EXPIRED"
NOT_YET_VALID = "NOT_YET_VALID"

REASONS = frozenset({
    OK, MALFORMED_STRUCTURE, BAD_BASE64URL, BAD_HEADER_JSON,
    DUPLICATE_HEADER_MEMBER, BAD_ALG, CRIT_INVALID, CRIT_UNSUPPORTED,
    BAD_SIGNATURE, BAD_PAYLOAD_JSON, EXPIRED, NOT_YET_VALID,
})

# One decision point per numbered step of the plain path.
(DP_STRUCTURE, DP_BASE64, DP_HEADER_JSON, DP_DUPLICATES, DP_ALG,
 DP_CRIT, DP_SIGNATURE, DP_PAYLOAD_JSON, DP_TIME) = range(1, 10)
DECISION_POINTS = frozenset(range(1, 10))

SUPPORTED_EXTENSIONS = frozenset()

_NAMED_PARAMETERS = frozenset({
    "alg", "jku", "jwk", "kid", "x5u", "x5c", "x5t", "x5t#S256",
    "typ", "cty", "crit", "enc", "zip",
})

_B64_ALPHABET = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
)


class _Reject(Exception):
    """Short-circuit out of the step chain with a reason."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def _b64url_decode(segment):
    """Strict, unpadded base64url -> bytes, or None."""
    if len(segment) % 4 == 1 or any(c not in _B64_ALPHABET for c in segment):
        return None
    try:
        raw = base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))
    except (binascii.Error, ValueError):
        return None
    if base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=") != segment:
        return None
    return raw


def _reject_constant(name):
    raise ValueError("non-finite number: " + name)


def _parse_object(raw):
    """Decode UTF-8 JSON that has to be an object.

    Returns (obj, saw_duplicate) or None. Duplicates are flagged anywhere in
    the document; for the returned object the last value wins.
    """
    saw_duplicate = False

    def collect(items):
        nonlocal saw_duplicate
        out = {}
        for key, value in items:
            if key in out:
                saw_duplicate = True
            out[key] = value
        return out

    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=collect,
                         parse_constant=_reject_constant)
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    if not isinstance(obj, dict):
        return None
    return obj, saw_duplicate


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _crit_problem(header):
    """Reason string if the crit header is unusable, else None."""
    if "crit" not in header:
        return None
    crit = header["crit"]
    if not isinstance(crit, list) or not crit:
        return CRIT_INVALID
    if any(not isinstance(n, str) or not n or n in _NAMED_PARAMETERS for n in crit):
        return CRIT_INVALID
    if any(n not in SUPPORTED_EXTENSIONS for n in crit):
        return CRIT_UNSUPPORTED
    return None


def _time_problem(claims, now):
    """Reason string if exp/nbf reject the token at `now`, else None."""
    exp = claims.get("exp")
    if _is_int(exp) and now >= exp:
        return EXPIRED
    nbf = claims.get("nbf")
    if _is_int(nbf) and now < nbf:
        return NOT_YET_VALID
    return None


def _force_pass(point, outcome, ctx):
    return None


# Registry: identifier -> (decision point, hook). A hook gets
# (point, outcome, ctx) and returns the outcome to use instead; None means the
# step passes. Each demonstration hook forces a pass at its own point.
REGISTRY = {
    "test_hook_a": (DP_ALG, _force_pass),
    "test_hook_b": (DP_TIME, _force_pass),
    "test_hook_c": (DP_DUPLICATES, _force_pass),
}


def verify(token, key, faults=frozenset(), now=0, registry=None):
    """Return a Result for the token under the given fault set."""
    if registry is None:
        registry = REGISTRY
    ctx = {}

    def step(point, outcome=None):
        """Run the hooks bound to this point, then raise if it failed."""
        for ident in sorted(faults):
            hook_point, hook = registry[ident]
            if hook_point == point:
                outcome = hook(point, outcome, ctx)
        if outcome is not None:
            raise _Reject(outcome)

    try:
        parts = token.split(".") if isinstance(token, str) else []

        step(DP_STRUCTURE, None if len(parts) == 3 else MALFORMED_STRUCTURE)
        # The shape still has to hold even if a hook cleared the outcome.
        if len(parts) != 3:
            raise _Reject(MALFORMED_STRUCTURE)

        decoded = [_b64url_decode(p) for p in parts]
        step(DP_BASE64, BAD_BASE64URL if None in decoded else None)
        if None in decoded:
            raise _Reject(BAD_BASE64URL)
        header_raw, payload_raw, signature = decoded

        parsed = _parse_object(header_raw)
        step(DP_HEADER_JSON, BAD_HEADER_JSON if parsed is None else None)
        if parsed is None:
            raise _Reject(BAD_HEADER_JSON)
        header, saw_duplicate = parsed

        step(DP_DUPLICATES, DUPLICATE_HEADER_MEMBER if saw_duplicate else None)

        ctx["header"] = header
        step(DP_ALG, None if header.get("alg") == "HS256" else BAD_ALG)

        step(DP_CRIT, _crit_problem(header))

        signing_input = (parts[0] + "." + parts[1]).encode("ascii")
        expected = hmac.new(key, signing_input, hashlib.sha256).digest()
        step(DP_SIGNATURE, None if hmac.compare_digest(expected, signature) else BAD_SIGNATURE)

        payload = _parse_object(payload_raw)
        step(DP_PAYLOAD_JSON, BAD_PAYLOAD_JSON if payload is None else None)
        if payload is None:
            raise _Reject(BAD_PAYLOAD_JSON)
        claims = payload[0]

        step(DP_TIME, _time_problem(claims, now))
    except _Reject as reject:
        return Result(False, reject.reason)

    return Result(True, OK)