# Phase 11 and 11B (Grok line): Coupled 4D Flow, Quantum Branch, and the Bounded Fix

Source: Phase11_Quantum_Package.zip and Phase11B_Bounded_Package.zip, uploaded by Yasmine 2026-12-02. Memos dated 30 November 2026. The 11B package is the canonical superset (it contains the Phase 11 memo and files plus the 11B quick-fix memo and the v2 runs) and is what is filed in phase-11-quantum/ in this phases folder. The memo treats Gemini's sealed-pocket percentages as an external comparator and claims no reproduction of them; the Phase 13 memo refers to this line's Phase 12 as Grok's, and Phase 11 is filed on the same line. Python bytecode caches from the zips were not filed.

## Phase 11, coupled 4D flow quantum branch
Model: 12-site, N=3 (dimension 220), XX+YY exchange, on a coupled R4 flow (skew swirl plus invagination) satisfying the non-separability condition that the R3 velocity depends on x4, integrated with RK4.
- Experiment 1, short-range tunneling: with the corrected invagination, min 4D distance reached about 0.12 at stage 3. Across coupling lengths 0.15 to 0.42, the 3D-projected distances become substantially smaller than the true 4D distances, so the projected coupling generates MORE pairwise MI than the genuine 4D coupling. The isometric rigid control tracks the 4D result closely. No large separation between true 4D contact and the isometric baseline appeared in the tested window. Global purity 1.0 throughout.
- Experiment 2, fold-order memory: orderings [0,1,2,3] vs [3,2,1,0] diverge geometrically by 3.70 while the quantum state fidelity stays 0.99972 and the mean MI-matrix difference is 0.00037. Large geometric divergence coexists with near-identical quantum states at these couplings.
- Experiment 3: north-pole boundary pair MI 0.0122 vs exterior pair about 0; Magnus fidelity 1.00000 at both first and second order on the sampled segment.

## Phase 11B, bounded x4 quick fix
The unbounded linear x4 factor in the v2 run produced exponential runaway (w_max about 25, large invertibility error). Replaced with tanh(x4) modulation and a 4D Gaussian envelope. Reverse-RK4 recovery error 1.99e-9, final w_max 2.70. Rerun: the 3D projection still generates higher MI than true 4D distances (artificial closeness), the 4D result now tracks the isometric control closely, and the earlier under-performance against isometric is identified as an artifact of the x4 stretch. Bounded fold-order: geometry difference 0.061, state fidelity 0.99999. Magnus unchanged at 1.00000.

## Status
Reported, not yet audited by ChatGPT at filing. No GPT packet covers Phase 11 onward yet.
