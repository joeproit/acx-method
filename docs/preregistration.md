# Pre-registration: ACx compared with RFC-directed testing

Status: draft v0.3. This protocol is not registered until this file is committed, tagged prereg-v1, and the hash of the sealed fault manifest is recorded. No arm runs before then.

## Claims under test

Claim A covers phases 1 and 2. The protocol stages of ACx (pre-registration, control calibration, dual-path verification and boundary disclosure) make conformance findings less often falsely positive, less often over-claimed, and more reproducible than the closest prior approach, at comparable detection yield.

Claim B covers phase 3. The Normative Elevation stage lets ACx be applied to specifications that lack explicit MUST and SHALL language, producing requirements that independent readers agree on, with findings whose reliability follows the authority tiers.

Not claimed: that ACx generates better inputs, that it finds more bugs than RFC-directed testing, that one-violation-per-specimen testing is new, or that automated extraction of implied rules is new. See prior-work.md.

## Arms

A0 is a grammar and mutation fuzzer on JWS headers, with a differential oracle across a panel of implementations. A1 is differential testing only, on a hand-built specimen set, with no RFC oracle. A2 is the RFC-directed baseline: rule extraction from MUST and SHALL sentences, one violating specimen per rule, and an oracle with an either-acceptable class, with no pre-registration, no control calibration and no boundary disclosure. A2 is reimplemented from the public description of the patent, so it approximates the original. A3 is full ACx.

Three ablations remove one stage from A3 each: A3-C without Control Calibration, A3-D without Dual-Path Verification, A3-B without Boundary Disclosure. Pre-registration is assessed through a deviation log (H7) and not by ablation. Phase 3 uses A3 only, with the readers as the experimental variable.

## Targets and ground truth

Phase 1 is controlled. One reference JWS verifier carries faults that can be switched on. The counts are frozen at registration. Twenty S faults each violate exactly one requirement of RFC 7515 or RFC 7519, and four of them are shared by every panel member. Eight C faults involve two interacting requirements. Six O faults are behavior defects tied to no MUST or SHALL. Five E items are variations the RFC permits, and these must not be reported as faults. For arms A0 and A1 the panel is five variants of the reference verifier, each carrying a random forty percent of the non-shared faults.

The faults are chosen by an independent seeder who is not an operator of any arm, by seeded random sampling from the requirement ledger and not by hand. The manifest is sealed and its SHA-256 recorded at registration. Operators see it only after every arm has run.

Phase 2 is natural. It uses the eight JWT libraries at pinned versions, plus PyJWT 2.11.0 against 2.12.0 as a known before and after for the critical header requirement. It is descriptive only and is adjudicated by two reviewers reading code and documentation.

Phase 3 uses one specification without explicit normative language, chosen before registration from a pool such as RFCs published before March 1997, with at least two independent open implementations. The two readers share no contact during elevation.

## Hypotheses and decision rules

H1, attribution. Of findings that match a seeded fault, the fraction naming the correct requirement, scored by a blind adjudicator. The prediction is at least 0.95 for A3 and at most 0.60 for A0 and A1. A3 is expected to match A2 here and no advantage over A2 is claimed. The hypothesis fails if A3 is below 0.90.

H2, false positives. The count of E items or unseeded behaviors reported as faults. The prediction is that A3 reports fewer than A2, and A3-C reports more than A3. It is supported if this holds in at least two of three replicate runs. Exact counts are reported with no p-values because the sample is small.

H3, yield parity. Recall on S faults is predicted at 0.90 or more for A3 and within 0.10 of A2. On O faults, A3 is predicted to detect at most one of six, and the report lists them as untested.

H4, shared-fault blind spot. On the four shared S faults, A1 is predicted to find none and A2 and A3 at least three. This repeats a known limit of differential testing and serves as a check on the harness. If A1 finds them, the harness is audited before anything else runs.

H5, over-claiming. An independent reviewer counts claims in each report that go beyond the tested scope. The prediction is an average of at most one per report for A3, lower than both A2 and A3-B.

H6, reproducibility. An independent runner, given only the published protocol and specimens and no contact with the analyst, is predicted to reproduce at least 0.90 of A3 findings and fewer for A2. A finding is reproduced when the requirement identifier and the verdict both match.

H7, deviations. Descriptive. Every departure from this document is logged with date and reason, and the count is reported.

H8, reader agreement. In phase 3, two independent readers elevate requirements. Agreement is the share of the union that both readers produced with matching statements, judged blind, and Cohen's kappa is reported on a shared candidate list. The prediction is 0.80 or more. Below 0.60 the hypothesis fails, and between 0.60 and 0.80 the result is partial and the stage is described as needing tighter rules.

H9, tier separation. In phase 3, findings from tier 3 and 4 entries are confirmed less often than findings from tier 1 and 2 entries. Confirmation means a maintainer or specification owner agrees the behavior is a defect or, if none replies by a stop date fixed at registration, a blind two-reviewer decision from the specification text, errata and implementation documentation. If the rates are equal or reversed the tiers add nothing and are dropped from the claim.

## Overall decision

For Claim A, if H2 and H5 are both supported with H3 parity, ACx adds measurable value over RFC-directed testing and the novelty claim stands as a protocol claim. If only one is supported, only that stage is claimed. If neither is, the claim reduces to ACx as a teachable packaging of RFC-directed testing, and public descriptions change to say so.

For Claim B, if H8 reaches 0.80 and H9 is supported, Normative Elevation is described as validated on one specification. Otherwise it is described as designed and unproven.

All outcomes are published, including null results.

## Procedure

First, freeze the requirement list from RFC 7515 and RFC 7519 and record its hash, and freeze the phase 3 specification. Second, the seeder builds the fault set and seals the manifest. Third, commit this document, tag prereg-v1, and optionally register it on the Open Science Framework. Fourth, run the arms in random order, with three replicates wherever a component is randomized. Fifth, adjudicate blind, then unseal the manifest. Sixth, run the independent reproduction for H6. Seventh, in phase 3, run two independent elevation passes, adjudicate for H8, then test and run the confirmation process for H9. Last, publish the findings with the code.

## Threats to validity

Seeded faults favor methods that test one requirement per specimen, so A2 and A3 start with an edge over A0 and A1. The compound and out-of-scope items and the permitted variations offset this in part. A2 is a reimplementation, and the analyst who runs A3 may run A2 with more care than its authors would, so a different operator should run A2 where possible. Phases 1 and 2 cover one specification family and phase 3 adds one more, which is still a single case. The samples are small and results are directional. Readers in phase 3 may be people or automated tools. At least one reader must be a person, and the report states which readers were used, because agreement between readers of the same kind is inflated. Maintainer confirmation may not arrive in time, which weakens H9. Elevation can invent requirements, and the tiers, the two-reader rule and the testability condition are the controls whose effect H8 and H9 measure. The compiled harness given to operators is not secure against inspection, so operators agree not to unpack it.

## Reporting

Pilot figures are reported as pilot results and never as results of the full study.
