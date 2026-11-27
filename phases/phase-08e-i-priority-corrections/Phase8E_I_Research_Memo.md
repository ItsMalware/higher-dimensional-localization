# Phase 8E-I Research Memo
## Geometry Validation, True Closed Loops and Recursive Information
**Builds directly on Phase 8E-H continuum shell**  
**Date:** 27 November 2026

### Priority Corrections Applied

#### 1. Geometric fold order (matched AB vs BA)
Amplitudes and durations are identical. Commutator scales with fold strength:

| Depth | \(\|AB - BA\|_\infty\) |
|-------|------------------------|
| 0.3   | \(7.14\times 10^{-6}\) |
| 0.6   | \(2.87\times 10^{-5}\) |
| 1.0   | \(8.01\times 10^{-5}\) |
| 1.5   | \(1.82\times 10^{-4}\) |

Non-commutativity is genuine and grows super-linearly with depth (consistent with the state-dependent contraction term in the vector field).

#### 2. True closed loop
Sequence replaced by the genuine inverse-return \(ABB^{-1}A^{-1}\).

| Quantity | Value |
|----------|-------|
| Geometric return error | \(2.25\times 10^{-8}\) |
| Fidelity after forward cycle | 0.671 |
| Exact inverse-unitary echo | **1.000000** |
| Static-geometry control (same duration) | 0.685 |

The geometric loop closes to high accuracy. The residual quantum difference relative to the initial state is comparable to ordinary static evolution, indicating that most of the observed deviation is dynamical accumulation rather than a large path-dependent geometric memory at this amplitude. The exact echo restores the state perfectly.

The geometric commutator experiment is retained separately (above).

#### 3. Induced surface area in \(\mathbb{R}^4\)
Triangulated latitude-longitude mesh; triangle area computed from the 4-D embedding via
\[
\mathrm{Area}(\triangle)=\frac12\sqrt{\|v_1\|^2\|v_2\|^2-(v_1\cdot v_2)^2}.
\]

| Mesh points | Relative area change after fold A |
|-------------|-----------------------------------|
| 128         | \(+1.09\%\)                       |
| 288         | \(+1.18\%\)                       |
| 512         | \(+1.21\%\)                       |

Area is **not** preserved. The relative change converges under refinement. Local area statistics (mean, std, min, max) are recorded in `area_diagnostics.json`.

#### 4. Magnus validation under timestep refinement
| \(n_\mathrm{steps}\) | Fid (state 1, \(\Omega_1\)) | Fid (state 2, \(\Omega_1\)) |
|----------------------|-----------------------------|-----------------------------|
| 10                   | 0.998810                    | 0.999198                    |
| 20                   | 0.998822                    | 0.999195                    |
| 40                   | 0.998834                    | 0.999197                    |

Fidelity is stable under refinement and nearly identical for two distinct initial states, indicating that the first-order Magnus approximation is a property of the unitary (in this regime) rather than an artifact of one particular state.

#### 5. Separation of physical time and geometric deformation
Fidelity to \(\exp(\Omega_1)\) depends primarily on total evolution time \(T\); depth has a weaker effect in the tested window:

| \(T\) | depth 0.5 | depth 1.0 | depth 1.5 |
|-------|-----------|-----------|-----------|
| 2     | 1.000     | 1.000     | 1.000     |
| 5     | 0.999     | 0.996     | 0.994     |
| 10    | 0.969     | 0.926     | 0.931     |

Higher-order time ordering becomes important for long physical durations even at moderate fold depths.

#### 6. Recursive folding
Successive ambient flows (A → B → partial A → C) applied to the already-deformed shell:

- Area changes at each step (both positive and negative).
- Mean ambient distance among control sites varies (1.424 → 1.405).
- Maximum \(w\)-displacement and mean coupling strength evolve continuously.
- Previously folded geometry is further transformed; no reset occurs.

### Classification
- **Proven:** Reversibility of the ODE flow; exact echo identity.
- **Numerically supported:** Commutator scaling, area change and convergence, Magnus stability under refinement, time-vs-depth separation, recursive diagnostics.
- **Quantum toy model:** All fidelities in the 12-site \(N=3\) sector.
- **Speculative interpretations:** None.

### Deliverables
- `phase8e_i.py` — synchronized executable
- Raw JSON for every corrected experiment
- This memo

Phase 8E-H assets remain untouched.

**Conclusion:** The priority corrections confirm genuine (strength-dependent) non-commutativity of the continuous folds, exact closure of the inverse-return loop, non-preservation of induced area, and robust first-order Magnus accuracy. Residual quantum differences after closed loops are largely accounted for by ordinary dynamical evolution at the amplitudes tested; stronger or longer deformations remain the regime in which path-dependent memory is expected to become more pronounced.
