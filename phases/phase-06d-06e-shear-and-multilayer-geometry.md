# Phase 6D-6E: Non-Radial Shear and Multilayer Geometry

Sources: Grok (6D warp), Gemini (6E smooth shear), audited and corrected in the ChatGPT thread.

## Phase 6D, first attempts (negative, Grok source)
- Branch A, localized swirl / vortex (A in 1.5, 2.5, 3.5), and Branch B, strong dimple + ring (A in 2.0, 3.5, 5.0): both leave multi-hit fraction at 0.000, reverse error around 1e-5. The shell remains star-shaped.
- Grok's explanation: radial or nearly radial flows never reverse radial ordering; a true overhang needs n . r-hat < 0 somewhere, so a ray can enter, hit a folded wall, exit into a pocket, and hit again.
- Stop rule recorded at 6C / 6D: do not proceed to a quantum bridge on the star-shaped geometry; the next authorized diagnostic was S2 in R4 with a restricted 3D observer, and not 11D or quantum identification.

## Phase 6D Fixed: Non-radial shear
- Northern material (z > 0.15) given a smooth sideways (+x) and slight downward shift on a fixed-topology subdivided icosahedron. Maximum hits per ray go from 2 (edge grazing, undeformed) to 6: non-star-shaped geometry in R3.
- Corrections, both kept: Grok notes the warp is algebraic, not yet the integral of a smooth time-dependent vector field, so reversibility, Jacobian and area positivity for the shear were not yet demonstrated. The ChatGPT audit adds that the direct warp was apparently self-intersecting. Either way: diagnostic, not an embedded-shell success.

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
