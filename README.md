<p align="center">
  <img src="assets/banner.svg" alt="ACx, adversarial conformance testing" width="100%"> 
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-draft-ff7a57?style=flat-square&labelColor=171a1f" alt="status: draft">
  <img src="https://img.shields.io/badge/stages-7-a3a9b5?style=flat-square&labelColor=171a1f" alt="stages: 7">
  <img src="https://img.shields.io/badge/license-MIT-a3a9b5?style=flat-square&labelColor=171a1f" alt="license: MIT">
  <a href="https://acxmethod.com"><img src="https://img.shields.io/badge/site-acxmethod.com-ff7a57?style=flat-square&labelColor=171a1f" alt="site: acxmethod.com"></a>
</p>

Most test suites show that valid input is accepted. ACx checks that invalid input is refused, and refused for the right reason.

Each specimen is a malformed but structurally valid input that breaks exactly one requirement of a standard. If an implementation accepts it, the result is a finding tied to one clause of one standard. If it rejects it, the method checks that the rejection came from the clause under test and not from some other defect in the specimen.

The method is written down so that other people can run it. Hypotheses are registered before any specimen runs, every result is checked by two independent routes, and every report says what was not tested.

<p align="center">
  <img src="assets/stages.svg" alt="The seven ACx stages" width="100%">
</p>

## What is here

The method itself is in docs/method.md: the seven stages and the four tiers of requirement authority.

Published work that ACx builds on, and the places where it differs, is in docs/prior-work.md. Read it before reading any claim of novelty.

The protocol for a pre-registered comparison against the closest prior approach is in docs/preregistration.md. Version 0.3 is fixed at the tag prereg-v1, so any later change to it is visible as a new version.

Rules for how credit is given in this repository and on the site are in docs/attribution.md.

The build specifications for the test harness are in slices/. The harness itself is in harness/, with its own README. The working copy for acxmethod.com is in site/.

## Run the harness

The harness needs Python 3.11 or later and nothing else. From the repository root:

    cd harness
    python3 -m unittest

The suite checks the reference verifier and its fault hooks, the requirement ledger, canonical sealing, the fault manifest, the panel builder and the file layout. It runs no comparison and holds no real fault catalog.

## Status

The method is described and the comparison protocol is registered. No results from the comparison exist yet. Normative Elevation, the first stage, is designed and has not been tested on a published specification. Earlier runs of the other stages are listed in docs/method.md, with the standards and versions they covered.

## License and contact

Released under the MIT License. See LICENSE.

Joe Proveaux, Duluth, Minnesota. Contact through https://acxmethod.com
