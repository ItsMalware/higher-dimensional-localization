# Phase 8E Reproducibility Notes

## Environment
- Python 3.x
- Packages: see requirements.txt
- Random seed: `np.random.seed(42)` (set in main, though the model is deterministic)
- Working directory for outputs: `/workspace/artifacts/phase8e`

## Numerical settings
- Conserved sector: N_EXC = 3 excitations on 12 sites
- Hilbert-space dimension: binom(12,3) = 220
- Evolution method: piecewise-constant Hamiltonian + scipy.linalg.expm(-1j * H * dt)
- No adaptive ODE solver used for the reported runs (solve_ivp is imported but unused)
- Matrix exponential tolerance: SciPy default
- Time discretizations:
  - Experiment A: n=40 intervals, T=5.0
  - Experiment B: n=30 intervals, T=4.0; Omega2 uses n_sample=8 coarse quadrature
  - Experiment C: n=20 per segment, T_segment=2.0 (3 segments)
  - Experiment D: n=15 per fold, T=1.5
  - Experiment E: n=20 per fold, T=2.0
  - Experiment F: n = max(20, int(T*10))
- Coupling parameters: ELL=0.5, XI=1.2, G_SCALE=1.0
- Initial states: fixed product configurations in the sector (see source)

## Known limitations / incomplete aspects
- Full 12-qubit space (dim 4096) not used; all results are in the N=3 sector.
- Omega2 in Experiment B is a coarse sampled approximation, not a high-order Magnus quadrature.
- Quantum echo in Experiment C uses reversed piecewise schedule; it is not an exact inverse unitary.
- Adiabatic experiment starts from a localized product state, not the instantaneous ground state.
- No CSV files were generated in the original run; matrices are supplied as additional JSON/NPY dumps.
- Original reported numbers come from the JSON files produced by phase8e_research.py.

## Commands to reproduce
```bash
pip install -r requirements.txt
python3 phase8e_research.py
python3 post_analysis.py
python3 dump_full_matrices.py   # additional raw matrix dumps
```
