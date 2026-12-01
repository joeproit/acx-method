<p align="center">
  <img src="../assets/banner.svg" alt="ACx, adversarial conformance testing" width="100%">
</p>

Conformance harness for the slice 1 requirement ledger, fault manifest, canonical sealing and panel builder. Standard library only. Run the suite with python3 -m unittest.

## What it is

This folder holds the mechanics for the pre-registered comparison in docs/preregistration.md. It builds the machinery and runs nothing. No arm of the comparison is run here, no fault is chosen, and no real ledger or manifest is stored. Those come from later slices and from people other than the author of the harness.

The reference verifier checks compact HS256 tokens in a fixed order and returns one reason from a closed set. Switchable fault hooks can change a single decision point. Three demonstration hooks, test_hook_a, test_hook_b and test_hook_c, show the mechanism and are removed before any real fault set exists. Hook names are neutral on purpose, so a name never says which requirement it relates to.

## Parts

The verifier is in acx_harness/verifier.py. With an empty fault set the hook registry is never read.

The requirement ledger is in acx_harness/ledger.py with its schema in schemas/ledger.schema.json. Each entry carries an id, the source text, an explicit MUST or SHALL statement, an authority tier from T1 to T4, a count of agreeing readers and a falsifiability flag.

Canonical sealing is in acx_harness/seal.py. It turns a JSON object into one fixed byte form and prints its SHA-256. Key order and whitespace do not change the hash.

The fault manifest is in acx_harness/manifest.py with its schema in schemas/manifest.schema.json. It records each fault, its class, the requirements it relates to, and who prepared it and when.

The panel builder is in acx_harness/panel.py. Given a manifest and an integer seed it draws the same panel every time. Shared faults appear in every member, error-class faults in none.

## Run it

Python 3.11 or later, standard library only:

    python3 -m unittest

To seal a JSON file:

    python3 -m acx_harness.seal path/to/file.json

The command prints the hash and nothing else. It exits 2 on a wrong argument count and 1 on an unreadable or invalid file.

## Layout

    acx_harness/   verifier, ledger, seal, manifest, panel
    schemas/       ledger and manifest schemas
    tests/         one test file per module, and a layout check
    DECISIONS.md   every judgment call, numbered
    report.json    result of the slice

tests/test_layout.py fails if the tree gains or loses a file, so the layout above is enforced.

## Decisions

DECISIONS.md lists every judgment call made while building, with the reason. Entry 21 is the one departure from the build specification: the manifest loader has its own module. Entry 30 records why this README is longer than the three lines the specification allowed.
