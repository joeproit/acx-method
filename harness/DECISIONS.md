# Decisions

Part 1, verifier.

1. Segments are decoded strictly. A segment whose length is one more than a multiple of four, or whose re-encoding differs from the input (non-zero trailing bits), is BAD_BASE64URL.
2. NaN, Infinity and -Infinity in JSON are rejected as invalid JSON.
3. Duplicate member names are detected at any nesting level of the header, not only the top level. The last value wins in the parsed object.
4. In the crit check, structural problems and entries that name a header parameter with a fixed meaning (alg, crit, typ, kid and similar) are checked across the whole list first and give CRIT_INVALID. Only if the list is valid and holds a name outside the supported set, which is empty, does the result become CRIT_UNSUPPORTED. A repeated name is not treated as invalid.
5. Booleans are not integers for exp and nbf. A non-integer exp or nbf is ignored.
6. A hook can turn a failure into a pass at its decision point. If the segments are structurally undecodable, the verifier still returns the original failure, because later steps cannot run without decoded data.
7. verify() takes an optional registry argument so the test for the empty fault set can pass a registry that raises on any access. The default is the module registry.
8. Each of the three demonstration hooks forces a pass at its own decision point: test_hook_a at the algorithm step, test_hook_b at the time-claims step, test_hook_c at the duplicate-member step.

Part 2, ledger.

9. A ledger file is a JSON array of entry objects. An empty array is valid.
10. Entries with a field outside the eight named fields are rejected, so a typo in a field name cannot pass silently.
11. The id and statement fields must be non-empty after trimming spaces. The other three string fields must be strings but may be empty, because a Tier 4 entry may have no source text.
12. The statement is not checked for the words MUST or SHALL. The spec lists three rejection cases (duplicate ids, unknown tiers, empty statements) and this check would be a fourth. It can be added later without changing the file format.
13. readers_agreed must be an integer of 0 or more. A boolean does not count as an integer. falsifiable must be a boolean, so 1 and 0 are rejected.
14. The validator stops at the first problem and names the entry by position and, where available, by id.
15. validate_ledger is public as well as load_ledger, so the validator can be tested without writing files. The schema file is checked against the code by a test, so the two cannot drift apart.

Part 3, sealing and the manifest schema.

16. NaN and Infinity raise SealError. They are not JSON, json.load accepts them by default, and a hash over them would not be reproducible against a stricter parser. canonical_bytes uses allow_nan=False and the command line reports it as an ordinary one-line error.
17. canonical_bytes is the single definition of the byte form. seal() only hashes it, so nothing else can drift from it. Sorted keys, tight separators, UTF-8, no trailing newline.
18. The manifest is validated in code as well as described by the schema, because Part 4 reads its shape. A test pins the schema to the module constants, as with the ledger, so the two cannot drift.
19. ledger_hash must be 64 lowercase hex characters, and seeder and created must be non-empty strings. An empty provenance field is a mistake, not a choice.
20. Duplicate fault ids are rejected, and duplicate requirement_ids within one fault too.
21. The manifest loader lives in its own module, acx_harness/manifest.py, instead of in seal.py. Sealing stays a pure object-to-bytes step and Part 4 takes an already-loaded manifest. This departs from the file list in the spec.
22. The command line exits 2 on a wrong argument count and 1 on an unreadable or invalid file, printing one line to stderr in each case and never a traceback. The usage line goes to stderr, so stdout carries the hash and nothing else.

Part 4, panel builder.

23. build_panel returns frozensets, so membership is the natural question. Sorting happens only in panel_bytes, which is the only thing that produces output bytes.
24. A fault that is both shared and class E is rejected at validation rather than silently resolved. The two rules contradict each other and the manifest is where to say which one wins.
25. The draw is member-major: the outer loop is the member, the inner loop is the sorted fault ids. Shared faults consume no draws, so adding one does not reshuffle the rest.
26. seed must be a plain integer and goes straight to random.Random. A boolean is rejected, as it is for readers_agreed in the ledger, and so is a float that happens to equal an integer. Nothing is normalised, so a caller who changes the seed type changes the panel; entry 29 gives the reason.
27. build_panel filters class E out of the shared list too, not only out of the drawable list. Entry 24 makes shared-and-E unreachable through the loader, but the invariant that E never appears belongs to the builder, so it does not depend on the caller having validated first. build_panel does not call validate_manifest: a malformed manifest is the loader's business, and a builder that rejects its own input duplicates a check that already exists.

Later changes.

28. canonical_bytes raises SealError for TypeError as well as ValueError, so a dictionary with mixed key types reports through the same exception as NaN. JSON files cannot produce mixed keys, so the command line was never affected, but a Python caller should not have to know that a second exception type exists. The original message is kept in the text.
29. build_panel raises TypeError rather than coercing the seed. random.Random would accept bytes, str and float, and each of those produces a different panel for what looks like the same seed, so the acceptance set is stated once instead of inherited from a library detail.

Documentation.

30. The specification allowed a README of three lines about the folder. This README is longer, at the owner's request, so that the folder can be read without the rest of the repository. It adds no code and changes no behavior.
