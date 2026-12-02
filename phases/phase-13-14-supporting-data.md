# Supporting Data: Scroll-Bounce Experiment and Two-Cycle Bit Tracker

Source: four CSV files uploaded by Yasmine 2026-12-02 alongside the Phase 13 and Phase 14 packages. Data files: phase-13-14-supporting-data/ in this phases folder. No memo accompanied them; this note records only what the files themselves show.

## Files
- HDL_Scroll_Bounce_Experiment_batch1_scroll_bounce_geometry.csv: scroll-in, throat twist, and bounce-rebuild stages at subdivisions 3 and 4 (1,280 and 5,120 faces). Invertibility error about 1.14e-7; certified enclosure 0.0% at every stage; winding range [0, 1] throughout, so the plain scroll bounce produced no |W| = 2 enclosure.
- HDL_Scroll_Bounce_Experiment_batch2a_twisted_bounce_geometry_steps.csv: step-by-step twisted bounce. Enclosure (e4 measure) rises from 0 at init to 2.29% at throat peak, 2.67% at throat turn, peaks at 4.39% on the first out-step, and ends at 0.99% after rebuild; the oblique measure peaks earlier at 9.26% at throat peak. Transient, not sustained.
- HDL_Scroll_Bounce_Experiment_batch2b_quantum_bounce_comparison.csv: symmetric vs twisted bounce quantum comparison over 8 steps (purity, pair MI, handoff to the rest of the shell, net cut entropy, fidelity to the initial state). The two modes agree through step 2 and diverge after.
- HDL_TwoCycle_and_BitTracker_two_cycle_reference_bit_tracker.csv: Hayden-Preskill style reference-bit tracking under surface-only evolution: total reference information conserved at 2.0 bits while the origin patch's share falls steadily (2.000 to about 1.38 bits by step 13 in the visible rows) and the throat and multi-patch web shares grow. This is the tracker behind the Phase 13 recurrence experiments.

## Status
Raw data as delivered, not yet audited by ChatGPT at filing.
