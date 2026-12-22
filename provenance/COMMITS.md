# Code provenance

## Evidence revision for IEEE Access

This revision synchronizes four corrected measurements across the main
results and fixed-policy controls. It adds E2b, E2c, S8–S13, and Fig. 4 data
and recomputes the affected aggregates. The experimental implementation
identifier below remains unchanged. The evidence revision is identified
by the repository revision and `provenance/SHA256SUMS`.

## ICCAD 2017 equal-route-opportunity control

- Experiment commit: `c7c43fdaf309543a07bb72050b79bdd709e79324`
- Commit subject: `experiment: add equal route budget control`
- Public implementation evidence: `code/equal_route_budget_implementation.diff`
- Dataset: eight compatibility-processed ICCAD 2017 designs
- Seed: `0`; deterministic mode: `True`

The experiment commit identifier is retained because it is also published in
`code/EQUAL_ROUTE_EXPERIMENT_COMMIT.txt`. The code-only diff exposes the
controller changes without asserting that an undistributed ancestor is
externally verifiable. The protocol and verifier record the corresponding
experimental procedure.

## ISPD 2015 selector

`protocols/ispd2015/SELECTOR_PROTOCOL.md` records the five selector thresholds,
gate order, probe behavior, and evaluation boundary used by E4 and its controls.
