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
