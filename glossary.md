# Glossary

- d_int: intrinsic distance, measured along the material shell.
- d_amb: ambient distance, measured straight through the surrounding space.
- Phi_t: the ambient flow (diffeomorphism) applied over time; reversibility requires det DPhi_t > 0.
- R_contam: contamination ratio, (destination patch displacement) / (source patch displacement) under a transport kernel.
- H(M|O): conditional entropy of the material configuration M given a restricted observation O. The classical accessibility measure of Phases 6-7A.
- I(M;O) / I(i:j): mutual information, between material and observation, or between patches i and j.
- S(rho): von Neumann entropy, -Tr(rho log2 rho). S(rho_total) = 0 for a closed pure system.
- H_geom: Hamiltonian built from geometry-derived couplings only; observer-independent by rule.
- J_ij: coupling between patches i and j. Rule C: J_ij = exp[-d_amb / l] * G(d_int).
- A_ij: geometric action, integral_0^T J_ij(t) dt.
- G_Q(t): time-dependent quantum information graph, nodes are patches, edges weighted by mutual information.
- M_fold: fold morphospace, parameterized by normalized height, bypass width and anisotropy.
- LEVEL 3: the classification defined in methods/null-controls-and-level-classification.md.
- Star-shaped: a shell every ray from a center crosses exactly once. The obstruction of Phases 6A-6C.
- Codimension: ambient dimension minus shell dimension. S2 in R3 is codimension 1; S2 in R4 is codimension 2, where the bypass becomes possible.
