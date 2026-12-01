"""Panel builder. Standard library only.

Draws panel members from a manifest that has already been validated. The draw
is member-major, so the same manifest and seed always give the same panel.
See DECISIONS.md, entries 23 to 27 and 29.
"""

import random

from acx_harness.manifest import DRAWN_CLASSES
from acx_harness.seal import canonical_bytes


def build_panel(manifest, seed, size=5, fraction=0.40):
    """Return `size` members, each a frozenset of fault ids.

    Shared faults land in every member, class S, C and O faults are drawn with
    probability `fraction`, class E faults are never drawn. `seed` must be an
    integer; anything else raises TypeError.
    """
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    rng = random.Random(seed)
    faults = manifest["faults"]
    shared = sorted(
        f["id"] for f in faults
        if f["shared"] and f["class"] != "E"
    )
    drawable = sorted(
        f["id"] for f in faults
        if not f["shared"] and f["class"] in DRAWN_CLASSES
    )
    members = []
    for _ in range(size):
        member = set(shared)
        for fault_id in drawable:
            if rng.random() < fraction:
                member.add(fault_id)
        members.append(frozenset(member))
    return members


def panel_bytes(members):
    """Canonical bytes for a panel, with every member sorted."""
    return canonical_bytes([sorted(member) for member in members])
