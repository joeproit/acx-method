<p align="center">
  <img src="assets/banner.svg" alt="ACx, adversarial conformance testing" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-draft-e8590c?style=flat-square" alt="status: draft">
  <img src="https://img.shields.io/badge/stages-7-5f3dc4?style=flat-square" alt="stages: 7">
  <a href="https://acxmethod.com"><img src="https://img.shields.io/badge/site-acxmethod.com-0b7285?style=flat-square" alt="site: acxmethod.com"></a>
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

The draft protocol for a pre-registered comparison against the closest prior approach is in docs/preregistration.md.

Rules for how credit is given in this repository and on the site are in docs/attribution.md.

The build specifications for the test harness are in slices/. The working copy for acxmethod.com is in site/.

## Status

The method is described and the comparison protocol is in draft. No results from the comparison exist yet. Normative Elevation, the first stage, is designed and has not been tested on a published specification.

## Contact

Released under the MIT License. See LICENSE.

Joe Proveaux, Duluth, Minnesota. Contact through https://acxmethod.com
