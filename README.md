# RAOP: Runtime-Adaptive Operator Selection for Routability-Driven Placement

RAOP selects a placement operator from first-route congestion descriptors
and, when needed, a one-step probe. This repository provides the public
data and scripts for checking the results reported in the IEEE Access
manuscript and its supplementary tables.

## Main results

On 20 compatibility-processed ISPD 2015 designs, RAOP reduces the paired
geometric mean of detailed-routing design-rule violations (DRCs) as follows.

| Comparison | DRC reduction | W/T/L |
|---|---:|---:|
| RAOP vs. XPlace-Route (Fixed Legacy) | 27.49% | 18/0/2 |
| RAOP vs. No Inflation | 73.82% | 19/0/1 |
| RAOP vs. Fixed Scalar | 21.22% | 11/8/1 |
| RAOP vs. Fixed XY | 17.67% | 10/5/5 |
| RAOP vs. Fixed No-Deflation | 37.15% | 12/7/1 |

Against Fixed XY, the DRC ratio is 0.8233. Detailed-routing wirelength
increases by 0.73%, and the via count decreases by 0.42%.

On eight compatibility-processed ICCAD 2017 designs, the frozen selector
reduces the paired geometric mean of DRCs by 7.57% against the local
XPlace-Route baseline under ordinary termination rules.

The equal-route-opportunity comparison yields a 4.20% paired geometric-mean DRC reduction, with W/T/L of 3/0/5 and a median per-design change of +2.13%.

The indirect comparison with published DCGP results gives a geometric-mean
ratio of 0.9490 (5.10% lower normalized ratio), W/T/L of 7/0/13, and a
median ratio of 1.0408. Each study uses its own XPlace-Route baseline.
Published DCGP and XPlace-Route values come from Li et al., DAC 2025, Table I.

## Repository contents

- [Artifact index](ARTIFACT_INDEX.md) maps manuscript claims to public files.
- [Result inventory](RESULTS.md) explains table fields and calculations.
- [Limitations](LIMITATIONS.md) describes execution and measurement boundaries.
- [ISPD 2015](results/ispd2015/) includes the main, fixed-policy, ablation,
  state-benefit, threshold, and published-comparison records.
- [Standard ICCAD 2017](results/iccad2017_standard/) and
  [equal-route ICCAD 2017](results/iccad2017_equal_route/) contain the two evaluations.
- [Audits](audit/), [protocols](protocols/), [code](code/), and
  [provenance](provenance/) document implementation and input processing.

## Experimental environment

Placement used NVIDIA GeForce RTX 4090 GPUs with 24 GB per GPU,
Python 3.10.20, and PyTorch 2.6.0 with CUDA 12.4. ISPD 2015 placement
used seed 0, deterministic execution, and 20 CPU threads.
Detailed routing used Cadence Innovus v22.30-s003_1 and NanoRoute.
The local XPlace-Route Legacy tolerance is 0.01. RAOP uses 0.005 in
its Legacy branch. See the [environment record](protocols/ispd2015/innovus_environment_manifest.md).

## Measurement and aggregation

Tables II and III average matched experiment/E4 ratios arithmetically.
Table IV and Table S8(a) use the geometric mean of RAOP/control ratios.
Win/tie/loss counts compare unrounded measurements. Lower values win.

In the standard three-run evaluation, DRC, wirelength, and via counts
were invariant across routing repeats. Routing time (RT) is their
arithmetic mean. Table S13 identifies two single-run quality observations.
No-Deflation and RAOP share one on `matrix_mult_a`. Fixed XY uses the
other on `matrix_mult_b`. These observations retain the original placement
time (PT) and three-run mean RT. The returned seconds in S13 are excluded
from RT.

The Table S10 Default rows come from separate threshold-sensitivity
placement runs. Their final placement DEFs are byte-identical to the
corresponding RAOP DEFs in Table S8. Each batch retains its own PT and RT.

## Interpretation boundaries

The experiments used compatibility-processed inputs. Nine ISPD 2015
designs had fence-region constraints removed. The reported measurements
are specific to this flow and do not represent official contest scores.

The equal-route control matches 15 counted optimization rounds and 16
global-router evaluations per variant and design. Wall time, computation,
and routing cost may differ. DCGP normalization compares separate studies
and does not establish identical inputs or routing flows.

## Verification

Run these commands from the repository root with Python 3.8 or later.

```bash
sha256sum -c provenance/SHA256SUMS
python3 scripts/recompute_reported_results.py
```

The script checks Tables II–X, the supplementary measurements and
aggregates in Tables S8–S13, and both panels of Fig. 4. It uses the
Python standard library and requires no placement or routing tools.

## Data availability and restrictions

The public tables support numerical verification. Original and processed
benchmark inputs, LEF and DEF files, raw Innovus logs, per-repeat reports,
licence settings, and internal paths are excluded. End-to-end execution
requires separate access to the inputs, implementation, and licensed tools.
See [NOTICE.md](NOTICE.md) for reuse conditions.

## Versioning

This revision incorporates the corrected experimental records, recomputed
aggregates, and complete fixed-policy controls. Earlier evidence releases
remain available for historical reference. Use the revision corresponding
to the manuscript under review.
