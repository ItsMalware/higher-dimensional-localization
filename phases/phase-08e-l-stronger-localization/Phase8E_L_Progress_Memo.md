# Phase 8E-L Progress Memo
## Stronger Recursive Localization and Visibility Observer
**Autonomous continuation**  
**Date:** 27 November 2026

### Stronger recursive localization
Wider, overlapping Gaussian fields produce substantially greater nonlocal ambient approach than narrow fields, confirming the 8E-K indication.

| Configuration | min nonlocal ambient | max \(w\) | reverse error |
|---------------|----------------------|-----------|---------------|
| narrow (w=0.4) | 1.513 | 1.64 | \(3\times 10^{-4}\) |
| wide (w=1.1) | 0.594 | 2.32 | \(9\times 10^{-4}\) |
| wide+strong | 0.323 | 3.59 | \(3\times 10^{-3}\) |
| wide+feedback | 0.241 | 2.68 | \(4\times 10^{-3}\) |

Genuine nonlocal approach increases with field width and mild geometric feedback. Reversibility degrades gracefully but remains better than \(10^{-2}\). No tears or singularities introduced.

### Projection-based visibility observer
Shell projected to \(\mathbb{R}^3\) (drop \(w\)); external observer; ray-proximity occlusion test (radius 0.15).

Result: **0/12 control sites visible**.

This is a strong accessibility reduction under the chosen observation map. It is specific to the projection + ray test; full material recoverability via the inverse flow is unchanged. The result is preserved; a less aggressive occlusion radius or different projection would be a natural follow-up control.

### Matched-endpoint history dependence
AB vs BA at matched deformation:

| Depth | Geometry difference | State fidelity AB vs BA |
|-------|---------------------|-------------------------|
| 1.0 | \(1.3\times 10^{-3}\) | 0.99991 |
| 1.6 | \(3.4\times 10^{-3}\) | 0.99977 |
| 2.0 | \(5.3\times 10^{-3}\) | 0.99959 |

History dependence remains small even under stronger folds.

### Quantum response
Under four recursive wide-field stages: fidelity to first-order Magnus = **0.99944**. Leading-order action description continues to hold.

### Integrity notes
- Mathematical: flow remains a smooth ODE.
- Numerical: wider fields increase localization; visibility result is model-dependent.
- Toy-model: all quantum numbers from 12-site \(N=3\) sector.
- No speculative physical claims.

**Next autonomous steps:** refine visibility controls (varying occlusion radius, multiple observer positions), test whether the strong localization regime finally produces larger history-dependent quantum residuals, and examine correlation redistribution under repeated wide folds.
