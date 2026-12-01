# acxmethod.com: changes

Replace each section body with the text below. Section numbers and headings stay as they are unless a heading is given. The changes do five things: route all contact through the site form, add the repository, show seven stages, add two short statements that were missing (how ACx differs, and pre-registration), and tighten the wording throughout.

## Global changes

Contact goes through the form on the site only. Remove every mailto link and every published email address, including any joe@cyguin.com. The form's receiving address is set on the server and does not appear on the page.

The repository is https://github.com/joeproit/acx-method. Link it in the footer and in the Evidence section once it is public. Do not link it while it is private.

No page on the site links to cyguin.com. The example repositories at github.com/cyguin stay linked as evidence, with their publisher stated once in section 04.

## Header and hero

Tagline stays: Adversarial conformance testing.

Headline stays: Test what your parser must reject.

Sub-line: Most test suites show that valid input is accepted. ACx checks that invalid input is refused, and refused for the right reason.

Buttons stay: Discuss a pilot, Read the method.

## 01 Some failures never raise an error.

A platform can accept input its specification says it must reject, with no exception, warning or log entry. ACx turns a specification's reject rules into runnable tests and records where implementations disagree.

Worked example. RFC 7515 section 4.1.11 requires a verifier to reject a token that lists a critical header extension it does not understand. Eight JWT libraries were tested in default configuration at pinned versions. Six accepted the token. jose 5.10.0 and PyJWT 2.13.0 rejected it. PyJWT accepted such tokens before version 2.12.0 (CVE-2026-32597). These are recorded results for the versions tested and not a claim about every release.

Planned targets: JSON, XML and YAML parsers, URL parsing, and language runtimes and compilers. No results are published for these.

## 02 If you build on it, you inherit it.

Valid-input tests can miss the broken path. Production may show no error. An application can be out of specification without anyone knowing. Two components built on different libraries can disagree. Replacing a library or a runtime can change behavior silently.

ACx delivers a list of accepted and rejected specimens and a statement of what the corpus does not cover.

Call to action stays: See what your platform accepts.

## 03 Seven stages

Hypotheses are written down before any specimen runs.

1. Normative Elevation. For specifications that state requirements without MUST or SHALL. In design, and not yet tested on a published specification.
2. Requirement Extraction. Collect the requirements that apply to the behavior under test.
3. Specimen Design. Build inputs that each break exactly one requirement and are otherwise valid.
4. Control Calibration. Check the harness: good input is accepted and each specimen fails for the intended reason only.
5. Dual-Path Verification. Confirm each result by two independent routes.
6. Classification. Label each result so findings can be compared.
7. Boundary Disclosure. State what was not tested.

How ACx differs. ACx is not a fuzzer and does not claim to have introduced specification-driven or differential testing. It builds on conformance and differential testing and adds a protocol around them: registered hypotheses, one requirement per specimen, calibrated controls, two checks per result and a stated boundary. A pre-registered comparison against the closest published approach is planned. The prior work is listed in the repository.

## 04 Evidence

Results are recorded in public repositories. Test counts show what was run and do not establish independent conformance across implementations. The repositories below were published through Cyguin LLC, of which the author is a co-founder.

jwtpatterns. Critical header handling under RFC 7515: 8 library versions, 9 variants, 72 recorded results. Result JSON was byte-identical across runs for the PyJWT harness after its dependency was pinned. This was not checked for the other seven.

pscmspatterns. Seven specimens against the .NET managed CMS verifier. Two RFC 5652 requirements were not enforced by CheckSignature(): the mandatory contentType signed attribute, and the signing-certificate-v2 hash binding.

pscryptopatterns. 27 PowerShell cryptography and class reference implementations, 581 Pester tests reported.

pscertpatterns. PowerShell certificate classes, 254 Pester tests reported. The class count on the live site is 17 and earlier notes say 14. Check the repository and use its number.

## 05 Learn it, then run it on your code

Workshop. A working session where engineers learn the seven stages on a specification they choose.

Pilot. ACx is run on one of your parsers or verifiers. You receive the specimen corpus, the classified results and a statement of coverage gaps. Pricing is fixed per pilot and quoted individually.

Who it is for: maintainers of parser, verifier and protocol libraries; security, library and compliance engineers; and teams building on platforms who need to know where those platforms fail silently.

## 06 About

Joe Proveaux is a systems architect and infrastructure engineer with more than 20 years in IT, based in Duluth, Minnesota. He wrote the method. ACx is new and he is looking for first pilot teams.

## 07 Contact

Heading stays: Start a pilot conversation.

Form fields stay: name and email (required), what do you maintain (required), specification and notes (optional). Submissions are stored to answer the enquiry and are not added to a mailing list. Please do not include secrets or sensitive code.

Do not show an alternative email address. If the form is down, the page says so and asks visitors to try again later.

## Footer

ACx Method, Duluth, Minnesota. Supporting repositories are public. © 2026 Joe Proveaux. Page views are counted as daily totals only, with no tracking of individual visitors.

## Open decisions

Whether to show stage 1 on the site before it has been tested. The text above shows it with an in-design label. The alternative is six stages and one sentence about a seventh.

The class count for pscertpatterns.

Whether the pre-registration statement in section 03 stays as a method rule or becomes a link to the registration once prereg-v1 is tagged.

A license for the repository. None is set, so all rights are reserved until one is chosen.

When to make the repository public. Until then the footer says nothing about it.
