# Access and reproducibility limitations

1. The benchmark inputs are not distributed. The evaluated ISPD 2015 and
   ICCAD 2017 inputs are compatibility-processed datasets; their hashes are
   provenance anchors rather than redistributed benchmark content.
2. Cadence Innovus execution took place in a restricted institutional
   environment. The raw logs, reports, licence configuration, and complete
   environment are not available for external redistribution.
3. In the routine three-run evaluation, routing quality was invariant and
   reported RT is the arithmetic mean. Table S13 documents two single-run
   quality observations (No-Deflation and RAOP on `matrix_mult_a`, Fixed XY
   on `matrix_mult_b`). Their returned seconds are excluded from RT. Original
   PT and three-run mean RT are retained. Repeat-level dispersion cannot be
   assessed from the public aggregates.
   Table S10 uses a separate timing batch. Its Default placements match the
   S8 RAOP DEFs byte for byte. The public records do not specify a repeat
   count for S10 RT or include the underlying DEFs for direct inspection.
4. The equal-route-opportunity control equalizes the stated event counts only;
   it is not an equal-compute or equal-wall-time experiment.
5. The evidence supports the finite, processed benchmark comparisons recorded
   here. It does not support statistical-significance claims or broad
   population-level generalization.
6. The complete XPlace/RAOP source tree is not distributed. The public
   implementation diff and protocol document the equal-route controller but do
   not by themselves reproduce the licensed end-to-end flow.
7. Table X uses within-study normalization against XPlace-Route. The
   published values in S11 and S12 come from Li et al., DAC 2025, Table I.
   Differences in processing and routing flows may affect the comparison.
