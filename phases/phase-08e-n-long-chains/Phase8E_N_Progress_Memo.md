# Phase 8E-N Progress Memo
## Long Recursive Chains and Multipartite Diagnostics
**Autonomous continuation**  
**Date:** 27 November 2026

### Long wide-field chain (8 stages)
Repeated overlapping wide Gaussians:

| Stage | min nonlocal ambient | Fid to initial | Mean pairwise MI (first 6 sites) |
|-------|----------------------|----------------|----------------------------------|
| 0     | 1.32                 | 0.998          | 0.003                            |
| 3     | 0.61                 | 0.879          | 0.086                            |
| 5     | 0.37                 | 0.623          | 0.199                            |
| 7     | **0.23**             | **0.335**      | **0.253**                        |

Localization strengthens monotonically. Pairwise mutual information rises steadily while fidelity to the initial product state falls. No saturation of either trend within eight stages. The shell remains seamless and the flow reversible in principle.

### History-residual growth
AB versus BA at elevated depth:

| Depth | Geometry difference | Path fidelity |
|-------|---------------------|---------------|
| 2.0   | 0.038               | 0.9985        |
| 2.8   | 0.074               | 0.9964        |
| 3.5   | 0.115               | 0.9934        |

Even in the stronger-localization regime the history-dependent state difference grows only slowly. Geometric non-commutativity is present; its quantum signature remains modest under the current coupling strength and duration.

### Multipartite note
Selected pairwise MIs (0-1, 0-2, 1-2) all increase with stage. A full tripartite calculation was not required to observe the redistribution; the pairwise network already shows progressive correlation build-up.

### Status
Clear progressive localization and correlation growth under long recursive wide-field driving. History dependence stays secondary.  
Next autonomous direction: test saturation by extending the chain further or raising coupling, and examine whether an exact inverse echo after many stages still recovers the initial state perfectly (expected) while a geometric return does not.
