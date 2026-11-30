# Reproducibility Guide

Entry point for running the experiments in this repository and finding the raw numerical outputs.

## Environment
- Python 3.x. Install everything with `pip install -r requirements.txt` (top level).
- NumPy and SciPy are needed by every phase script. Matplotlib is additionally required by the phases that emit PNG plots (08E-G, 08E Grok geometric history, 08E-H, 08E-I, 08E-J), and pandas by `phases/phase-10c-10d-enclosure/src`. Pinned versions match phases/phase-08e-grok-geometric-history/requirements.txt, the environment the packaged Phase 8E results were produced in.
- Beyond those, each script is self-contained and writes its outputs beside itself.
- Deterministic runs: the Phase 8E package sets np.random.seed(42); its REPRODUCIBILITY.md (in phases/phase-08e-grok-geometric-history/) lists discretizations, sector, and known limitations for that package.

## Runnable experiments (scripts in this repo)
| Phase | Script | Raw outputs |
|-------|--------|-------------|
| 8E (Grok, Experiments A-F) | phases/phase-08e-grok-geometric-history/phase8e_research.py, plus post_analysis.py and dump_full_matrices.py | JSON results, NPY matrices, PNG plots in the same folder |
| 8E-G continuous geometry | phases/phase-08e-g-continuous-geometry/phase8e_g_continuous.py | JSON results and the Magnus sweep PNG in the same folder |
| 8E-H continuum shell | phases/phase-08e-h-continuum-shell/phase8e_h_continuum.py | JSON results and shell_after_A.npy in the same folder |
| 8E-I priority corrections | phases/phase-08e-i-priority-corrections/phase8e_i.py | JSON results in the same folder |
| 8E-J autonomous | phases/phase-08e-j-autonomous/phase8e_j.py (core_from_8e_i.py is the imported Phase 8E-I core) | JSON results in the same folder; earlier autonomous-package variants preserved with an _autonomous suffix |
| 8E-L stronger localization | phases/phase-08e-l-stronger-localization/phase8e_l.py | JSON results in the same folder |

## Not yet in this repo
- Grok Phases 1-6D: memo PDFs and Python scripts are inventoried in sources/grok-deliverables.md; the files themselves have not been added yet.
- Gemini Phases 7B-8D and the ChatGPT-thread audit scripts and PDFs: summarised in sources/; the original files have not been added yet.
- Phase 8E-K: memo only, no script was supplied.
- Grok smooth-flow Phase 8E (phase8e_smooth_flow_r4.py, memo PDF, video): reported in phases/phase-08e-grok-smooth-flow-r4.md; the files have not been added yet.

## Verification status
- Results are as reported by the executing agent (Grok or Gemini) unless a phase document says otherwise.
- ChatGPT's audits of Phases 1-8D included its own independent runs and corrections; outcomes are recorded in the phase documents and sources/.
- The Grok 8E line (8E through 8E-L) is Grok-reported; ChatGPT audit status is noted at the foot of each phase document.
