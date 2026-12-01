# The ACx method

ACx tests the reject side of a specification. A standard says what an implementation must refuse, and most test suites only check what it accepts. ACx builds one specimen per requirement and records whether the implementation refuses it, and why.

Hypotheses are written down before any specimen runs, and the plan is frozen with a hash. The findings then define the published suite, so the suite follows the evidence and not the other way round.

## The seven stages

Stage 1, Normative Elevation. Many specifications state requirements without MUST or SHALL. This stage writes each implied requirement as an explicit statement, records where in the text it came from, and gives it an authority tier. Two readers work separately and an entry survives only if both produced it and one specimen could break it. For a specification that already uses explicit keywords this stage reduces to confirming those entries. It is designed and has not yet been tested on a specification without keywords.

Stage 2, Requirement Extraction. The requirements that apply to the behavior under test are collected into a ledger. Each entry carries an identifier, the source text, the statement, and its tier. Requirements that cannot be tested, or that fall outside the scope of the run, go to a separate exclusion list with a reason.

Stage 3, Specimen Design. Each specimen breaks exactly one ledger requirement and is otherwise valid. Compound specimens, which combine two requirements, are labelled as such and kept apart.

Stage 4, Control Calibration. Before results are trusted, the harness is checked. Known-good input must be accepted, and each specimen must fail for the intended reason only. A specimen that fails for any other reason is repaired or dropped.

Stage 5, Dual-Path Verification. Each result is confirmed by two independent routes, for example the verdict itself and the implementation's own error output or source. A result that only one route supports is reported as unconfirmed.

Stage 6, Classification. Each result is labelled so that findings can be compared across implementations: compliant, non-compliant, or not determinable. Findings that rest on inferred requirements are reported as interpretations until the owner of the specification confirms them.

Stage 7, Boundary Disclosure. Every report states what was not tested: the requirements excluded, the configurations not run, the versions not checked. A finding is read against that boundary.

## Authority tiers

Tier 1 is a requirement stated as normative in the text. Tier 2 is normative by structure, such as a grammar, a schema or a required field. Tier 3 is inferred from descriptive prose. Tier 4 is inferred from the behavior of a reference implementation or from test vectors.

Findings from tiers 1 and 2 are reported as violations. Findings from tiers 3 and 4 are reported as interpretations until confirmed.

## What the method does not claim

ACx is not a fuzzer. Specimens are built from the text of the standard and are not mutated at random. It is not a certification: passing the suite shows that the tested requirements were met and nothing more. It does not claim to have introduced specification-driven or differential testing. The published work it builds on is listed in prior-work.md.

## Runs so far

Published runs so far cover the critical header rule of RFC 7515 in eight JWT libraries, and RFC 5652 SignedData in the .NET managed CMS verifier. No other standard has been tested. Both specifications use explicit MUST language, so Stage 1 would reduce to confirming the stated requirements. Both runs were made before the method was written down in this form.
