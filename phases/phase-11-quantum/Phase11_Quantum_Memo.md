# Phase 11 Quantum Branch Memo
## Coupled 4D Flow — Short-Range Tunneling, Fold-Order Memory, Magnus
**Date:** 30 November 2026  
**Model:** 12-site, \(N=3\) (dim 220), XX+YY exchange  
**Geometry:** Coupled \(\mathbb{R}^4\) flow (skew swirl + invagination) with \(\partial\dot x_{1..3}/\partial x_4\neq 0\), RK4

### Diagnosis and correction
Initial run (v1, preserved) used mild invagination; min \(d_4\) remained \(\gtrsim 0.8\), outside the short-range window.  
Corrected run increased invagination strength and stage count. Min \(d_4\) reached \(\approx 0.12\) (stage 3). Quantum evolution time was also lengthened. Both versions are retained.

### Experiment 1 — Short-range tunneling
(\(\ell\in\{0.15,0.20,0.30,0.42\}\); 4D distances vs 3D-projected distances vs isometric rigid control)

| \(\ell\) | \(\langle\mathrm{MI}\rangle_{4D}\) | \(\langle\mathrm{MI}\rangle_{3D}\) | \(\langle\mathrm{MI}\rangle_{\mathrm{iso}}\) | Fid(4D, iso) |
|----------|------------------------------------|------------------------------------|-----------------------------------------------|--------------|
| 0.15     | 0.0000                             | 0.0004                             | 0.0000                                        | 1.0000       |
| 0.20     | 0.0000                             | 0.0011                             | 0.0001                                        | 0.9998       |
| 0.30     | 0.0001                             | 0.0038                             | 0.0015                                        | 0.9962       |
| 0.42     | 0.0004                             | 0.0091                             | 0.0071                                        | 0.9783       |

Global purity = 1.0 at every stage (unitary evolution).  

**Observation:** Under this coupled flow the 3D-projected distances become substantially smaller than the true 4D distances. Consequently the projected coupling generates more pairwise mutual information than the genuine 4D coupling. The isometric control tracks the 4D result closely at short \(\ell\) and diverges only mildly at \(\ell=0.42\). No large separation between true 4D contact and the isometric baseline appeared in the tested window.

### Experiment 2 — Fold-order memory
Orderings \([0,1,2,3]\) vs \([3,2,1,0]\) on the coupled generator:

- Geometric difference of final embeddings: \(3.70\)
- Quantum state fidelity: \(0.99972\)
- Mean absolute MI-matrix difference: \(0.00037\)
- Purity both paths: 1.0

Large geometric divergence coexists with near-identical quantum states at the coupling strengths and durations used.

### Experiment 3 — Pocket-boundary proxy and Magnus
- MI across north-pole (“boundary”) pair: \(0.0122\)
- MI across exterior pair: \(\approx 0\)
- Fidelity to \(\exp(\Omega_1)\): \(1.00000\)
- Fidelity to \(\exp(\Omega_1+\Omega_2)\): \(1.00000\)

First- and second-order Magnus approximations remain essentially exact on the sampled rapid-approach segment. The boundary pair carries more correlation than the exterior pair, but absolute values stay small.

### Files
- `phase11_quantum.py` (corrected executable)
- `phase11_quantum_v1.py` (original)
- `mi_4d_vs_3d.json`, `fold_order_coupled4d.json`, `magnus_accuracy.json` (corrected)
- `*_v1.json` (original runs)
- `phase11_summary.json`

### Classification
All numbers are numerical results of the 12-site toy model on the constructed coupled flow. No claim is made that the flow reproduces Gemini’s certified sealed-pocket percentages; the flow is an independent coupled generator satisfying the non-separability condition \(\partial\dot x_{1..3}/\partial x_4\neq 0\).
