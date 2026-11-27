#!/usr/bin/env python3
"""
Phase 8E: Recursive Geometric Memory, Noncommuting Dynamics & Emergent Information Structure
Higher-Dimensional Localization Hypothesis

Executable research package implementing Experiments A–F on a 12-patch icosahedral shell model.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
import json
import os
from collections import defaultdict

OUTDIR = "/workspace/artifacts/phase8e"
os.makedirs(OUTDIR, exist_ok=True)

# ============================================================================
# Geometry: 12-vertex icosahedron in R^4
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
    # Embed in R^4 with w=0
    verts4 = np.zeros((12, 4))
    verts4[:, :3] = verts
    return verts4

BASE_POS = icosahedron_vertices()

# Intrinsic distances (chordal / angular proxy on S^2)
def compute_intrinsic_distances(pos3=None):
    if pos3 is None:
        pos3 = BASE_POS[:, :3]
    d = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            # Angular distance
            c = np.clip(np.dot(pos3[i], pos3[j]), -1, 1)
            d[i, j] = d[j, i] = np.arccos(c)
    return d

D_INT = compute_intrinsic_distances()

# Graph neighbors (icosahedron edges ~ 1.107 rad)
NEIGHBORS = [(i, j) for i in range(12) for j in range(i+1, 12) if D_INT[i, j] < 1.2]

def ambient_distances(pos):
    d = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            d[i, j] = d[j, i] = np.linalg.norm(pos[i] - pos[j])
    return d

# ============================================================================
# Fold definitions (smooth compact-support-like displacements in R^4)
# ============================================================================

# Define three fold groups: complementary sets of vertices for recursive folds
FOLD_A_SITES = [0, 1, 2, 3]      # one "cap"
FOLD_B_SITES = [4, 5, 6, 7]
FOLD_C_SITES = [8, 9, 10, 11]

def apply_fold(pos, sites, strength, axis=3, shear=0.0):
    """Smooth displacement: move selected sites in w-direction + optional shear.
    strength in [0,1], compact-support style via raised cosine profile conceptually.
    """
    p = pos.copy()
    for idx in sites:
        # Primary localization: push into 4th dimension
        p[idx, axis] += strength * 0.8
        # Mild radial contraction toward group centroid (self-feeding fold)
        centroid = np.mean(pos[sites, :3], axis=0)
        p[idx, :3] += strength * 0.3 * (centroid - pos[idx, :3])
        # Optional shear
        if shear != 0:
            p[idx, (axis + 1) % 3] += shear * strength * 0.2
    return p

def embedding_at(sA, sB, sC, base=None):
    """Compose sequential folds. Order matters for noncommuting geometry."""
    if base is None:
        base = BASE_POS.copy()
    p = base.copy()
    p = apply_fold(p, FOLD_A_SITES, sA)
    p = apply_fold(p, FOLD_B_SITES, sB)
    p = apply_fold(p, FOLD_C_SITES, sC)
    return p

# ============================================================================
# Coupling and Hamiltonian
# ============================================================================

ELL = 0.5          # ambient localization length
XI = 1.2           # intrinsic decay
G_SCALE = 1.0

def coupling_matrix(pos, ell=ELL):
    d_amb = ambient_distances(pos)
    J = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            g_int = np.exp(-D_INT[i, j] / XI)
            jval = np.exp(-d_amb[i, j] / ell) * g_int * G_SCALE
            J[i, j] = J[j, i] = jval
    return J

# ============================================================================
# Quantum sector: N-excitation subspace (default N=3 for tractability + richness)
# ============================================================================

N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {config: k for k, config in enumerate(BASIS)}

def build_hamiltonian(J):
    """XX+YY exchange in the N-excitation sector.
    Equivalent to hopping: |...1_i 0_j...> <-> |...0_i 1_j...> with amplitude J_ij
    """
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, config in enumerate(BASIS):
        occupied = set(config)
        for i in range(12):
            for j in range(i+1, 12):
                if J[i, j] == 0:
                    continue
                # Hop i->j if i occupied and j empty
                if i in occupied and j not in occupied:
                    new_occ = (occupied - {i}) | {j}
                    new_config = tuple(sorted(new_occ))
                    if new_config in INDEX:
                        m = INDEX[new_config]
                        # XX+YY/2 contributes +J for the hop (real symmetric)
                        H[k, m] += J[i, j]
                        H[m, k] += J[i, j]
    return H

# ============================================================================
# Observables: mutual information, fidelity, etc.
# ============================================================================

def state_to_amplitudes(psi):
    """Map sector state vector to full computational basis amplitudes (sparse)."""
    # For MI we compute reduced densities directly in sector
    return psi

def reduced_density_pair(psi, i, j):
    """Partial trace over all sites except i and j, within the N-exc sector.
    Returns 4x4 density matrix in basis |00>, |01>, |10>, |11> for sites (i,j).
    """
    rho = np.zeros((4, 4), dtype=complex)
    # Map local config to index: 00=0, 01=1, 10=2, 11=3  (j is bit 0, i is bit 1)
    for k, config in enumerate(BASIS):
        amp = psi[k]
        if abs(amp) < 1e-15:
            continue
        occupied = set(config)
        local = 0
        if i in occupied:
            local |= 2
        if j in occupied:
            local |= 1
        # The rest of the configuration
        rest = tuple(sorted(occupied - {i, j}))
        n_rest = N_EXC - bin(local).count('1')
        # We accumulate into rho[local, local] but need coherences: group by rest config
        # For efficiency, use a dict of rest -> amplitudes per local
    # Better: group by complementary configuration
    from collections import defaultdict
    groups = defaultdict(lambda: np.zeros(4, dtype=complex))
    for k, config in enumerate(BASIS):
        amp = psi[k]
        if abs(amp) < 1e-15:
            continue
        occupied = set(config)
        local = 0
        if i in occupied:
            local |= 2
        if j in occupied:
            local |= 1
        rest = tuple(sorted(occupied - {i, j}))
        groups[rest][local] += amp
    for rest, amps in groups.items():
        # Outer product contribution
        rho += np.outer(amps, amps.conj())
    return rho

def von_neumann_entropy(rho):
    evals = np.linalg.eigvalsh(rho)
    evals = evals[evals > 1e-12]
    return -np.sum(evals * np.log2(evals))

def mutual_information(psi, i, j):
    rho_ij = reduced_density_pair(psi, i, j)
    # Single site reductions
    rho_i = np.zeros((2, 2), dtype=complex)
    rho_j = np.zeros((2, 2), dtype=complex)
    # Trace out
    # |00>,|01>,|10>,|11|
    rho_i[0, 0] = rho_ij[0, 0] + rho_ij[1, 1]
    rho_i[1, 1] = rho_ij[2, 2] + rho_ij[3, 3]
    rho_i[0, 1] = rho_ij[0, 2] + rho_ij[1, 3]
    rho_i[1, 0] = rho_i[0, 1].conj()
    rho_j[0, 0] = rho_ij[0, 0] + rho_ij[2, 2]
    rho_j[1, 1] = rho_ij[1, 1] + rho_ij[3, 3]
    rho_j[0, 1] = rho_ij[0, 1] + rho_ij[2, 3]
    rho_j[1, 0] = rho_j[0, 1].conj()
    s_i = von_neumann_entropy(rho_i)
    s_j = von_neumann_entropy(rho_j)
    s_ij = von_neumann_entropy(rho_ij)
    return s_i + s_j - s_ij

def all_pairwise_mi(psi):
    mi = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            val = mutual_information(psi, i, j)
            mi[i, j] = mi[j, i] = val
    return mi

def fidelity(psi1, psi2):
    return np.abs(np.vdot(psi1, psi2))**2

# ============================================================================
# Time evolution utilities
# ============================================================================

def evolve_piecewise(J_schedule, t_points, psi0, n_steps_per_interval=1):
    """Evolve under piecewise-constant approximation of H(t).
    J_schedule: list of J matrices at interval midpoints or endpoints.
    """
    psi = psi0.copy()
    dt = np.diff(t_points)
    for k in range(len(dt)):
        H = build_hamiltonian(J_schedule[k])
        U = expm(-1j * H * dt[k])
        psi = U @ psi
        psi /= np.linalg.norm(psi)
    return psi

def compute_action(J_schedule, t_points):
    """A_ij = integral J_ij(t) dt under piecewise constant."""
    A = np.zeros((12, 12))
    dt = np.diff(t_points)
    for k in range(len(dt)):
        A += J_schedule[k] * dt[k]
    return A

# ============================================================================
# Schedule generators (same geometric path, different timing)
# ============================================================================

def schedule_linear(n=40):
    return np.linspace(0, 1, n)

def schedule_early_dwell(n=40):
    t = np.linspace(0, 1, n)
    return np.clip(2 * t, 0, 1)  # fast then hold? Wait, better parametric
    # Actually for path parameter s(t)

def make_schedule(name, n=50):
    t = np.linspace(0, 1, n)
    if name == "linear":
        s = t
    elif name == "early_dwell":
        s = np.where(t < 0.3, t / 0.3, 1.0)
    elif name == "late_snap":
        s = np.where(t < 0.7, 0.0, (t - 0.7) / 0.3)
    elif name == "sigmoid":
        s = 1 / (1 + np.exp(-12 * (t - 0.5)))
    elif name == "smoothstep":
        s = t * t * (3 - 2 * t)
    elif name == "smootherstep":
        s = t * t * t * (t * (t * 6 - 15) + 10)
    elif name == "cosine":
        s = 0.5 * (1 - np.cos(np.pi * t))
    else:
        s = t
    return t, s

# ============================================================================
# Experiment runners
# ============================================================================

def run_experiment_A():
    """Different schedules, same geometric path (single fold A for clarity)."""
    print("=== Experiment A: Action vs Mutual Information ===")
    results = {}
    schedules = ["linear", "early_dwell", "late_snap", "sigmoid", "smoothstep", "smootherstep", "cosine"]
    T = 5.0  # total time
    n = 40
    # Initial state: localized excitation on site 0, rest filled to N_EXC-1 randomly but fixed
    # For reproducibility: first N_EXC-1 sites + site 0, but ensure valid
    init_config = tuple(sorted([0] + list(range(1, N_EXC))))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0

    for name in schedules:
        t_norm, s = make_schedule(name, n)
        t_points = t_norm * T
        positions = []
        Js = []
        for sk in s:
            pos = embedding_at(sk, 0.0, 0.0)
            positions.append(pos)
            Js.append(coupling_matrix(pos))
        # Piecewise at midpoints for better accuracy
        J_mid = []
        t_mid = []
        for k in range(len(t_points)-1):
            sm = 0.5 * (s[k] + s[k+1])
            pos = embedding_at(sm, 0, 0)
            J_mid.append(coupling_matrix(pos))
            t_mid.append(0.5 * (t_points[k] + t_points[k+1]))
        # Evolve
        psi_f = evolve_piecewise(J_mid, t_points, psi0)
        A = compute_action(J_mid, t_points)
        mi = all_pairwise_mi(psi_f)
        # Focus on a representative pair that is strongly affected: 0 and a neighbor
        pair = (0, 1)
        results[name] = {
            "A_03_proxy": float(A[pair]),
            "A_matrix_norm": float(norm(A)),
            "MI_pair": float(mi[pair]),
            "MI_mean": float(np.mean(mi[np.triu_indices(12, 1)])),
            "MI_max": float(np.max(mi)),
            "final_norm": float(np.linalg.norm(psi_f)),
            "s_final": float(s[-1])
        }
        print(f"  {name:15s}  A[{pair}]={A[pair]:.4f}  MI={mi[pair]:.4f}  <MI>={results[name]['MI_mean']:.4f}")
    with open(os.path.join(OUTDIR, "expA_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_experiment_B():
    """Magnus expansion diagnostics."""
    print("=== Experiment B: Magnus / Time Ordering ===")
    T = 4.0
    n = 30
    t_norm, s = make_schedule("sigmoid", n)
    t_points = t_norm * T
    J_list = []
    for sk in s:
        pos = embedding_at(sk, 0.2, 0.1)
        J_list.append(coupling_matrix(pos))
    # Exact piecewise
    init_config = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    psi_exact = evolve_piecewise(J_list[:-1], t_points, psi0)
    # Omega1 = -i int H dt   (but we compare U ~ exp(Omega1) )
    # Compute int H dt
    intH = np.zeros((DIM, DIM), dtype=complex)
    dt = np.diff(t_points)
    for k in range(len(dt)):
        H = build_hamiltonian(J_list[k])
        intH += H * dt[k]
    Omega1 = -1j * intH
    U1 = expm(Omega1)
    psi1 = U1 @ psi0
    psi1 /= np.linalg.norm(psi1)
    # Omega2 approximation (sample)
    # For full Omega2 it's expensive; we estimate commutator contribution via a few samples
    # Compute [H(t1), H(t2)] integrated roughly
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    n_sample = 8
    for a in range(n_sample):
        for b in range(a):
            Ha = build_hamiltonian(J_list[a * n // n_sample])
            Hb = build_hamiltonian(J_list[b * n // n_sample])
            comm = Ha @ Hb - Hb @ Ha
            # Weight by time measure (crude)
            weight = (T / n_sample) ** 2 / 2
            Omega2 += -0.5 * weight * comm
    U2 = expm(Omega1 + Omega2)
    psi2 = U2 @ psi0
    psi2 /= np.linalg.norm(psi2)
    fid1 = fidelity(psi_exact, psi1)
    fid2 = fidelity(psi_exact, psi2)
    # Commutator norm diagnostic
    H_early = build_hamiltonian(J_list[2])
    H_late = build_hamiltonian(J_list[-3])
    comm_norm = norm(H_early @ H_late - H_late @ H_early)
    results = {
        "fidelity_exact_vs_Omega1": float(fid1),
        "fidelity_exact_vs_Omega1_Omega2": float(fid2),
        "sample_commutator_norm": float(comm_norm),
        "intH_norm": float(norm(intH)),
        "note": "Omega2 is a coarse quadrature; higher Magnus or finer sampling improves it."
    }
    print(f"  Fid(exact, exp(Omega1)) = {fid1:.6f}")
    print(f"  Fid(exact, exp(Omega1+Omega2)) = {fid2:.6f}")
    print(f"  Sample ||[H_early, H_late]|| = {comm_norm:.4e}")
    with open(os.path.join(OUTDIR, "expB_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_experiment_C():
    """Closed geometric cycle and residual quantum memory."""
    print("=== Experiment C: Geometric Memory / Closed Cycle ===")
    T_segment = 2.0
    n = 20
    # Path: M0 -> M1 (fold A) -> M2 (fold B) -> M0 (unfold)
    # Forward
    def path_forward():
        segs = []
        # A up
        _, sA = make_schedule("smoothstep", n)
        for sk in sA:
            segs.append(embedding_at(sk, 0, 0))
        # B up
        _, sB = make_schedule("smoothstep", n)
        for sk in sB:
            segs.append(embedding_at(1.0, sk, 0))
        # Both down
        _, sD = make_schedule("smoothstep", n)
        for sk in sD:
            segs.append(embedding_at(1-sk, 1-sk, 0))
        return segs
    positions = path_forward()
    Js = [coupling_matrix(p) for p in positions]
    t_points = np.linspace(0, 3 * T_segment, len(Js))
    init_config = tuple(sorted([0, 2, 4]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    psi_forward = evolve_piecewise(Js[:-1], t_points, psi0)
    # Static (no geometry change)
    J_static = coupling_matrix(BASE_POS)
    Js_static = [J_static] * (len(t_points)-1)
    psi_static = evolve_piecewise(Js_static, t_points, psi0)
    # Quantum echo: reverse unitary
    # Approximate by evolving with -H under reverse schedule
    Js_rev = Js[::-1]
    psi_echo = evolve_piecewise(Js_rev[:-1], t_points, psi_forward)
    # Residual
    fid_forward_vs_init = fidelity(psi_forward, psi0)
    fid_echo_vs_init = fidelity(psi_echo, psi0)
    mi_final = all_pairwise_mi(psi_forward)
    mi_init = all_pairwise_mi(psi0)
    results = {
        "fid_after_cycle_vs_init": float(fid_forward_vs_init),
        "fid_after_echo_vs_init": float(fid_echo_vs_init),
        "fid_static_vs_init": float(fidelity(psi_static, psi0)),
        "MI_mean_after_cycle": float(np.mean(mi_final[np.triu_indices(12,1)])),
        "MI_mean_init": float(np.mean(mi_init[np.triu_indices(12,1)])),
        "note": "Nonzero residual after geometric return indicates accumulated unitary memory from noncommuting sequence."
    }
    print(f"  Fid after closed cycle: {fid_forward_vs_init:.6f}")
    print(f"  Fid after quantum echo: {fid_echo_vs_init:.6f}")
    with open(os.path.join(OUTDIR, "expC_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_experiment_D():
    """Fold order permutations."""
    print("=== Experiment D: Fold Order ===")
    orders = ["ABC", "ACB", "BAC", "BCA", "CAB", "CBA"]
    T = 1.5
    n = 15
    results = {}
    init_config = tuple(sorted([1, 3, 5]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    for order in orders:
        segs = []
        for fold in order:
            _, s = make_schedule("linear", n)
            for sk in s:
                if fold == "A":
                    segs.append(embedding_at(sk, 0, 0))
                elif fold == "B":
                    segs.append(embedding_at(0, sk, 0))
                elif fold == "C":
                    segs.append(embedding_at(0, 0, sk))
        # After all three, continue a bit
        Js = [coupling_matrix(p) for p in segs]
        t_points = np.linspace(0, 3*T, len(Js))
        psi_f = evolve_piecewise(Js[:-1], t_points, psi0)
        mi = all_pairwise_mi(psi_f)
        final_pos = segs[-1]
        # Geometric distance from identity
        geo_dev = np.mean([np.linalg.norm(final_pos[i] - BASE_POS[i]) for i in range(12)])
        results[order] = {
            "MI_mean": float(np.mean(mi[np.triu_indices(12,1)])),
            "MI_max": float(np.max(mi)),
            "geo_deviation": float(geo_dev),
            "fid_to_init": float(fidelity(psi_f, psi0))
        }
        print(f"  {order}: <MI>={results[order]['MI_mean']:.4f}  geo_dev={geo_dev:.4f}")
    with open(os.path.join(OUTDIR, "expD_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def run_experiment_E():
    """Recursive information memory: track MI over successive folds."""
    print("=== Experiment E: Recursive Memory Tracking ===")
    T = 2.0
    n = 20
    # Sequence of folds
    sequence = [("A", 1.0), ("B", 1.0), ("A", 0.3), ("C", 1.0)]
    history = []
    init_config = tuple(sorted([0, 1, 2]))
    psi = np.zeros(DIM, dtype=complex)
    psi[INDEX[init_config]] = 1.0
    t_global = 0.0
    for fold_name, target in sequence:
        _, s = make_schedule("smoothstep", n)
        s = s * target
        for sk in s:
            if fold_name == "A":
                pos = embedding_at(sk, 0, 0)
            elif fold_name == "B":
                pos = embedding_at(0, sk, 0)
            else:
                pos = embedding_at(0, 0, sk)
            J = coupling_matrix(pos)
            H = build_hamiltonian(J)
            dt = T / n
            U = expm(-1j * H * dt)
            psi = U @ psi
            psi /= np.linalg.norm(psi)
            t_global += dt
            mi = all_pairwise_mi(psi)
            history.append({
                "t": t_global,
                "fold": fold_name,
                "MI_mean": float(np.mean(mi[np.triu_indices(12,1)])),
                "MI_01": float(mi[0,1]),
                "MI_45": float(mi[4,5]),
                "MI_max": float(np.max(mi))
            })
    results = {"history_length": len(history), "final_MI_mean": history[-1]["MI_mean"],
               "peak_MI": max(h["MI_max"] for h in history)}
    # Save full history
    with open(os.path.join(OUTDIR, "expE_history.json"), "w") as f:
        json.dump(history, f)
    print(f"  Final <MI> = {results['final_MI_mean']:.4f}, peak = {results['peak_MI']:.4f}")
    with open(os.path.join(OUTDIR, "expE_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results, history

def run_experiment_F():
    """Adiabatic exploration in the sector."""
    print("=== Experiment F: Adiabatic Comparator ===")
    # Slow ramp of a single fold
    speeds = [0.5, 1.0, 2.0, 5.0, 10.0]  # total T
    results = {}
    init_config = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_config]] = 1.0
    for T in speeds:
        n = max(20, int(T * 10))
        _, s = make_schedule("smoothstep", n)
        t_points = np.linspace(0, T, n)
        Js = [coupling_matrix(embedding_at(sk, 0, 0)) for sk in s]
        psi_f = evolve_piecewise(Js[:-1], t_points, psi0)
        # Instantaneous ground state at end (approximate by diagonalizing final H)
        H_final = build_hamiltonian(Js[-1])
        evals, evecs = np.linalg.eigh(H_final)
        gs = evecs[:, 0]
        fid_gs = fidelity(psi_f, gs)
        energy = np.real(np.vdot(psi_f, H_final @ psi_f))
        e0 = evals[0]
        results[str(T)] = {
            "fidelity_to_final_gs": float(fid_gs),
            "energy_excess": float(energy - e0),
            "gap": float(evals[1] - evals[0])
        }
        print(f"  T={T:5.1f}  Fid_to_GS={fid_gs:.4f}  E_excess={energy-e0:.4e}  gap={evals[1]-evals[0]:.4e}")
    with open(os.path.join(OUTDIR, "expF_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    print("Phase 8E Research Package")
    print(f"Sector dimension (N={N_EXC}): {DIM}")
    print(f"Icosahedron neighbors: {len(NEIGHBORS)}")
    np.random.seed(42)
    resA = run_experiment_A()
    resB = run_experiment_B()
    resC = run_experiment_C()
    resD = run_experiment_D()
    resE, histE = run_experiment_E()
    resF = run_experiment_F()
    # Summary plot data
    summary = {
        "experiment_A": resA,
        "experiment_B": resB,
        "experiment_C": resC,
        "experiment_D": resD,
        "experiment_E": resE,
        "experiment_F": resF,
        "model_params": {
            "N_EXC": N_EXC,
            "ELL": ELL,
            "XI": XI,
            "DIM": DIM
        }
    }
    with open(os.path.join(OUTDIR, "phase8e_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\n=== All experiments completed. Results written to", OUTDIR)
