# Phase 12 Memo — Higher Ambient Dimension Sweep
**Date:** 30 November 2026

## Question
Does increasing the ambient dimension of the shell \(S^2\hookrightarrow\mathbb{R}^D\) continue to improve nonlocal localization and the separation between true ambient distances and 3D-projected distances, and at what \(D\) does the gain stop?

## Variant A — Differential extra-dimensional drive
(extra coordinates receive phase-shifted bumps; mild back-reaction)

| \(D\) | min nonlocal ambient | min nonlocal projected | invertibility |
|-------|----------------------|------------------------|---------------|
| 4     | 1.20                 | 1.15                   | \(10^{-11}\)  |
| 5     | 1.26                 | 1.07                   | \(10^{-11}\)  |
| 6     | 1.29                 | 1.00                   | \(10^{-11}\)  |
| 7     | 1.28                 | 0.92                   | \(10^{-11}\)  |

Ambient localization does **not** improve past \(D=4\).  
Projected distances become progressively smaller (larger artificial closeness).  
Quantum MI follows the projected distances.

## Variant B — Uniform multi-coordinate localization
(every extra coordinate receives a share of the invagination)

| \(D\) | min nonlocal ambient | min nonlocal projected | invertibility |
|-------|----------------------|------------------------|---------------|
| 4     | 1.42                 | 1.42                   | \(10^{-12}\)  |
| 5     | 1.12                 | 1.12                   | \(10^{-11}\)  |
| 6     | 0.71                 | 0.71                   | \(10^{-10}\)  |
| 7     | 0.36                 | 0.36                   | \(10^{-9}\)   |
| 8     | **0.16**             | 0.16                   | \(10^{-8}\)   |

Absolute nonlocal approach improves steadily with \(D\) at least through 8.  
No saturation is visible. Ambient and projected minima coincide because the dominant distance-reducing motion is the shared \(\mathbb{R}^3\) contraction; extra coordinates add a nearly common-mode displacement.

## Conclusion
- Extra ambient dimensions **can** help, but only when the vector field actually uses them to reduce true ambient separations (Variant B).  
- When the field merely adds differential motion in the extra coordinates without strong ambient contraction (Variant A), higher \(D\) mainly increases projection artifacts and does not improve genuine localization.  
- In the localization-friendly construction, gains continue at least to \(D=8\); the point at which higher dimension stops helping has not yet been reached.  
- Invertibility remains excellent in both variants.

## Files
- `phase12_higherD.py`
- `higherD_sweep.json` (Variant A)
- `higherD_strong.json` (Variant B)
