#!/usr/bin/env python3
"""
Phase 8E-G: Restore Continuous Recursive Geometry
Higher-Dimensional Localization Hypothesis

Replaces discrete vertex displacement with smooth ambient vector-field flow
on a continuously embedded S² in R⁴. Preserves 12-site quantum control.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_g"
os.makedirs(OUTDIR, exist_ok=True)

# ============================================================================
# Continuous geometry: 12 material points on S² ↪ R⁴
# ============================================================================

def icosahedron_vertices():
    phi = (1 + np.sqrt(5)) / 2
    verts = []
    for i in [-1.0, 1.0]:
        for j in [-1.0, 1.0]:
            verts.append([0, i, j * phi])
            verts.append([i, j * phi, 0])
            verts.append([j * phi, 0, i])
    verts = np.array(verts, dtype=float)
    verts /= np.linalg.norm(verts[0])
    verts4 = np.zeros((12, 4))
    verts4[:, :3] = verts
    return verts4

BASE_POS = icosahedron_vertices()  # fixed material labels / intrinsic coords
D_INT = np.zeros((12, 12))
for i in range(12):
    for j in range(i+1, 12):
        c = np.clip(np.dot(BASE_POS[i, :3], BASE_POS[j, :3]), -1, 1)
        D_INT[i, j] = D_INT[j, i] = np.arccos(c)

# Material groups for folds (fixed labels)
FOLD_A = [0, 1, 2, 3]
FOLD_B = [4, 5, 6, 7]
FOLD_C = [8, 9, 10, 11]

def smooth_bump(x, center, width=0.8):
    """Smooth compact-support-like profile based on distance to center."""
    r = np.linalg.norm(x[:3] - center)
    return np.exp(-(r / width)**2)

def vector_field(pos, fold_type, rate, depth=1.0):
    """
    Smooth ambient vector field on R⁴.
    pos: (12, 4) current embedding
    Returns velocity (12, 4)
    The field is defined from fixed material (intrinsic) coordinates so that
    it acts on the continuous shell; discrete points simply sample it.
    """
    vel = np.zeros_like(pos)
    if fold_type == "A":
        sites = FOLD_A
        center = np.mean(BASE_POS[sites, :3], axis=0)
    elif fold_type == "B":
        sites = FOLD_B
        center = np.mean(BASE_POS[sites, :3], axis=0)
    elif fold_type == "C":
        sites = FOLD_C
        center = np.mean(BASE_POS[sites, :3], axis=0)
    else:
        return vel

    for idx in range(12):
        # Profile based on intrinsic (base) coordinate — material identity preserved
        bump = smooth_bump(BASE_POS[idx], center, width=0.9)
        # Primary: push into 4th dimension (localization)
        vel[idx, 3] += rate * depth * bump * 0.6
        # Secondary: mild contraction toward group centroid in R³ (self-feeding)
        centroid = np.mean(pos[sites, :3], axis=0)  # uses current geometry → sequential
        direction = centroid - pos[idx, :3]
        vel[idx, :3] += rate * depth * bump * 0.25 * direction
    return vel

def integrate_flow(pos0, fold_type, duration, n_steps=40, depth=1.0, rate=1.0):
    """Integrate the ODE dx/dt = V(x, t) for all material points.
    Returns list of positions at each step and the final position.
    """
    dt = duration / n_steps
    positions = [pos0.copy()]
    pos = pos0.copy()
    for _ in range(n_steps):
        # Simple RK2 for stability
        v1 = vector_field(pos, fold_type, rate, depth)
        v2 = vector_field(pos + 0.5 * dt * v1, fold_type, rate, depth)
        pos = pos + dt * v2
        positions.append(pos.copy())
    return positions, pos

def ambient_distances(pos):
    d = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            d[i, j] = d[j, i] = np.linalg.norm(pos[i] - pos[j])
    return d

# ============================================================================
# Coupling (identical functional form)
# ============================================================================

ELL = 0.5
XI = 1.2

def coupling_matrix(pos, ell=ELL):
    d_amb = ambient_distances(pos)
    J = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            g_int = np.exp(-D_INT[i, j] / XI)
            J[i, j] = J[j, i] = np.exp(-d_amb[i, j] / ell) * g_int
    return J

# ============================================================================
# Quantum sector (identical to Phase 8E control)
# ============================================================================

N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {config: k for k, config in enumerate(BASIS)}

def build_hamiltonian(J):
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, config in enumerate(BASIS):
        occupied = set(config)
        for i in range(12):
            for j in range(i+1, 12):
                if J[i, j] == 0:
                    continue
                if i in occupied and j not in occupied:
                    new_occ = (occupied - {i}) | {j}
                    new_config = tuple(sorted(new_occ))
                    if new_config in INDEX:
                        m = INDEX[new_config]
                        H[k, m] += J[i, j]
                        H[m, k] += J[i, j]
    return H

def evolve_piecewise(J_schedule, t_points, psi0):
    psi = psi0.copy()
    Us = []  # store unitaries for exact inverse
    dt = np.diff(t_points)
    for k in range(len(dt)):
        H = build_hamiltonian(J_schedule[k])
        U = expm(-1j * H * dt[k])
        psi = U @ psi
        psi /= np.linalg.norm(psi)
        Us.append(U)
    return psi, Us

def exact_inverse_echo(psi_final, Us):
    """Apply U^† in reverse order — exact inverse of the piecewise unitary."""
    psi = psi_final.copy()
    for U in reversed(Us):
        psi = U.conj().T @ psi
        psi /= np.linalg.norm(psi)
    return psi

# Observables (copied for self-containment)
def reduced_density_pair(psi, i, j):
    from collections import defaultdict
    groups = defaultdict(lambda: np.zeros(4, dtype=complex))
    for k, config in enumerate(BASIS):
        amp = psi[k]
        if abs(amp) < 1e-15:
            continue
        occupied = set(config)
        local = (2 if i in occupied else 0) | (1 if j in occupied else 0)
        rest = tuple(sorted(occupied - {i, j}))
        groups[rest][local] += amp
    rho = np.zeros((4, 4), dtype=complex)
    for amps in groups.values():
        rho += np.outer(amps, amps.conj())
    return rho

def von_neumann_entropy(rho):
    evals = np.linalg.eigvalsh(rho)
    evals = evals[evals > 1e-12]
    return -np.sum(evals * np.log2(evals + 1e-16))

def mutual_information(psi, i, j):
    rho_ij = reduced_density_pair(psi, i, j)
    rho_i = np.array([[rho_ij[0,0]+rho_ij[1,1], rho_ij[0,2]+rho_ij[1,3]],
                      [rho_ij[2,0]+rho_ij[3,1], rho_ij[2,2]+rho_ij[3,3]]], dtype=complex)
    rho_j = np.array([[rho_ij[0,0]+rho_ij[2,2], rho_ij[0,1]+rho_ij[2,3]],
                      [rho_ij[1,0]+rho_ij[3,2], rho_ij[1,1]+rho_ij[3,3]]], dtype=complex)
    return von_neumann_entropy(rho_i) + von_neumann_entropy(rho_j) - von_neumann_entropy(rho_ij)

def all_pairwise_mi(psi):
    mi = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            mi[i, j] = mi[j, i] = mutual_information(psi, i, j)
    return mi

def fidelity(a, b):
    return float(np.abs(np.vdot(a, b))**2)

# ============================================================================
# Experiments
# ============================================================================

def geometry_validation():
    """Check reversibility, sequential action, and commutativity of fold maps."""
    print("=== Geometry Validation ===")
    pos0 = BASE_POS.copy()
    # Forward A then reverse A
    pos_list, posA = integrate_flow(pos0, "A", duration=1.0, n_steps=50, depth=1.0)
    pos_list_rev, pos_back = integrate_flow(posA, "A", duration=1.0, n_steps=50, depth=-1.0)
    rev_error = np.max(np.abs(pos_back - pos0))
    print(f"  Reversibility error (A then -A): {rev_error:.2e}")

    # Sequential: A then B vs B on original
    _, posAB = integrate_flow(posA, "B", duration=1.0, n_steps=40, depth=1.0)
    _, posB = integrate_flow(pos0, "B", duration=1.0, n_steps=40, depth=1.0)
    _, posBA = integrate_flow(posB, "A", duration=1.0, n_steps=40, depth=1.0)
    comm_error = np.max(np.abs(posAB - posBA))
    print(f"  Geometric commutator ||AB - BA||_∞: {comm_error:.2e}")

    # Does B act on output of A? (yes, by construction)
    results = {
        "reversibility_error": float(rev_error),
        "geometric_commutator_inf": float(comm_error),
        "note": "Flows are integrated ODE; sequential by construction. Commutator measured on final embeddings."
    }
    with open(os.path.join(OUTDIR, "geometry_validation.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_magnus_continuous():
    """Repeat Magnus experiment on continuous flow geometry."""
    print("=== Magnus on Continuous Geometry ===")
    duration = 4.0
    n_steps = 30
    pos = BASE_POS.copy()
    # Continuous sigmoid-like ramp of fold A (rate varies)
    t = np.linspace(0, 1, n_steps+1)
    # rate schedule: higher in middle
    rates = 1.5 * np.exp(-((t[:-1]-0.5)/0.2)**2)
    positions = [pos.copy()]
    Js = []
    t_points = np.linspace(0, duration, n_steps+1)
    for k in range(n_steps):
        pos_list, pos = integrate_flow(pos, "A", duration=duration/n_steps, n_steps=1,
                                       depth=1.0, rate=rates[k])
        positions.append(pos.copy())
        # J at midpoint
        Js.append(coupling_matrix(pos))
    init_config = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    psi_exact, Us = evolve_piecewise(Js, t_points, psi0)

    # Omega1
    intH = np.zeros((DIM, DIM), dtype=complex)
    dt = np.diff(t_points)
    for k in range(len(dt)):
        H = build_hamiltonian(Js[k])
        intH += H * dt[k]
    Omega1 = -1j * intH
    psi1 = expm(Omega1) @ psi0
    psi1 /= np.linalg.norm(psi1)

    # Coarse Omega2
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    n_sample = 8
    for a in range(n_sample):
        for b in range(a):
            Ha = build_hamiltonian(Js[a * n_steps // n_sample])
            Hb = build_hamiltonian(Js[b * n_steps // n_sample])
            comm = Ha @ Hb - Hb @ Ha
            weight = (duration / n_sample)**2 / 2
            Omega2 += -0.5 * weight * comm
    psi2 = expm(Omega1 + Omega2) @ psi0
    psi2 /= np.linalg.norm(psi2)

    H_early = build_hamiltonian(Js[2])
    H_late = build_hamiltonian(Js[-3])
    comm_norm = norm(H_early @ H_late - H_late @ H_early)

    results = {
        "fidelity_exact_vs_Omega1": fidelity(psi_exact, psi1),
        "fidelity_exact_vs_Omega1_Omega2": fidelity(psi_exact, psi2),
        "sample_commutator_norm": float(comm_norm),
        "intH_norm": float(norm(intH)),
        "geometry": "continuous_vector_field_flow"
    }
    print(f"  Fid(exact, Ω1) = {results['fidelity_exact_vs_Omega1']:.6f}")
    print(f"  Fid(exact, Ω1+Ω2) = {results['fidelity_exact_vs_Omega1_Omega2']:.6f}")
    print(f"  Commutator norm = {comm_norm:.4e}")
    with open(os.path.join(OUTDIR, "magnus_continuous.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results, psi_exact, Us, psi0

def run_echo_and_cycle():
    """Corrected quantum echo + closed cycle on continuous geometry."""
    print("=== Exact Inverse Echo & Closed Cycle ===")
    # Build a cycle: A up, B up, A down, B down
    pos = BASE_POS.copy()
    segments = []
    # A forward
    plist, pos = integrate_flow(pos, "A", 1.5, n_steps=20, depth=1.0)
    segments.append(("A+", plist))
    # B forward
    plist, pos = integrate_flow(pos, "B", 1.5, n_steps=20, depth=1.0)
    segments.append(("B+", plist))
    # A reverse
    plist, pos = integrate_flow(pos, "A", 1.5, n_steps=20, depth=-1.0)
    segments.append(("A-", plist))
    # B reverse
    plist, pos = integrate_flow(pos, "B", 1.5, n_steps=20, depth=-1.0)
    segments.append(("B-", plist))

    # Collect Js and times
    Js = []
    t_points = [0.0]
    t = 0.0
    dt_seg = 1.5 / 20
    for name, plist in segments:
        for p in plist[1:]:
            Js.append(coupling_matrix(p))
            t += dt_seg
            t_points.append(t)
    t_points = np.array(t_points)

    init_config = tuple(sorted([0, 2, 4]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    psi_cycle, Us = evolve_piecewise(Js, t_points, psi0)
    psi_echo = exact_inverse_echo(psi_cycle, Us)

    # Forward on reverse geometric path (ordinary, not inverse unitary)
    # (already have reverse segments; just re-evolve from psi0 on reverse Js)
    Js_rev = Js[::-1]
    psi_rev_path, _ = evolve_piecewise(Js_rev, t_points, psi0)

    results = {
        "fid_after_cycle_vs_init": fidelity(psi_cycle, psi0),
        "fid_exact_echo_vs_init": fidelity(psi_echo, psi0),
        "fid_reverse_path_vs_init": fidelity(psi_rev_path, psi0),
        "geometry_return_error": float(np.max(np.abs(pos - BASE_POS))),
        "note": "Exact echo uses U† in reverse order. Reverse-path is ordinary forward evolution on reversed schedule."
    }
    print(f"  Fid after cycle: {results['fid_after_cycle_vs_init']:.6f}")
    print(f"  Fid exact echo:  {results['fid_exact_echo_vs_init']:.6f}")
    print(f"  Geometry return error: {results['geometry_return_error']:.2e}")
    with open(os.path.join(OUTDIR, "echo_cycle_continuous.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_parameter_sweep():
    """Sweep ℓ, coupling scale, duration, depth — where Magnus accuracy fails."""
    print("=== Parameter Sweep (Magnus accuracy) ===")
    sweep = []
    base_ell = 0.5
    for ell in [0.3, 0.5, 0.8, 1.2]:
        for depth in [0.5, 1.0, 1.5]:
            for T in [2.0, 4.0, 8.0]:
                # Quick Magnus check
                n_steps = 20
                pos = BASE_POS.copy()
                t = np.linspace(0, 1, n_steps)
                rates = np.ones(n_steps)
                Js = []
                for k in range(n_steps):
                    _, pos = integrate_flow(pos, "A", T/n_steps, n_steps=1, depth=depth, rate=rates[k])
                    J = coupling_matrix(pos, ell=ell)
                    Js.append(J * (1.0))  # scale=1
                t_points = np.linspace(0, T, n_steps+1)
                init_config = tuple(sorted(range(N_EXC)))
                psi0 = np.zeros(DIM, dtype=complex)
                psi0[INDEX[init_config]] = 1.0
                psi_exact, _ = evolve_piecewise(Js, t_points, psi0)
                intH = np.zeros((DIM, DIM), dtype=complex)
                dt = np.diff(t_points)
                for k in range(len(dt)):
                    intH += build_hamiltonian(Js[k]) * dt[k]
                psi1 = expm(-1j * intH) @ psi0
                psi1 /= np.linalg.norm(psi1)
                fid = fidelity(psi_exact, psi1)
                sweep.append({
                    "ell": ell, "depth": depth, "T": T,
                    "fid_Omega1": fid,
                    "max_J": float(np.max([np.max(J) for J in Js]))
                })
                print(f"  ell={ell:.1f} depth={depth:.1f} T={T:.1f}  Fid1={fid:.5f}")
    with open(os.path.join(OUTDIR, "parameter_sweep.json"), "w") as f:
        json.dump(sweep, f, indent=2)
    return sweep

def run_fold_order_continuous():
    """Fold order with sequential continuous flows."""
    print("=== Fold Order (Continuous) ===")
    orders = ["AB", "BA", "ABC", "ACB"]
    results = {}
    for order in orders:
        pos = BASE_POS.copy()
        for fold in order:
            _, pos = integrate_flow(pos, fold, duration=1.2, n_steps=15, depth=1.0)
        # Evolve quantum during the whole sequence (simplified: final J only for speed, or full)
        # For consistency, re-integrate collecting Js
        pos = BASE_POS.copy()
        Js = []
        t_points = [0.0]
        t = 0.0
        for fold in order:
            plist, pos = integrate_flow(pos, fold, 1.2, n_steps=12, depth=1.0)
            for p in plist[1:]:
                Js.append(coupling_matrix(p))
                t += 1.2/12
                t_points.append(t)
        t_points = np.array(t_points)
        init_config = tuple(sorted([1, 3, 5]))
        psi0 = np.zeros(DIM, dtype=complex)
        psi0[INDEX[init_config]] = 1.0
        psi_f, _ = evolve_piecewise(Js, t_points, psi0)
        mi = all_pairwise_mi(psi_f)
        results[order] = {
            "MI_mean": float(np.mean(mi[np.triu_indices(12,1)])),
            "final_geo_dev": float(np.mean(np.linalg.norm(pos - BASE_POS, axis=1)))
        }
        print(f"  {order}: <MI>={results[order]['MI_mean']:.4f}")
    with open(os.path.join(OUTDIR, "fold_order_continuous.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

if __name__ == "__main__":
    print("Phase 8E-G: Continuous Recursive Geometry")
    print(f"Sector dim: {DIM}")
    geo = geometry_validation()
    mag, _, _, _ = run_magnus_continuous()
    echo = run_echo_and_cycle()
    sweep = run_parameter_sweep()
    fold = run_fold_order_continuous()
    summary = {
        "geometry_validation": geo,
        "magnus_continuous": mag,
        "echo_cycle": echo,
        "fold_order": fold,
        "sweep_count": len(sweep)
    }
    with open(os.path.join(OUTDIR, "phase8e_g_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\nPhase 8E-G complete. Results in", OUTDIR)
