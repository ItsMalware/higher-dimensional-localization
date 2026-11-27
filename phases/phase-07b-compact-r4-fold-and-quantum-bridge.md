# Phase 7B and 7B-R: Compact-Support R4 Fold and the Observer-Independent Quantum Bridge

Sources: Gemini branch "Resting and Physics Hypotheses" (Phase 7B prompt and result, Nov 16, 2026; Phase 7B-R audit the same day). Parallel ChatGPT line: 7B-R "Geometric Subsystem Entropy in One Clean Experiment" (Nov 18) and 7B-RL, Level 3 (Nov 19).

## Question
Repair Phase 7A: can a smooth, reversible S2 to R4 fold make finite, intrinsically distant material patches ambient-near, with zero contamination, and can an observer-independent, geometry-derived Hamiltonian H_geom then generate quantum correlations that beat every null?

## Method
- Replace the Gaussian kernel with a compactly supported C-infinity bump: b(q) = exp[-1/(1-q^2)] for q < 1, 0 for q >= 1.
- R4 bypass trajectory: z_c(t) = cos(pi t), w_c(t) = sin(pi t). Codimension-2 bypass.
- Contamination pre-defined: R_contam = (destination displacement) / (source displacement), required < 0.01.
- Verify smoothness, reversibility, det DPhi_t > 0, topology, area / metric distortion.
- Patch distances compared five ways: pole, centroid, minimum, median, area-weighted. Bulk patches, not pole vertices only.
- Coupling rules tested, with both normalized and fixed-g coupling:
  - Rule A: ambient Yukawa
  - Rule B: distortion ratio
  - Rule C: J_ij = exp[-d_amb / l] * G(d_int) (the working rule)
  - Rule D: orientation-sensitive near-contact (reformulated or removed in 7B-R)
  - Rule E: curvature / proximity
- Observer-independence rule: no raycasting, visibility, camera position, occlusion, or observer state may appear in H_geom.
- Null controls retained: frozen sphere, shuffled coupling, intrinsic-only, ambient-only, uncoupled, distortion-without-contact, transport-without-approach.
- Toy Hilbert space: 2^10.
- LEVEL 3 requires: finite patches approach, geometry-only pairs drive correlations, unitarity holds (S(rho_total) = 0), nulls are beaten, result is robust and not post-hoc subsystem selection.

## Reported result (Gemini)
- Classification: LEVEL 3
- R_contam = 0.000000
- I(0:9) = 0.9812 bits; S(rho_0) = 0.5074 bits; S(rho_total) = 0
- Answer given in the source to "has the geometry itself generated a robust quantum-information effect?": YES

## Phase 7B-R: Synchronized Reproduction Audit
Ordered corrections, no new phase:
- Fix the isolation proof (the memo had claimed w_c(t) >= delta_w for all t, but w_c(0) = 0).
- Fix midpoint integration to start at t = 0.
- Recompute bulk proximity directly from the synchronized code.
- R4 area by the Gram formula, A = 0.5 * sqrt[(e1.e1)(e2.e2) - (e1.e2)^2]; no xyz cross product and no single xyz normal exists for codimension-2 S2 in R4.
- Reformulate or remove Rule D; one script must actually run Rules A-E, all nulls, fixed-g vs normalization, sweeps and Level-3/4 checks; recheck Rule C first.
- Verify norm = 1 and S(rho_total) = 0; repeat at multiple mesh levels and step counts.
- The 7B-R reply in the Gemini branch is file-only (memo + script, Nov 16, 6:15 PM); no numeric summary appears in the chat text.

## Files referenced in the source
- Phase 7B Research Memo; Phase 7B Executable Validation Script (phase7b_compact_r4_bridge.py)
- Phase 7B-R Research Memo; Phase 7B-R Validation Script

## Explicitly not claimed (Phase 7B, section 14 of the source)
Quantum gravity, thermodynamic entropy, black-hole entropy, ER=EPR, holography, wormholes, cosmology, Big Bang, or 11D physics.

## Status
Candidate. All numbers are Gemini-reported, not independently re-run. The corrected, synchronized 7B-R script is the operative version to reproduce from.
