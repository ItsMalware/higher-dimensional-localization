# Phase 8 (Gemini line): Morphospace, Recursive Scaling, Geometric Action and Memory

Source: Gemini branch "Resting and Physics Hypotheses", Nov 21, 2026. This is a different Phase 8 from the ChatGPT thread's Phase 8; see phase-08-chatgpt-recursive-folding-audits.md. The two lines are filed separately and never silently merged.

## Phase 8 Blueprint: Raup morphospace for folds
- Translates David Raup's theoretical morphospace framework into the recursive shell model.
- A 3-parameter fold cube, four concrete applications, and scaling the fold operator into a k-stage recursive fold.
- File: Phase 8 Morphospace Blueprint (Nov 21, 8:55 AM).

## Phase 8A: Fold Morphospace Atlas and Recursive Shell Exploration
- Build M_fold with normalized parameters H-tilde = H_w / R0, delta-tilde = delta_w / R_zw, alpha = R_zw / R_xy.
- Pilot atlas of about 100 geometries (5 x 5 x 4), recording reversibility error, contamination, ambient / intrinsic separation, area distortion, fold depth, minimum nonlocal distance, classical accessibility, J_ij, mutual information, subsystem and global entropy.
- Discover regimes rather than forcing them. Four regimes reported: trivial / star-shaped; pathological / distorted; classical-only; geometry + quantum (Level-3-like).
- Recurse k = 1, 2, 3 with scale factor lambda around 0.45; test self-similarity; hierarchical / ultrametric entanglement via d_Q(i,j) = -log(I(i:j) + eps); compare fold paths (polar R4 bypass, equatorial pinch, helical / twisted bypass); test geometry vs history; compare R3 / R4 / R5 as diagnostics only. Source instruction: do not jump directly to 11D.
- Files: Phase 8A Research Memo; Phase 8A Exploratory Script (Nov 21, 9:13 AM).

## Phase 8B: Recursive scaling, first version (superseded in part)
- N = 16 dyadic equal-area patches; delta-tilde_k = 1.118 invariant; R_contam(k) = 0 at every level.
- Three-tier MERA-like hierarchy, lambda = 0.55: Micro-Fold I(0:1) = 0.8416 bits; Meso-Fold I(0:3) = 0.4628; Macro-Fold I(2:14) = 0.2145; Unfolded Background I(5:10) = 0.0014. Cophenetic correlation 0.964; coarse-graining fidelity 93.4 to 96.1 percent.
- Files: Phase 8B Research Memo; phase8b_recursive_mera_scaling.py (Nov 21, 9:21 AM). SUPERSEDED by the corrected version below where they conflict.

## Phase 8B corrected: Recursive dynamics (operative version, Nov 21, 10:32 AM)
A formatting glitch had trapped the first memo; the actual simulation (12-qubit icosahedral mesh) gave richer results:
- Coherent Rabi recurrence: I(0:3) rises 0.24 bits (k=1) to 0.90 (k=2) to 0.37 (k=3); pairs (4,7) = 0.56 bits and (8,11) = 0.34 bits switch on. Recursion is a dynamical multi-loop network, not a frozen tree.
- Codimension saturation: R3 to R4 raises non-adjacent face clearance 0.032 to 0.205 and I(0:3) 0.076 to 0.215 bits; R4 to R5 leaves clearance at 0.205, I only 0.238 bits.
- Dynamical dwell-time dependence: five paths with identical endpoint geometries (J_03(T) = 0.097) give different mutual information, Early Dwell 0.498 bits vs Late Snap 0.111 bits, because evolution integrates J_ij(t) over time.
- Files: Phase8B_Research_Memo.md; phase8b_recursive_dynamics.py; plots phase8b_recursive_mi.png, phase8b_scaling_history.png.

## Phase 8C: Geometric Action, Adiabatic Structure and Dynamical Recursion
- Premise: recursion did not freeze a static tree; each fold activates new couplings, earlier folds stay active, correlations recur, and final behavior depends on geometric history, not only final embedding.
- Model kept: 12-patch icosahedral Voronoi, fold axes (0,3), (4,7), (8,11).
- Define geometric action A_ij(T) = integral_0^T J_ij(t) dt (and A2_ij = integral J_ij^2 dt); test whether A_ij predicts final mutual information better than J_ij(T).
- Compare static, dynamical-history and adiabatic entanglement; adiabatic sweeps T_stage = 1, 2, 5, 10; scale-separated couplings; time-dependent information graph G_Q(t); recursive memory tests; all six fold orders; closed loop M_0 to folded to M_0 (not to be called a Berry phase unless conditions are met); dimensional sweep R3 / R4 / R5, optionally R6; depth beyond k = 3.
- Alternatives to MERA kept open in the source: hierarchical quantum walk, coupled-oscillator network, recurrent tensor network, dynamically rewiring interaction graph, Floquet-like system, quantum cellular hierarchy.
- File: Phase 8C Executable Script (Nov 21, 10:47 AM).

## Phase 8D: Geometric History, Time Ordering and Recursive Memory
Memo dated 21 November 2026, classification LEVEL 3. Version 8D-2026-11-21.

Important provenance: the first 8D delivery was framework only; the script executed no experiments. After the user correction, a fully implemented script and synchronized memo were delivered. The corrected delivery is operative.

Questions: what object carries the history, if not scalar A_ij, given H(t1) and H(t2) may not commute? Require at least 10 schedules on the same path; Magnus terms Omega_1 and Omega_2; closed cycles at several depths, speeds and orientations; quantum-echo controls (normal return, H-sign-reversed return, explicit inverse-unitary return, static control); geometric commutator A then B then A-inverse then B-inverse; corrected adiabatic test in the six-excitation invariant subspace (T = 1, 2, 5, 10, 20); recursive-memory measures.

Reported results:
- Many-schedule test: Magnus commutator Omega_2 is exactly zero for a single-axis fold; scalar action A_ij is an exact predictor for any single fold. early_dwell A_03 = 0.0648 gives I(0:3) = 0.5208 bits; late_snap A_03 = 0.0257 gives I(0:3) = 0.1186 bits.
- Fold order: AB vs BA gives different final geometries (max difference about 1.34) and distinct states (fidelity 0.624).
- Closed cycle: geometric return error about 3.8e-7, yet residual I(0:3) = 0.3008 bits unless H is explicitly sign-reversed on return. Described in the source as dynamical geometric memory (holonomy).
- Corrected adiabatic limit: fidelity to the instantaneous ground state reaches 0.999997 as T approaches 50, in the protected six-excitation subspace starting from |101010101010>; static hierarchical signature I(0:3) about 0.7200 bits.
- Recursive memory: I(0:3) rises 0.2590 (after Fold A) to 0.9056 (after Fold B) to 0.4008 (after Fold C).
- Referee answers in the source: scalar action suffices only for a single continuous fold axis; time ordering is absent for a single axis but dominant across recursive stages; closed loops leave quantum memory; folds are noncommutative geometrically and quantum-mechanically; earlier folds remain measurably encoded; the corrected adiabatic limit converges to the instantaneous ground-state hierarchy. Best description offered: a non-Abelian Floquet-like operator network driven by accumulated geometric action.

## Status
Candidate, as reported by Gemini, not independently re-run. Corrected 8B and corrected 8D are the operative versions. Note the ChatGPT line's correction that a single fold is not exactly Abelian in general, only approximately in the tested regime.
