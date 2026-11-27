# Phase 10 Progress Memo
## Observer Reconstruction and Information Accessibility
**Date:** 27 November 2026  
**Builds on Phase 9 continuum shell**

### Observer model
Orthographic projection from the \(\mathbb{R}^3\) coordinates of the embedded shell onto a viewing plane, followed by a depth buffer that retains the front-most material label per pixel. Persistent material labels allow direct reconstruction-error measurement:
\[
\text{error} = 1 - \frac{|\text{visible labels} \cap \text{true labels}|}{|\text{true labels}|}.
\]
This is a concrete observation map, not a proximity threshold. Depth ordering is defined by the chosen view axis; it is an explicit modeling choice, not an automatic consequence of the 4D-to-3D projection.

### Reconstruction under recursive folding
| Stage | err (z-view) | err (x-view) | err (union) |
|-------|--------------|--------------|-------------|
| 0     | 0.365        | 0.540        | 0.270       |
| 2     | 0.250        | 0.365        | 0.170       |
| 5     | 0.295        | 0.470        | 0.220       |

Reconstruction error does **not** increase monotonically with recursive depth in this model. It fluctuates and, for some views, even improves temporarily. Two complementary views reduce error relative to either alone. Full ambient recoverability (inverse flow) remains exact.

### Quantum information
Full pairwise mutual-information matrices under progressive localization:

| Stage | mean MI | max MI |
|-------|---------|--------|
| 0     | 0.0014  | 0.017  |
| 2     | 0.0117  | 0.157  |
| 4     | 0.0307  | 0.442  |

Correlations grow steadily. Complete matrices are stored in `full_mi.json`.

### Matched-endpoint history
| Depth | Geometry difference | Complete-state fidelity |
|-------|---------------------|-------------------------|
| 1.2   | 0.008               | 0.99932                 |
| 1.8   | 0.018               | 0.99833                 |
| 2.4   | 0.033               | 0.99679                 |

Path-order differences remain small.

### Scaling
Nonlocal ambient separation continues to fall (1.38 → 0.54 over 7 stages) while reconstruction error oscillates between roughly 0.3 and 0.5. No sharp accessibility threshold appeared.

### Answers to Phase 10 primary questions (current evidence)
- Restricted observers can fail to recover a fraction of material labels under the depth-buffered projection map.
- The loss is view- and resolution-dependent and is not a monotonic function of fold depth in the tested regime.
- Full ambient recoverability coexists with nonzero observer-limited reconstruction error.
- Stronger recursive deformation continues to reduce nonlocal separation without singularities.
- Quantum correlations increase with localization; history dependence stays modest.
- No robust scaling law for observer ambiguity has emerged yet.

### Classification
- Observation map and depth buffer: mathematically defined for this model.
- Reconstruction errors, MI growth, history fidelities: numerically supported.
- Physical interpretation of the depth ordering: model-dependent.
- No quantum-gravity or cosmological claims.

**Next autonomous steps:** higher-resolution depth buffers, perspective (rather than orthographic) observers, and a direct conditional-entropy estimate under an explicit noise model.
