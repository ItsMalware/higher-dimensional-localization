# Phase 8E Research Package
## Higher-Dimensional Localization Hypothesis

### Contents
- `phase8e_research.py` — Main executable (Experiments A–F)
- `post_analysis.py` — Correlation analysis and figure generation
- `Phase8E_Research_Memo.md` — Full research memo with findings and answers
- `*.json` — Raw numerical results
- `*.png` — Plots (action vs MI, recursive MI evolution, fold-order comparison, adiabatic comparator)

### Reproduction
```bash
cd /workspace/artifacts/phase8e
python3 phase8e_research.py
python3 post_analysis.py
```

All major numbers in the memo are produced by the scripts above.
Sector: N=3 excitations on 12 sites (dimension 220).
