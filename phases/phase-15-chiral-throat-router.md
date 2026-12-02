# Phase 15: 8D Chiral Throat Router

Source: Phase15_Chiral_8D_Throat_Router_Package.zip, uploaded by Yasmine 2026-12-02. Memo dated 2 December 2026. Package: phase-15-chiral-throat-router/ in this phases folder (memo, src/, data/, figures/). Same unnamed-author line as Phases 13 and 14; filed as reported.

## Objective
Test whether a single unentangled relay patch (Q4) orbiting inside the shared R8 throat can route a quantum bit from a stationary sender (Q0, Shell A in R4_A) to any chosen stationary receiver port (Q5, Q6, or Q7, Shell B in R4_B) purely by switching the relay's SO(8) rotation plane and sense, under strictly positive always-on 1/r^3 coupling on a seamless closed S2.

## Setup verification
Single tear-free S2 at Sub=3 (1,280 triangles) and Sub=4 (5,120). Sender and the three Shell B ports form an exact regular tetrahedron across the orthogonal chambers (all six pairwise distances 0.45255, placement error 3.02e-7). The relay's compactly supported C-infinity orbital stir leaves all seven non-relay patches identically stationary (contamination exactly 0) across 5 revolutions, with end-to-end reverse-RK4 recovery of 6.77e-6 (Sub=3) and 4.51e-5 (Sub=4).

## Reported results
- Routing: at cycle 5, steering delivers 1.796 of 2.000 bits (89.8%) onto the chosen port, for each of Q5, Q6, and Q7, with 53.6x contrast over the runner-up port; total in Shell B 1.861 bits; total information conserved at 2.0000 bits. The static control (no rotation) is unsteered, contrast 1.00x.
- 3D shadow blindness: under the projected 3D Hamiltonian, all three ports receive an identical 0.334 bits, because the ports sit on orthogonal R4_B axes that collapse to the same projected point and the relay's 2D orbit collapses to a 1D oscillation. A 3D observer cannot see the routing at all.
- Resonant window (Experiment 3): orbital period sweep at cycle 5 shows a sharp boundary. Fast orbit (T=0.7) blurs the handoff (contrast 1.10x). Resonant peak at T=2.8 routes 1.796 bits at 53.6x over Q7 and 148.7x over in-plane Q6. Slow dwell (T=3.5, 6.0) over-rotates the exchange and dumps 1.195 bits onto the wrong port (contrast 0.48x), a documented port-reversal failure mode.
- Honest 4D comparison, stated in the memo itself: unlike Phase 14's lens (which collapsed 25.7x in 4D), a 4-port tetrahedron spans only a 3D affine subspace and fits in R4, reaching 1.715 bits vs 1.796 in 8D (a 4.5% chamber-crowding penalty). 8D is therefore NOT required merely to form four equidistant ports; it is required to keep Shell B's ports orthogonal and invisible to R3, to isolate multi-step chamber lensing, and to scale beyond four ports (an M-port simplex needs D >= M-1).

## Status
Reported, not yet audited by ChatGPT at filing. The GPT packet for Phases 11 to 14 (sources/transfer-phase11-14-to-gpt.md) does not cover Phase 15.
