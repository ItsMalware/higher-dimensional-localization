# Phase 6D-6E: Non-Radial Shear and Multilayer Geometry

Sources: Grok (6D warp), Gemini (6E smooth shear), audited and corrected in the ChatGPT thread.

## Phase 6D (corrected): Non-radial shear
- A non-radial shear on a fixed-topology mesh produces rays with up to 6 intersections: non-star-shaped embedded shells are geometrically possible in R3.
- Correction: the direct warp was apparently self-intersecting, so it is not an embedded-shell success and not a smooth diffeomorphism. Diagnostic only.

## Phase 6E: Gemini's smooth ODE shear
- Vector field V(x,y,z) = (A w(z), 0, -B w(z)), with w(z) = exp[-(z - z0)^2 / (2 sigma^2)].
- Produces genuine multi-layer radial geometry in the numerical model.
- The correct invertibility condition is det DPhi_t != 0 for the flow map Phi_t, not det DV_t != 0 for the vector field. The earlier statement that no smooth ODE realization exists is obsolete after 6E.

## Audit status (candidate, not final)
- The 6E memo and script disagree on mesh size and numerical values; neither is final.
- Raw triangle hits need de-duplication; material probabilities must be area-weighted.
- The observer in 6E used the farthest hit; the physically visible surface from the origin is the nearest hit.
- 6E-R, an independent correction, was audited by ChatGPT on Nov 16, 2026.

## Why this phase matters
6D-6E is where the strongest defensible statement of the program comes from: smooth reversible deformation of a seamless shell can generate non-star-shaped, multilayer geometry in which distinct material regions lie at different depths along the same restricted viewing direction.
