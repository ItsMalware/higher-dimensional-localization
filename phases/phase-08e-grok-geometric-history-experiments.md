# Phase 8E (Grok, geometric-history line): Experiments A-F - Action, Magnus, Memory, Fold Order

Source: Phase8E_Complete_Audit_Package.zip, uploaded by Yasmine 2026-11-27. Researcher: Grok, continuing from Gemini's Phase 8D. Memo dated 27 November 2026.
Full package, code, data and plots: phase-08e-grok-geometric-history/ in this same phases folder (memo, phase8e_research.py, post_analysis.py, JSON results, PNG plots, NPY arrays, reproducibility notes).

This is a different Phase 8E from Grok's smooth-flow-in-R4 Phase 8E (phase-08e-grok-smooth-flow-r4.md). Two Phase 8Es, filed separately.

## Model
12-patch icosahedral shell, S2 in R4, Rule C coupling J_ij = exp(-d_amb / l) * G(d_int), l = 0.5, xi = 1.2, XX+YY Hamiltonian in the conserved N=3 excitation sector (dimension 220). Piecewise-constant unitary evolution via matrix exponential. Initial states are localized product configurations.

## Experiments and reported results
- A, Action relationship: 7 schedules (linear, early-dwell, late-snap, sigmoid, smoothstep, smootherstep, cosine) on the same single-fold path. Full-matrix Pearson correlation between A_ij and I(i:j) = 0.420 on the linear schedule. Action tracks network-averaged mutual information more stably than individual pairs.
- B, Magnus and time ordering: fidelity exact vs exp(Omega_1) = 0.99940; vs exp(Omega_1 + Omega_2) = 0.99983; sampled commutator norm about 0.136. Omega_1, directly proportional to integrated action, already determines the unitary to high accuracy at these timescales, even though the Hamiltonians do not exactly commute.
- C, Geometric memory, closed cycle M_0 to M_1 to M_2 to M_0: fidelity after geometric return 0.328 vs initial; after attempted quantum echo 0.035. The memo states the residual is ordinary dynamical accumulation from a non-commuting sequence, not a geometric (Berry) phase, and that the reversed-schedule echo does not restore the initial state under the piecewise approximation.
- D, Fold order: mean pairwise MI after ABC, ACB, BAC, BCA, CAB, CBA all lie in [0.0820, 0.0828]; geometric deviation from base embedding at most about 0.003. Measurable but small. OPEN RECONCILIATION: Gemini's Phase 8D reported a much larger AB vs BA effect (state fidelity 0.624, geometry difference about 1.34) in a 6-excitation model. Different sector and settings; both filed as reported.
- E, Recursive information memory: successive folds A, then B, then partial A, then C, tracking the full I(i:j, t) matrix. Peak instantaneous max-MI 0.525; final mean MI 0.095.
- F, Adiabatic comparator: see the package memo and expF_results.json. The reproducibility notes flag that the adiabatic run starts from a localized product state, not the instantaneous ground state.

## Limitations, as stated in the package itself
N=3 sector only (full 4096-dimensional space not used); Omega_2 is a coarse sampled quadrature; the echo is a reversed piecewise schedule, not an exact inverse unitary; no CSVs, matrices supplied as JSON / NPY dumps.

## Status
Grok-reported, reproducible from the included script, not yet audited by ChatGPT at filing.
