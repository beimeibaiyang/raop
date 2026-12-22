# Result inventory

## ISPD 2015 main comparison

`results/ispd2015/main/table1_e0_e1_e4.csv` is the authoritative 20-instance
machine-readable source for the manuscript's E0 (no inflation), E1 (original
legacy), and E4 (RAOP) comparison. It includes the placement times recovered
from the corresponding placement-run summaries. The final row contains the
arithmetic mean of the 20 matched experiment/E4 ratios used in Table II of the manuscript.

The E4 comparison must be read together with the processed-input boundary in
the root README. In particular, these are not official ISPD 2015 contest
scores and do not imply that the original fence constraints were retained.

## ISPD 2015 controls

`results/ispd2015/ablations/` contains the final 20-instance CSVs for
Fixed Scalar (E2), Fixed XY (E2b), Fixed No-Deflation (E2c), static selector
(E3), and branch-removal controls (E5a–E5c). The file
`table2_ablation_average_ratios.csv` gives the arithmetic means for Table III,
including the E4 reference row. Tables II and III use experiment/E4.

### Fixed policies and observed states

Under `results/ispd2015/`, `fixed_policy/S8_full_policy_per_design.csv`
contains 100 rows (20 designs by five policies). Strip the leading `mgc_`
from main and ablation identifiers to join these records. DRWL is in
micrometres, Vias and DRC are counts, and PT and RT are seconds.
`fixed_policy/S8a_fixed_policy_summary.csv` reports the geometric mean of
RAOP/control and W/T/L for four controls by five metrics. Table IV uses
the DRC, PT, and RT rows. The Fixed XY DRC ratio is 0.8233 (17.67% reduction,
10/5/5). Fixed No-Deflation has 12/7/1 DRC wins/ties/losses.

`state_benefit/S9_state_benefit_groups.csv` uses alternative/Scalar DRC.
`state_benefit/figure4_points.csv` reports x from the decision trace
and y = ln(Scalar DRC / alternative DRC). Panel (a) has 19 H/V observations
with XY as the alternative. Panel (b) uses the 14 observed probe gains
with No-Deflation as the alternative. The high-H/V group has a geometric
mean of 0.9122 and W/T/L of 4/0/1.

### Timing and provenance

`quality_provenance/S13_single_run_quality_observations.csv` identifies
the shared No-Deflation/RAOP quality observation on `matrix_mult_a` and
the Fixed XY observation on `matrix_mult_b`. Quality_note flags these in
S8 and the applicable local S12 row. The original PT and mean RT remain
in the tables. Returned_seconds_not_RT is excluded from timing aggregates.

`threshold_sensitivity/S10_routed_threshold_sensitivity.csv` covers three
designs, nine configurations, and seven distinct final layouts. Defaults
match the corresponding S8 RAOP DEFs byte for byte. PT and RT come from
the separate sensitivity batch. The classification audit records selector
replays and should not supply S10 placement times. The perturbed Legacy
case uses the RAOP tolerance, distinct from the fixed baseline.

### Published comparison

`published_comparison/S12_DCGP_and_XPlaceRoute_all_metrics.csv` labels the
local and published rows separately. Published DCGP and XPR (XPlace-Route)
measurements are from Li et al., DAC 2025, Table I
(DOI 10.1109/DAC63849.2025.11133117).
`published_comparison/S11_common_baseline_normalized_DRC.csv` uses those
counts to compute (local RAOP / local XPR) / (published DCGP / published XPR).
Across 20 matched design names the geometric mean is 0.9490, the normalized
ratio is 5.10% lower, W/T/L is 7/0/13, and the median is 1.0408 (Table X).

### Selector stability (Table V)

`results/ispd2015/thresholds/` contains the decision-stability and redacted
classification-change records used for the one-at-a-time threshold
perturbation analysis. `results/ispd2015/decision_trace/` contains the raw
selector descriptors and normalized margins shown in the decision trace.
These files are evidence about selector decisions, not a new independent
benchmark suite.

## ICCAD 2017 standard comparison (Tables VI and VII)

`results/iccad2017_standard/` contains the eight E0, E1, and E4 result rows
under the ordinary operator termination rules. These files reproduce the
30.44% E4-versus-E0 and 7.57% E4-versus-E1 paired geometric-mean DRC
reductions, their W/T/L counts, and the descriptive arithmetic ratios in the
manuscript.

## ICCAD 2017 equal-route control (Tables VIII and IX)

The two final CSVs cover eight compatibility-processed designs. E1-EQ/G1 and
E4-EQ/G4 each have 15 counted route-optimization rounds and 16 global-routing
candidates per design, as recorded in the redacted audit. The primary DRC
aggregate is the paired geometric ratio:

```text
exp(mean(log(DRC_E4-EQ / DRC_E1-EQ))) = 0.958013
```

This equals a `-4.198711%` aggregate change. The same data give `3/0/5`
DRC wins/ties/losses and a `+2.128495%` median per-design change.

Placement time is matched from each variant's corresponding placement-run
summary. Its paired geometric E4-EQ/E1-EQ ratio is `1.051135`
(`+5.113501%`), with a `+6.786848%` median change and `2/0/6` W/T/L.
