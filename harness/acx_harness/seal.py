"""Canonical JSON sealing. Standard library only.

canonical_bytes() is the one definition of the byte form that gets hashed, so
the digest does not move with key order, whitespace or the platform locale.
See DECISIONS.md, entries 16 to 19 and 28.
"""

import hashlib
import json
import sys

USAGE = "usage: python -m acx_harness.seal path.json"


class SealError(ValueError):
    """Raised when an object cannot be turned into canonical bytes."""


def canonical_bytes(obj):
    """Return the canonical UTF-8 JSON form of obj."""
    try:
        text = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise SealError("cannot encode: " + str(exc))
    return text.encode("utf-8")


def seal(obj):
    """Return the lowercase hex SHA-256 of canonical_bytes(obj)."""
    return hashlib.sha256(canonical_bytes(obj)).hexdigest()


def main(argv):
    """Print the seal of one JSON file. Returns the exit code."""
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        with open(argv[0], "r", encoding="utf-8") as handle:
            obj = json.load(handle)
        print(seal(obj))
    except (OSError, ValueError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
