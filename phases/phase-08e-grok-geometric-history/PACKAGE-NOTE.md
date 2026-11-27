# Phase 8E Audit Package - Note

Added to this repo 2026-11-27 from Phase8E_Complete_Audit_Package.zip, uploaded by Yasmine. All 38 files from the package are in this folder, phases/phase-08e-grok-geometric-history/ (18 text, code and JSON files, 4 PNG plots, 16 NPY data arrays).

## Which Phase 8E this is
Researcher: Grok, continuing from Gemini's Phase 8D (geometric history line). Memo dated 27 November 2026. This is NOT Grok's smooth-flow-in-R4 Phase 8E (see phases/phase-08e-grok-smooth-flow-r4.md). The project now has two different Phase 8Es, filed separately, like the three Phase 8Ds before them.

## Contents in brief
Experiments A-F, 12-patch icosahedral shell, S2 in R4, Rule C coupling J_ij = exp(-d_amb / l) * G(d_int) with l = 0.5, xi = 1.2, XX+YY Hamiltonian in the conserved N=3 excitation sector (dimension 220):
- A, action relationship across 7 schedules: full-matrix Pearson correlation between A_ij and I(i:j) is 0.420 on the linear schedule; action tracks network-averaged MI more stably than individual pairs.
- B, Magnus: fidelity exact vs exp(Omega_1) = 0.99940, vs exp(Omega_1 + Omega_2) = 0.99983; sampled commutator norm about 0.136. Omega_1 (integrated action) already determines the unitary to high accuracy at these timescales.
- C, closed-cycle memory: fidelity after geometric return 0.328 vs initial; after attempted quantum echo 0.035. The memo itself states the residual is ordinary dynamical accumulation, not a Berry phase.
- D, fold order: mean MI across all six orders lies in [0.0820, 0.0828], geometric deviation at most about 0.003. Measurable but SMALL, which differs in size from Gemini 8D's reported AB vs BA effect (fidelity 0.624, geometry difference about 1.34) in its 6-excitation model. Different sector, different settings; the two results are filed as reported and the size discrepancy is an open reconciliation item.
- E, recursive memory: peak instantaneous max-MI 0.525, final mean MI 0.095 (full detail in the memo and expE_history.json).
- F, adiabatic comparator: see Phase8E_Research_Memo.md and expF_results.json.

## Status
As reported by Grok, reproducible from phase8e_research.py per REPRODUCIBILITY.md, which also lists the package's own limitations (N=3 sector only, coarse Omega_2 quadrature, echo is a reversed schedule not an exact inverse, adiabatic run starts from a product state not the ground state). Not yet audited by ChatGPT at the time of filing.
