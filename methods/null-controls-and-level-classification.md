# Methods: Null Controls and Level Classification

## Null controls used in Phase 7B (Gemini line)
A geometry claim counts only if it beats all of these:
- Frozen sphere (no fold)
- Shuffled coupling (couplings permuted between pairs)
- Intrinsic-only coupling
- Ambient-only coupling
- Uncoupled
- Distortion-without-contact
- Transport-without-approach

## LEVEL 3, as used in the Gemini line
All of the following, together:
- Finite patches (not just vertices) approach in ambient distance, across pole, centroid, minimum, median and area-weighted measures
- Contamination R_contam under its pre-set bound (Phase 7B required < 0.01; reported 0)
- Geometry-only pairs drive the correlations, under an observer-independent H_geom
- Unitarity holds: norm = 1, S(rho_total) = 0
- Every null above is beaten
- The result is robust across mesh levels and step counts, and the subsystem was not selected post hoc

## Audit discipline used across the program
- Memo and script must be synchronized: same mesh, same numbers, results saved directly from the executable (the Phase 8D correction exists because the first script ran no experiments).
- Corrections are filed, not deleted: see corrections-and-negative-results.md.
- Classical observer entropy H(M|O) and quantum von Neumann entropy S(rho) are never conflated.
