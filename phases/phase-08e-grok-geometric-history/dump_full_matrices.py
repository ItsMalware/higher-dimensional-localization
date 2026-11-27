#!/usr/bin/env python3
"""
Dump full action matrices A_ij and mutual-information matrices I(i:j)
using the exact same functions as phase8e_research.py.
Preserves original summary results; these are supplementary raw dumps.
"""
import numpy as np
import json
import os
from phase8e_research import (
    embedding_at, coupling_matrix, evolve_piecewise, all_pairwise_mi,
    make_schedule, compute_action, INDEX, DIM, N_EXC, build_hamiltonian
)

OUTDIR = "/workspace/artifacts/phase8e"
os.makedirs(OUTDIR, exist_ok=True)

def dump_experiment_A():
    print("Dumping full matrices for Experiment A...")
    T = 5.0
    n = 40
    init_config = tuple(sorted([0] + list(range(1, N_EXC))))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0

    matrices = {}
    for name in ["linear", "early_dwell", "late_snap", "sigmoid", "smoothstep", "smootherstep", "cosine"]:
        t_norm, s = make_schedule(name, n)
        t_points = t_norm * T
        J_mid = []
        for k in range(len(t_points)-1):
            sm = 0.5 * (s[k] + s[k+1])
            pos = embedding_at(sm, 0, 0)
            J_mid.append(coupling_matrix(pos))
        psi_f = evolve_piecewise(J_mid, t_points, psi0)
        A = compute_action(J_mid, t_points)
        mi = all_pairwise_mi(psi_f)
        matrices[name] = {
            "A_ij": A.tolist(),
            "MI_ij": mi.tolist(),
            "A_norm": float(np.linalg.norm(A)),
            "MI_mean": float(np.mean(mi[np.triu_indices(12,1)]))
        }
        np.save(os.path.join(OUTDIR, f"expA_{name}_A.npy"), A)
        np.save(os.path.join(OUTDIR, f"expA_{name}_MI.npy"), mi)
        print(f"  {name}: saved A and MI")
    with open(os.path.join(OUTDIR, "expA_full_matrices.json"), "w") as f:
        json.dump(matrices, f)
    return matrices

def dump_experiment_B_diagnostics():
    print("Dumping Experiment B diagnostics...")
    T = 4.0
    n = 30
    t_norm, s = make_schedule("sigmoid", n)
    t_points = t_norm * T
    J_list = []
    for sk in s:
        pos = embedding_at(sk, 0.2, 0.1)
        J_list.append(coupling_matrix(pos))
    init_config = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    psi_exact = evolve_piecewise(J_list[:-1], t_points, psi0)

    intH = np.zeros((DIM, DIM), dtype=complex)
    dt = np.diff(t_points)
    for k in range(len(dt)):
        H = build_hamiltonian(J_list[k])
        intH += H * dt[k]
    Omega1 = -1j * intH
    from scipy.linalg import expm, norm
    U1 = expm(Omega1)
    psi1 = U1 @ psi0
    psi1 /= np.linalg.norm(psi1)

    # Coarse Omega2 (same as original)
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    n_sample = 8
    for a in range(n_sample):
        for b in range(a):
            Ha = build_hamiltonian(J_list[a * n // n_sample])
            Hb = build_hamiltonian(J_list[b * n // n_sample])
            comm = Ha @ Hb - Hb @ Ha
            weight = (T / n_sample) ** 2 / 2
            Omega2 += -0.5 * weight * comm
    U2 = expm(Omega1 + Omega2)
    psi2 = U2 @ psi0
    psi2 /= np.linalg.norm(psi2)

    H_early = build_hamiltonian(J_list[2])
    H_late = build_hamiltonian(J_list[-3])
    comm = H_early @ H_late - H_late @ H_early

    diag = {
        "fidelity_exact_vs_Omega1": float(np.abs(np.vdot(psi_exact, psi1))**2),
        "fidelity_exact_vs_Omega1_Omega2": float(np.abs(np.vdot(psi_exact, psi2))**2),
        "sample_commutator_norm": float(norm(comm)),
        "intH_norm": float(norm(intH)),
        "Omega1_norm": float(norm(Omega1)),
        "Omega2_norm": float(norm(Omega2))
    }
    with open(os.path.join(OUTDIR, "expB_diagnostics.json"), "w") as f:
        json.dump(diag, f, indent=2)
    np.save(os.path.join(OUTDIR, "expB_intH.npy"), intH)
    np.save(os.path.join(OUTDIR, "expB_commutator_sample.npy"), comm)
    print("  Experiment B diagnostics saved")
    return diag

if __name__ == "__main__":
    dump_experiment_A()
    dump_experiment_B_diagnostics()
    print("Full matrix dumps complete.")
