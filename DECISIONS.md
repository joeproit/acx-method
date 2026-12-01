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
