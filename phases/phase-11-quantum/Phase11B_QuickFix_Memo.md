# Phase 11B Quick-Fix Memo
## Bounded \(x_4\) Modulation + Invertibility
**Date:** 30 November 2026

### Correction
The unbounded linear \(x_4\) factor produced exponential runaway (\(w_\max\approx 25\), large invertibility error).  
Replaced by:
- \(\tanh(x_4)\) modulation
- 4D Gaussian envelope \(\exp(-r_4^2/(2\sigma^2))\)

### Invertibility
Reverse-RK4 recovery error: **\(1.99\times 10^{-9}\)**  
Final \(w_\max\): **2.70** (was \(\sim 25\))

### Rerun results (short-range)
| \(\ell\) | \(\langle\mathrm{MI}\rangle_{4D}\) | \(\langle\mathrm{MI}\rangle_{3D}\) | \(\langle\mathrm{MI}\rangle_{\mathrm{iso}}\) | Fid(4D, iso) |
|----------|------------------------------------|------------------------------------|-----------------------------------------------|--------------|
| 0.15 | 0.0000 | 0.0008 | 0.0000 | 1.0000 |
| 0.20 | 0.0001 | 0.0025 | 0.0001 | 1.0000 |
| 0.30 | 0.0010 | 0.0087 | 0.0015 | 0.9996 |
| 0.42 | 0.0050 | 0.0201 | 0.0071 | 0.9975 |

Purity = 1.0.  
3D projection still generates higher MI than true 4D distances (artificial closeness).  
4D result now tracks the isometric control closely; the previous under-performance relative to isometric was an artifact of the \(x_4\) stretch.

### Fold-order (bounded)
- geo_diff = 0.061  
- state_fid = 0.99999  
- |ΔMI| = 0.00003  

### Magnus
Unchanged: Fid \(\Omega_1\) = Fid \(\Omega_1+\Omega_2\) = 1.00000

### Files
Updated `phase11_quantum.py`, `mi_4d_vs_3d.json`, `fold_order_coupled4d.json`, `phase11_summary.json` (includes invertibility error).  
Prior unbounded runs preserved as `*_v2.*`.
