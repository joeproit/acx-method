# Prior work

This is the single register of work that ACx builds on or sits beside. It comes from a limited search and is not a systematic review. Where something was not found, that means it was not found in this search. Other documents in this repository refer here and do not repeat these entries.

## Closest work

US patent 10897484B2 describes RFC-directed differential testing of X.509 certificate validation. It takes sentences that carry RFC 2119 keywords as rules, builds a certificate for each rule that violates it, uses an oracle derived from the RFC, attributes each bug to the rule it violates, and works with a single implementation. ACx shares these steps for extraction, specimen design and classification, and claims no advantage over them. https://patents.google.com/patent/US10897484

## Differential and mutation testing

Frankencerts, Brubaker and others, IEEE S&P 2014: random mutation of real certificates with differential comparison. https://www.cs.utexas.edu/~shmat/shmat_oak14.pdf

Mucert, Chen and Su, FSE 2015: guided differential testing of certificate validation. https://cs.unibg.it/esecfse_proceedings/fse15/p793-chen.pdf

NEZHA, IEEE S&P 2017: differential testing that does not depend on the domain. https://www.ieee-security.org/TC/SP2017/papers/390.pdf

## Test vectors and conformance methodology

Project Wycheproof, now maintained under C2SP: test vectors for known attacks and implementation faults in cryptographic libraries. Its authors state that passing the tests does not show a library to be secure. https://github.com/C2SP/wycheproof

ISO/IEC 9646-1:1994 describes conformance testing methodology, including per-test verdicts, repeatability of results and conformance test reports.

## Automated extraction of requirements from specification text

arXiv 2606.29124 extracts testable constraints from RFC text, covering MUST statements and other rule-like sentences. arXiv 2507.00378 generates conformance tests from RFC 2119 keywords. arXiv 2504.18050 derives oracles from RFC text and notes that differential analysis cannot find bugs shared across implementations. arXiv 2511.17977 synthesizes formal protocol specifications from natural language for test generation. These bear on Stage 1 and Stage 2. The authority tiers and the two-reader rule were not found in them.

## JWT

JWTeemo, NDSS 2026, applies grammar-based testing with differential analysis to JWT libraries. Its authors report an evaluation of 43 libraries in 10 languages with 31 vulnerabilities found in 17 libraries. https://www.ndss-symposium.org/wp-content/uploads/2026-f697-paper.pdf

A study of JWT verification libraries in the Node.js ecosystem reports specification violations and inconsistent verification between libraries, using differential methods. https://zenodo.org/records/18790206

CVE-2026-32597 records that PyJWT before version 2.12.0 accepted unknown critical header extensions, which violates RFC 7515 section 4.1.11. It was fixed in 2.12.0. https://nvd.nist.gov/vuln/detail/CVE-2026-32597

Tervoort, Three New Attacks Against JSON Web Tokens, Black Hat USA 2023, is relevant and has not yet been reviewed here.

## Pre-registration and evaluation practice

Gross, 2020, registers a pre-registration for cyber security user studies on the Open Science Framework. https://research.ncl.ac.uk/cascade/outputs/evidence-basedmethods/pre-registrations

arXiv 2602.09292 proposes a registered report template for software engineering experiments.

Klees and others, CCS 2018, and Schloegel and others, IEEE S&P 2024, set out how fuzzers should be evaluated. They concern evaluation of tools and not pre-registration of a conformance campaign.

Pre-registration was found in these fields. It was not found applied to conformance or vulnerability testing campaigns, within the limits of the search.

## Where ACx differs

The components above are established. What ACx adds is a protocol around them: hypotheses registered before specimens run, tiered requirements with a two-reader rule for implied ones, a calibration stage that tests the harness before results are trusted, two independent routes to every result, and a mandatory statement of what was not tested. Whether these additions measurably improve results is the question the comparison in preregistration.md is built to answer.

## .NET and PowerShell literature

Searched on 30 November 2026 with two web queries, one for conformance testing of .NET cryptography and CMS SignedData verifiers, one for PowerShell certificate validation testing against RFC 5280. The searches were not exhaustive. They found no published negative-specimen conformance work for .NET or PowerShell cryptography. They found ETSI TS 119 124-4 (2016), which defines conformance testing for CAdES baseline signatures, a profile built on CMS. https://etsi.org/deliver/etsi_TS/119100_119199/11912404/01.01.01_60/ts_11912404v010101p.pdf They also found a 2010 Microsoft SDK blog post noting that SignedCms verifies a CAdES message but ignores the CAdES-specific checks. https://blogs.msdn.microsoft.com/winsdk/2010/08/06/compliance-of-net-security-libraries-about-verifying-a-cms-advanced-electronic-signatures-cades-message/ Neither covers RFC 5652 reject behavior in the .NET managed verifier. No claim of priority is made.

## Earlier work by the author

Four public repositories predate the written method: PSCryptoPatterns, PSCertPatterns, PSCMSPatterns and JWTPatterns. They were published through Cyguin LLC, of which the author is a co-founder, and are at https://github.com/cyguin. ACx is developed separately from Cyguin. The JWT results were recorded at pinned versions: jsonwebtoken 9.0.3, jose 5.10.0, fast-jwt 5.0.6, PyJWT 2.13.0, python-jose 3.5.0, golang-jwt v5.2.2, lestrrat-go/jwx v2.1.4 and Microsoft.IdentityModel 8.18.0.
