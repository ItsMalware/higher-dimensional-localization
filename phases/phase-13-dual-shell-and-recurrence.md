# Phase 13: Closed-Shell Recurrence and the 8D Twin-Shell Hourglass

Source: Phase13_DualShell8D_and_Recurrence_Package.zip, uploaded by Yasmine 2026-12-02. Memo dated 1 December 2026. Package: phase-13-dual-shell-and-recurrence/ in this phases folder (memo, src/, data/, figures/). The memo does not name its author; it refers to Grok's Phase 12 in the third person. Filed as reported.

## Question 1, closed-shell recurrence
A 9-qubit Hayden-Preskill reference tracker (reference maximally entangled with origin patch Q0, 1/r^3 dipolar coupling) over 30 explicit bounce cycles and a 10,000-cycle exact spectral Floquet scan.
- Total information on the shell stays at exactly 2.000000 bits at every cycle; nothing leaves the closed shell.
- Aperiodic twisting stays scrambled: with the throat twist rotating each cycle, 1.60 of the 2.00 bits (80%) stay locked in multi-patch synergy and the origin patch holds only 0.002 to 0.30 bits.
- Fixed periodic bounce, partial Poincare revival: across 10,000 identical Floquet cycles, constructive interference peaks at cycle 10000, reviving Bell fidelity to 0.3468 and refocusing 0.4397 bits onto the origin patch (median 0.0439 bits).
- Exact conjugate refocusing: 5 forward twisted bounces then 5 conjugate-phase reverse bounces restore the full 2.0000 bits onto Q0.

## Question 2, when does 8D help?
- Negative control: with total geometric action equalized (about 0.97) across D = 4, 5, 6, 8, a single shell with one throat shows NO localization improvement (min nonlocal distance 0.217 at D=4 vs 0.232 at D=8). The memo states this confirms D=4 already saturates single-fold bypass clearance and that Phase 12 Variant B's gain was an unnormalized velocity-norm artifact.
- Positive result: a single seamless S2 (1,280 faces, 8D RK4 invertibility error 2.90e-7) whose northern lobe rotates into R4_A and southern lobe into the orthogonal R4_B, meeting only at a shared central 1/r^3 throat. Because 1/r^3 coupling is unshieldable, two lobes crammed in one 4D space leak heavily even with the throat closed (0.326 bits by cycle 2, 0.586 by cycle 4); orthogonal 4D chambers cut cross-lobe leakage by 62 to 65% and more than double the throat on/off gating ratio across cycles 2 to 4 (7.06x vs 2.77x at cycle 2), while pumping the tagged bit toward a 1.0/1.0 bit equilibrium between lobes.

## Supporting data uploaded the same day
The scroll-bounce geometry CSVs and the two-cycle reference bit tracker CSV were uploaded alongside this package and are filed in phase-13-14-supporting-data/: the plain scroll bounce produced no certified enclosure (W range [0,1]), the twisted bounce shows transient enclosure peaking around throat steps (up to about 4.4% in the e4 measure, 9.3% oblique), and the bit tracker shows total reference information conserved at 2.0 bits while the origin share drains into the throat and the web.

## Status
Reported, not yet audited by ChatGPT at filing. No GPT packet covers Phase 11 onward yet.
