# Slice 2: sealed seeder

Intent is set in docs/preregistration.md. This slice needs slice 1 merged.

Code blocks here are indented and not fenced. Do not add triple-backtick fences to any file.

## Who runs this

An independent seeder runs this slice in a private repository or private working directory. The seeder is a person who is not an operator of any arm of the comparison. The repository owner is an operator and must not run this slice, read its private output, or review its private pull request. If the person running the slice is an operator, stop.

The split exists for blinding. Arm operators must not learn which faults exist, which requirements they map to, or which are shared.

## Inputs

The slice 1 repository at a pinned commit, with the hash recorded before work starts. If the hash is blank, stop. The text of RFC 7515 and RFC 7519 placed by the seeder as inputs/rfc7515.txt and inputs/rfc7519.txt. There is no network access in this slice. If either file is missing, stop.

## What is public and what is private

Public, and committable to the harness repository after review: ledger.json, excluded.json, dist/verifier.pyz, dist/members.json, attestation.json and tests/test_blackbox.py.

Private, never committed to the public repository and never shown to operators: manifest.json with the full fault mapping and rationale, the hook source and its build inputs, the sampling seed, DECISIONS_PRIVATE.md, and the private tests.

## Constraints

Standard library only. Python 3.11. Fixed inputs and seed give identical outputs. No em dashes or double dashes in prose, comments or documents. No tool-specific metadata files in any repository.

## Steps

1. Build the ledger in two independent passes by two readers with no shared notes. Each pass lists every sentence in RFC 7515 and RFC 7519 that carries an uppercase RFC 2119 keyword (MUST, MUST NOT, SHALL, SHALL NOT, REQUIRED). The passes are merged by adjudication. An entry is kept only if both passes found it and it fits the slice 1 ledger schema, with tier T1 and readers_agreed 2.
2. Split by scope. ledger.json holds only entries that apply to an HS256 compact-serialization verifier and can be broken by one specimen. Everything else goes to excluded.json with a reason code: NOT_HS256, NOT_COMPACT, NOT_VERIFIER_SIDE, NOT_TESTABLE or OTHER. excluded.json later feeds boundary disclosure.
3. Choose faults. Sample S faults from ledger.json with random.Random(seed) over sorted entry identifiers, using a seed the seeder keeps private. Do not hand-pick. The counts are fixed by the pre-registration: twenty S faults with four of them shared, eight C, six O and five E. An S fault violates exactly one ledger requirement. A C fault involves two requirements and is active only when both behaviors occur in one input. An O fault is a behavior defect tied to no MUST or SHALL, visible through verify() output or a raised exception type. An E item is a variation the standard permits: the reference chooses one allowed behavior and the hook switches to another allowed one, and the private manifest quotes the sentence that permits both.
4. Implement all thirty-nine hooks in the private copy of the verifier using the slice 1 mechanism. Hook identifiers are opaque, starting at F001. New decision points may be added and each addition is logged in DECISIONS_PRIVATE.md. The unfaulted path must give byte-identical Result values to slice 1 on the slice 1 test corpus. Delete the test_hook demonstration hooks.
5. Build the panel with the slice 1 build_panel on the private manifest, using a second private seed, size 5 and fraction 0.40. The four shared S faults appear in every member.
6. Build the compiled harness. dist/verifier.pyz is made with the standard library zipapp module and exposes verify(token: str, key: bytes, member: str, now: int) -> Result when its path is added to sys.path. Valid members are T, which has all thirty-nine faults on, and P1 to P5, the panel. There is no member without faults. members.json lists those six names only. No fault identifier, requirement identifier or manifest field may appear in the archive or in members.json.
7. Leak check. A test unpacks the archive and fails if any extracted file name, function name, string literal or comment contains rfc7515, rfc7519, a section number pattern, the words MUST or SHALL, a ledger entry identifier or a fault identifier.
8. Private verification. For each fault, a private test shows that switching it on changes the verdict on at least one specimen and that the change matches the manifest. For each E item, a private test confirms that both behaviors are permitted.
9. Write attestation.json with slice1_commit, ledger_hash, excluded_hash, manifest_hash (using the slice 1 seal function on manifest.json), blackbox_sha256 (of dist/verifier.pyz), seed_commitment (SHA-256 of the sampling seed), members and created. It holds hashes only and no mapping.

## Stop conditions

Stop and record the reason in report.json if the person running the slice is an operator or the slice 1 commit hash is blank; if either standard's text is missing; if fewer than twenty-four in-scope breakable ledger entries survive adjudication; if the two passes disagree on more than thirty percent of their union, in which case log the disagreement so the pre-registration can be revisited; if a fault cannot be built without changing the Result dataclass; if any step would put a fault identifier, requirement identifier or mapping into a public file; if the unfaulted path stops matching slice 1; or if you are tempted to write specimens, run an arm, or document the faults for operators.

## Done

The public files exist as listed and pass tests/test_blackbox.py, including the leak check. The private tests pass. The hashes in attestation.json recompute from the files. DECISIONS_PRIVATE.md is complete and report.json is valid.

## Out of scope

Specimens, arms, analysis, operator documentation of faults, committing or tagging the pre-registration, and phase 2 or phase 3 work.

## Review

A person other than the repository owner reviews the private pull request and the private tests. The repository owner reviews only the public files and recomputes every hash in attestation.json. Only after the hashes check out does the owner commit the pre-registration, tag prereg-v1 and record the attestation. Operators then receive dist/verifier.pyz and dist/members.json only. This is a research repository, so sign-off is manual.

## Known limit

A zipapp does not hide anything from a determined reader. Operators agree not to unpack it, and the pre-registration records this as a threat.

## Report

report.json has these keys: slice (the string slice2), status (done or stopped), public_files (list), private_file_count (integer), ledger_entries (integer), excluded_entries (integer), fault_counts (an object with S, C, O and E), hashes (copied from attestation.json), decisions_count (integer) and stop_reason (string or null). It holds no mapping and no identifiers.
