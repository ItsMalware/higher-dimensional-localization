# Phase 6A-6C: Observers, Visibility, and the Star-Shaped Obstruction

Source: ChatGPT thread audits of the Grok / Gemini geometry work.

## Question
Does folding a shell reduce what a restricted observer can recover from it? Measured as H(M|O), the conditional entropy of the material configuration M given the observation O; equivalently, does I(M;O) fall?

## Phase 6A: XY projection observer
- Ordinary finite-resolution XY projection: no systematic rise in H(M|O) when folded.
- Grok numbers: seamless S2, three Gaussian-bump folds, 24 fixed angular patches, resolutions epsilon = 0.40, 0.25, 0.15, 0.08. H(M|O) is stable or mildly decreasing; at epsilon = 0.08 it runs 1.119, 1.031, 0.960, 0.950 across the folds, and H(M|full) = 0, the full state stays recoverable.
- 6A-Optional numbers, for the record: visible-area fraction 0.704 to 0.669 and H(M|O) 1.349 to 1.472 at epsilon = 0.25, area-weighted. Proxy only.
- 6A-Optional: a point-sampled radial outer-envelope observer showed a modest rise in H(M|O) and a drop in visible fraction. Later recognised as a proxy only, and superseded by 6B.

## Phase 6B: Exact ray-triangle intersection
- Exact ray casting on the Phase 6A geometry: the undeformed sphere gives one hit per radial ray; the folded stages also give one hit per ray.
- Result: negative for that geometry. This invalidated the 6A-Optional entropy rise.
- Lesson recorded in the thread: Gaussian translation bumps do not automatically create overhangs; they preserve star-shapedness.

## Phase 6C: External orthographic observers
- No additional hidden layers beyond the expected entry / exit pair.

## The obstruction, stated
A star-shaped shell is crossed exactly once by every ray from its center, so a restricted observer misses nothing essential. Localization requires non-star-shaped, multilayer geometry. That requirement drives Phases 6D-6E and, ultimately, the move to R4 in Phase 7.
