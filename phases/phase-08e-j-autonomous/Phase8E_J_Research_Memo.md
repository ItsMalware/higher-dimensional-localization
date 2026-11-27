# Phase 8E-J Research Memo
## Stronger Recursive Localization, Observer Accessibility, History Dependence
**Autonomous continuation from Phase 8E-I**  
**Date:** 27 November 2026

### Experiments performed
1. Area-aware vector-field comparison  
2. Stronger multi-stage recursive localization  
3. Restricted-observer accessibility diagnostic  
4. Amplitude-matched AB-vs-BA history sweep  
5. Closed-loop residual versus fold strength  

### Results

**Area-aware field.**  
A simple radial correction term reduces expansion but overshoots (baseline Δarea +2.0 %, corrected −2.3 %). Both remain reversible to < 10⁻⁷. Area control is possible; the particular correction used is not area-neutral. No claim that area preservation is required.

**Stronger recursive localization.**  
Five successive folds at depths 1.0–1.8 produce max |w| ≈ 1.82 and reduce the minimum ambient distance among intrinsically far control pairs from ~1.55 to 1.48. Localization increases but remains moderate; the shell stays smoothly embedded.

**Observer accessibility.**  
Fraction of intrinsically far control pairs whose ambient distance exceeds a fixed threshold (1.2 / 1.5 / 1.8) is independent of fold depth in the tested range (~0.565 at threshold 1.5).  
**Negative result:** this particular static-threshold diagnostic does not register the mild nonlocal approach achieved by the present flow. A more sensitive measure (change in min-far ambient distance, or mutual-information accessibility) is required.

**History dependence (AB vs BA).**  
| Depth | Geo. difference | State fidelity AB vs BA |
|-------|-----------------|-------------------------|
| 0.6   | 2.9e-5          | 0.99983                 |
| 1.0   | 8.0e-5          | 0.99939                 |
| 1.4   | 1.6e-4          | 0.99851                 |
| 1.8   | 2.6e-4          | 0.99708                 |

Geometric non-commutativity grows with depth, yet the induced quantum-state difference remains small (< 0.3 % infidelity).

**Memory versus strength (true inverse-return loop).**  
Cycle fidelity declines slowly with depth (0.677 → 0.665). The excess residual relative to static evolution grows from −0.009 to −0.020. Exact echo remains perfect. At these amplitudes the history-dependent contribution is detectable but modest.

### Classification
- Numerically supported: area-correction feasibility, growth of geometric commutator, mild improvement in nonlocal proximity under recursive folds, small but systematic growth of cycle-minus-static residual.
- Negative / inconclusive: static-threshold observer accessibility; large history-dependent quantum memory at moderate depths.
- Quantum toy model: all fidelities in the 12-site N=3 sector.

### Next directions (already authorized)
- Replace the insensitive accessibility diagnostic with Δ(min far ambient distance) and with pairwise mutual-information changes under recursive folds.
- Push fold depths and repetition counts further while monitoring embedding quality and reversibility.
- Test whether a more localized (narrower) bump profile produces stronger nonlocal proximity and larger history-dependent residuals.

Phase 8E-I baseline remains the control. No results were adjusted.
