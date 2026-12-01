# Slice 1: reference verifier, fault switches, sealing and panel builder

Intent is set in docs/preregistration.md. This slice builds the harness mechanics only. It runs no arm and chooses no fault.

Code blocks here are indented and not fenced. Do not add triple-backtick fences to any file.

## Repository and review

Work happens on a branch named slice1-harness with a pull request to it. The repository owner reviews and merges. Do not add tool-specific metadata files to the repository. If the repository name or owner has not been set before work starts, stop and say so.

## Goal

A Python 3.11 harness using only the standard library, in four parts: a reference JWS compact verifier for HS256 with switchable faults, a requirement ledger format and validator, a manifest sealing tool, and a deterministic panel builder.

## Constraints

Standard library only, no network access, no third-party packages. The same inputs and seed give byte-identical outputs. Fault hooks have neutral names (hook_001, hook_002 and so on). No hook, function, comment or test name may suggest which requirement of which standard it relates to. The mapping from fault to requirement lives only in a sealed manifest produced in slice 2. No em dashes or double dashes in prose, comments or documents.

## Layout

    acx_harness/
      __init__.py
      verifier.py        reference verifier and hook registry
      ledger.py          ledger loader and validator
      seal.py            canonical JSON and SHA-256 sealing
      panel.py           deterministic panel builder
    schemas/
      ledger.schema.json
      manifest.schema.json
    tests/
      test_verifier.py
      test_ledger.py
      test_seal.py
      test_panel.py
    DECISIONS.md
    report.json

## Part 1: verifier

Signature:

    verify(token: str, key: bytes, faults: frozenset, now: int) -> Result

Result is a frozen dataclass with accepted (bool) and reason (str). Reason is one of a closed set:

    OK, MALFORMED_STRUCTURE, BAD_BASE64URL, BAD_HEADER_JSON, DUPLICATE_HEADER_MEMBER,
    BAD_ALG, CRIT_INVALID, CRIT_UNSUPPORTED, BAD_SIGNATURE, BAD_PAYLOAD_JSON,
    EXPIRED, NOT_YET_VALID

Unfaulted behavior, in this order:

1. The token has exactly three dot-separated segments, otherwise MALFORMED_STRUCTURE.
2. Each segment is unpadded base64url with no character outside the alphabet, otherwise BAD_BASE64URL.
3. The header decodes as UTF-8 JSON and is an object, otherwise BAD_HEADER_JSON.
4. Duplicate member names in the header object are rejected with DUPLICATE_HEADER_MEMBER. Use a strict parse hook that detects them.
5. The alg member is present, is a string and equals HS256, otherwise BAD_ALG. The value none is never accepted.
6. If crit is present it must be a non-empty list of non-empty strings, otherwise CRIT_INVALID. A name not in the verifier's supported-extension set, which is empty, gives CRIT_UNSUPPORTED. A crit entry naming a registered header parameter such as alg gives CRIT_INVALID.
7. The signature is HMAC-SHA256 over the ASCII bytes of the first two segments joined by a dot, compared in constant time, otherwise BAD_SIGNATURE.
8. The payload decodes as UTF-8 JSON and is an object, otherwise BAD_PAYLOAD_JSON.
9. If exp is present and an integer, reject when now is greater than or equal to exp, with EXPIRED. If nbf is present and an integer, reject when now is less than nbf, with NOT_YET_VALID.
10. Otherwise the result is accepted with reason OK.

Hook mechanism. A registry maps hook identifiers to functions that may change a named decision point. Decision points are enumerated constants, one per numbered step. verify() consults the registry only for identifiers present in the faults argument. With an empty set the unfaulted path runs and the registry is never read. Include exactly three demonstration hooks with identifiers test_hook_a, test_hook_b and test_hook_c, each changing a different decision point. Their identifiers start with test_hook so slice 2 can remove them without ambiguity.

## Part 2: ledger

A ledger entry has these fields: id, source_doc, source_section, source_text, statement (an explicit MUST or SHALL form), tier (T1, T2, T3 or T4), readers_agreed (integer) and falsifiable (boolean). Write ledger.schema.json and ledger.py with load_ledger(path), which validates every entry and returns a list. Reject duplicate ids, unknown tiers and empty statements. Write no real ledger entries except one clearly marked example inside the tests.

## Part 3: sealing

canonical_bytes(obj) gives UTF-8 JSON with sorted keys, comma and colon separators with no spaces, no trailing newline, and ensure_ascii false. seal(obj) returns the lowercase hex SHA-256 of canonical_bytes. Running python -m acx_harness.seal with one JSON file path as its only argument prints the hash. The manifest schema has two parts: faults, a list of objects with id, class (S, C, O or E), requirement_ids and a shared flag; and meta, with seeder, created and ledger_hash. Write no real manifest.

## Part 4: panel builder

build_panel(manifest, seed, size=5, fraction=0.40) returns size frozensets of fault identifiers, sorted for output. Faults flagged shared appear in every member. Each other S, C or O fault appears in a member with probability fraction, drawn from random.Random(seed) in sorted identifier order, member by member. E faults never appear in a panel member. Output is written with canonical_bytes.

## Tests

Run with python -m unittest. The tests cover: the unfaulted verifier accepting a valid token and returning each listed rejection reason on hand-built tokens; an empty fault set never touching the registry, checked by passing a registry that raises on access; each demonstration hook changing behavior at its own decision point only; panel builder determinism, with different seeds giving different output; shared faults appearing in every member and E faults in none; the seal staying stable when key order in the input changes; and the ledger validator rejecting each invalid case named above.

## Stop conditions

Stop and record the reason in report.json if the repository owner or name is unset, if a design choice is ambiguous and would change fault behavior (log it in DECISIONS.md and stop), if you are tempted to add a real fault, a real ledger entry, a fuzzer, a differential runner or any arm, if a third-party package or network access seems necessary, if any test needs to name a requirement of a standard to make sense, or if more than twelve files outside the layout would be needed.

## Done

All tests under tests/ pass. The file tree matches the layout plus a .gitignore and nothing else. DECISIONS.md lists every judgment call, or says there were none. report.json is present and valid.

## Out of scope

The arms and their ablations, any fault catalog, any real ledger or manifest, citations of standards inside code, any README beyond three lines about the folder, continuous integration, packaging, and phase 2 targets.

## Review

The repository owner runs the tests, searches for section numbers or requirement language in hook names and tests, confirms that test_hook identifiers are the only hooks, and checks that no file outside the layout exists. This is a research repository, so sign-off is manual.

## Report

report.json has these keys: slice (the string slice1), status (done or stopped), files (list), tests_run (integer), tests_passed (integer), decisions_count (integer) and stop_reason (string or null).
