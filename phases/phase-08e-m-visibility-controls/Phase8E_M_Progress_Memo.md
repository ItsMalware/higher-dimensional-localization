# Phase 8E-M Progress Memo
## Visibility Controls and Strong-Localization History
**Autonomous continuation**  
**Date:** 27 November 2026

### Visibility controls
Ray-proximity occlusion in the \(\mathbb{R}^3\) projection, three observer locations, four radii:

| Observer | r=0.05 | r=0.10 | r=0.15 | r=0.25 |
|----------|--------|--------|--------|--------|
| north    | 12/12  | 10/12  | 8/12   | 0/12   |
| equator  | 12/12  | 8/12   | 6/12   | 4/12   |
| south    | 12/12  | 10/12  | 8/12   | 2/12   |

Accessibility loss is real under this observation map but strongly dependent on occlusion radius and viewing angle. At small radius almost everything remains visible; at large radius heavy occlusion occurs. Full recoverability by inverse flow is unaffected. The earlier 0/12 result is recovered as the large-radius limit of the same model.

### History dependence in the strong-localization regime
Wide-field AB vs BA:

| Depth | Geometry difference | Path fidelity |
|-------|---------------------|---------------|
| 1.5   | \(2.5\times 10^{-2}\) | 0.9973       |
| 2.0   | \(4.3\times 10^{-2}\) | 0.9949       |
| 2.5   | \(6.7\times 10^{-2}\) | 0.9915       |

Differences are larger than in milder regimes yet still modest. Geometric non-commutativity has increased; its translation into quantum-state divergence remains limited under the present coupling.

### Correlation redistribution
Repeated wide folds drive progressive departure from the initial state (fidelity 0.996 → 0.664 over five stages) while mean coupling strength rises. Information relationships continue to evolve; no saturation observed in this window.

### Status
Negative-to-moderate outcomes preserved. Continuum shell and Magnus control remain valid.  
Next autonomous direction: longer recursive chains at the widest fields to test for saturation or sudden growth of history-dependent residuals, plus a multipartite information diagnostic on the redistributing state.
