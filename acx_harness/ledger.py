"""Requirement ledger loader and validator. Standard library only.

A ledger file is a JSON array of entry objects. See schemas/ledger.schema.json.
"""

import json

FIELDS = (
    "id", "source_doc", "source_section", "source_text",
    "statement", "tier", "readers_agreed", "falsifiable",
)
TIERS = ("T1", "T2", "T3", "T4")
_STRING_FIELDS = ("id", "source_doc", "source_section", "source_text", "statement")


class LedgerError(ValueError):
    """Raised when a ledger file or one of its entries is invalid."""


def _check_entry(entry, index):
    where = "entry %d" % index
    if not isinstance(entry, dict):
        raise LedgerError(where + ": not an object")
    missing = [f for f in FIELDS if f not in entry]
    if missing:
        raise LedgerError(where + ": missing field " + ", ".join(missing))
    extra = sorted(set(entry) - set(FIELDS))
    if extra:
        raise LedgerError(where + ": unknown field " + ", ".join(extra))
    for name in _STRING_FIELDS:
        if not isinstance(entry[name], str):
            raise LedgerError(where + ": " + name + " must be a string")
    if not entry["id"].strip():
        raise LedgerError(where + ": id is empty")
    if not entry["statement"].strip():
        raise LedgerError(where + " (" + entry["id"] + "): statement is empty")
    if entry["tier"] not in TIERS:
        raise LedgerError(where + " (" + entry["id"] + "): unknown tier")
    agreed = entry["readers_agreed"]
    if isinstance(agreed, bool) or not isinstance(agreed, int) or agreed < 0:
        raise LedgerError(
            where + " (" + entry["id"] + "): readers_agreed must be an integer of 0 or more")
    if not isinstance(entry["falsifiable"], bool):
        raise LedgerError(where + " (" + entry["id"] + "): falsifiable must be true or false")


def validate_ledger(entries):
    """Validate a list of entries. Returns the same list, or raises LedgerError."""
    if not isinstance(entries, list):
        raise LedgerError("ledger is not an array")
    seen = set()
    for index, entry in enumerate(entries):
        _check_entry(entry, index)
        if entry["id"] in seen:
            raise LedgerError("entry %d: duplicate id %s" % (index, entry["id"]))
        seen.add(entry["id"])
    return entries


def load_ledger(path):
    """Read a ledger file, validate every entry and return the list."""
    with open(path, "r", encoding="utf-8") as handle:
        try:
            entries = json.load(handle)
        except ValueError as exc:
            raise LedgerError("not valid JSON: " + str(exc))
    return validate_ledger(entries)
