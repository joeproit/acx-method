"""Fault manifest loader and validator. Standard library only.

A manifest file is a JSON object with a "faults" array and a "meta" object.
See schemas/manifest.schema.json.
"""

import json
import re

TOP_FIELDS = ("faults", "meta")
FAULT_FIELDS = ("id", "class", "requirement_ids", "shared")
META_FIELDS = ("seeder", "created", "ledger_hash")
CLASSES = ("S", "C", "O", "E")
DRAWN_CLASSES = ("S", "C", "O")

_HASH = re.compile(r"^[0-9a-f]{64}$")


class ManifestError(ValueError):
    """Raised when a manifest file or one of its faults is invalid."""


def _check_fault(fault, index):
    where = "fault %d" % index
    if not isinstance(fault, dict):
        raise ManifestError(where + ": not an object")
    missing = [f for f in FAULT_FIELDS if f not in fault]
    if missing:
        raise ManifestError(where + ": missing field " + ", ".join(missing))
    extra = sorted(set(fault) - set(FAULT_FIELDS))
    if extra:
        raise ManifestError(where + ": unknown field " + ", ".join(extra))
    fault_id = fault["id"]
    if not isinstance(fault_id, str) or not fault_id.strip():
        raise ManifestError(where + ": id must be a non-empty string")
    where += " (" + fault_id + ")"
    if fault["class"] not in CLASSES:
        raise ManifestError(where + ": unknown class")
    requirements = fault["requirement_ids"]
    if not isinstance(requirements, list):
        raise ManifestError(where + ": requirement_ids is not an array")
    for name in requirements:
        if not isinstance(name, str) or not name.strip():
            raise ManifestError(where + ": requirement_ids must be non-empty strings")
    if len(set(requirements)) != len(requirements):
        raise ManifestError(where + ": duplicate requirement id")
    if not isinstance(fault["shared"], bool):
        raise ManifestError(where + ": shared must be true or false")
    if fault["shared"] and fault["class"] == "E":
        raise ManifestError(where + ": a shared fault cannot be class E")


def _check_meta(meta):
    if not isinstance(meta, dict):
        raise ManifestError("meta: not an object")
    missing = [f for f in META_FIELDS if f not in meta]
    if missing:
        raise ManifestError("meta: missing field " + ", ".join(missing))
    extra = sorted(set(meta) - set(META_FIELDS))
    if extra:
        raise ManifestError("meta: unknown field " + ", ".join(extra))
    for name in ("seeder", "created"):
        if not isinstance(meta[name], str) or not meta[name].strip():
            raise ManifestError("meta: " + name + " must be a non-empty string")
    if not isinstance(meta["ledger_hash"], str) or not _HASH.match(meta["ledger_hash"]):
        raise ManifestError("meta: ledger_hash must be 64 lowercase hex characters")


def validate_manifest(doc):
    """Validate a manifest object. Returns the same object, or raises."""
    if not isinstance(doc, dict):
        raise ManifestError("manifest is not an object")
    missing = [f for f in TOP_FIELDS if f not in doc]
    if missing:
        raise ManifestError("missing field " + ", ".join(missing))
    extra = sorted(set(doc) - set(TOP_FIELDS))
    if extra:
        raise ManifestError("unknown field " + ", ".join(extra))
    faults = doc["faults"]
    if not isinstance(faults, list):
        raise ManifestError("faults is not an array")
    seen = set()
    for index, fault in enumerate(faults):
        _check_fault(fault, index)
        if fault["id"] in seen:
            raise ManifestError("fault %d: duplicate id %s" % (index, fault["id"]))
        seen.add(fault["id"])
    _check_meta(doc["meta"])
    return doc


def load_manifest(path):
    """Read a manifest file, validate it and return it."""
    with open(path, "r", encoding="utf-8") as handle:
        try:
            doc = json.load(handle)
        except ValueError as exc:
            raise ManifestError("not valid JSON: " + str(exc))
    return validate_manifest(doc)
