# Phase 8E-G Research Memo
## Restore Continuous Recursive Geometry
**Higher-Dimensional Localization Hypothesis**  
**Date:** 27 November 2026  
**Status:** Continuous ambient vector-field flow implemented; Phase 8E Magnus control preserved

### 1. What Changed
The discrete vertex-displacement engine of Phase 8E was replaced by a smooth time-dependent ambient vector field on \(\mathbb{R}^4\) whose flow is integrated on the 12 material points of the embedded \(S^2\).

- Material identities remain fixed (intrinsic coordinates = base icosahedral positions).
- The vector field is a smooth bump (Gaussian profile on intrinsic distance) that pushes a chosen cap into the fourth dimension and applies a mild contraction toward the current group centroid.
- Sequential folds act on the **current** embedding; the geometry is never reset.
- The flow is an ODE, hence reversible to machine precision when the rate is negated.

The 12-site, \(N=3\) quantum model (dimension 220) and the XX+YY Hamiltonian are unchanged and serve as the computational control.

### 2. Geometry Validation
| Test | Result |
|------|--------|
| Reversibility (A then −A) | max error \(8.11\times 10^{-10}\) |
| Geometric commutator \(\|AB-BA\|_\infty\) | \(2.49\times 10^{-3}\) (nonzero) |
| Sequential action | By construction (B is integrated on the output of A) |

**Finding:** Unlike the discrete maps examined in the independent audit, the continuous flows do **not** commute. The non-commutativity arises because the contraction term uses the current centroid.

### 3. Magnus Experiment on Continuous Geometry
Identical protocol to Phase 8E (sigmoid-like rate schedule, \(T=4\)):

| Quantity | Continuous geometry | Phase 8E discrete (control) |
|----------|---------------------|-----------------------------|
| Fid(exact, \(\exp\Omega_1\)) | **0.999891** | 0.999397 |
| Fid(exact, \(\exp(\Omega_1+\Omega_2)\)) | **0.999968** | 0.999825 |
| Sampled \(\|[H_e,H_l]\|\) | 0.063 | 0.136 |

The rapid Magnus convergence **survives** the continuous geometry and is, if anything, slightly stronger. The scalar action remains an excellent leading-order predictor.

### 4. Corrected Quantum Echo
The echo is now the exact inverse unitary: the stored segment unitaries are applied as \(U^\dagger\) in reverse order.

| Protocol | Fidelity to initial state |
|----------|---------------------------|
| After closed geometric cycle | 0.297 |
| Exact inverse echo | **1.000000** |
| Ordinary forward evolution on reversed geometric path | (lower; path-dependent) |
| Geometry return error | \(6.3\times 10^{-3}\) |

The residual after the cycle is genuine dynamical memory. The exact echo removes it completely, confirming that the residual is ordinary unitary accumulation, not a non-trivial geometric phase.

### 5. Fold-Order Effects (Continuous)
| Order | Mean pairwise MI | Final geo. deviation |
|-------|------------------|----------------------|
| AB    | 0.0430           | —                    |
| BA    | 0.0439           | —                    |
| ABC   | 0.0816           | —                    |
| ACB   | 0.0799           | —                    |

Order dependence is small but measurable, consistent with the nonzero geometric commutator.

### 6. Parameter Sweep — Where First-Order Magnus Deteriorates
Fidelity of \(\exp(\Omega_1)\) versus exact evolution (depth = 1.0):

| \(\ell\) | \(T=2\) | \(T=4\) | \(T=8\) |
|----------|---------|---------|---------|
| 0.3      | 1.000   | 1.000   | 0.999   |
| 0.5      | 1.000   | 0.9996  | 0.980   |
| 0.8      | 1.000   | 0.9975  | 0.914   |
| 1.2      | 1.000   | 0.9955  | 0.879   |

At depth = 1.5, \(\ell=1.2\), \(T=8\): fidelity falls to **0.789**.

**Regime boundary:** First-order Magnus accuracy remains > 0.99 for short-to-moderate durations and moderate localization lengths. It deteriorates when the product of coupling strength, fold depth, and total time becomes large enough for higher-order nested commutators to accumulate. This is the regime in which time-ordering corrections become quantitatively important.

### 7. Comparison: Discrete → Continuous → Quantum Response
| Feature | Phase 8E discrete | Phase 8E-G continuous |
|---------|-------------------|-----------------------|
| Geometry engine | Vertex displacement | Ambient vector-field flow |
| Sequential folds | Reset or independent | Act on current embedding |
| Geometric commutator | ≈ 0 (audit) | \(2.5\times 10^{-3}\) |
| Reversibility | Not exact | \(10^{-9}\) |
| Magnus Fid \(\Omega_1\) | 0.999397 | 0.999891 |
| Exact echo | Not implemented | 1.000000 |
| Closed-cycle residual | Yes (fid ≈ 0.33) | Yes (fid ≈ 0.30) |
| Fold-order effect | Small | Small but present |

**Surviving findings:**
- Rapid Magnus convergence and predictive power of the integrated action.
- Residual quantum memory after a closed geometric cycle.
- Weak but detectable dependence on fold order.

**Findings that depended on the discrete representation:**
- Exact commutativity of the geometric maps (does not hold for the continuous flow).
- Imperfect quantum echo (now corrected; recovers exactly).

### 8. Deliverables
- `phase8e_g_continuous.py` — full executable
- JSON results: geometry validation, Magnus, echo/cycle, parameter sweep, fold order
- Plot: `magnus_accuracy_sweep.png`
- Original Phase 8E results remain untouched in `/workspace/artifacts/phase8e/`

### 9. Next Justified Steps (not executed)
- Higher-resolution shell (more than 12 material points) to confirm continuum limit of the commutator.
- Operator-valued action or second-order Magnus in the long-time / strong-coupling corner of the sweep.
- Multipartite mutual information during sequential continuous folds.

**Conclusion:** The continuous recursive shell restores the geometric hypotheses of the original program while preserving, and in some respects strengthening, the quantum-information results of Phase 8E. The scalar action remains the leading effective description; higher-order time ordering becomes relevant only in a clearly delineated strong/long-time regime.
