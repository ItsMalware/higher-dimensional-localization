#!/usr/bin/env python3
"""
Phase 11 — Quantum Dynamics & Fold-Order Memory
on a Coupled 4D Flow (swirl + invagination)

Joint program: Grok quantum branch.
12-site, N_EXC=3 (dim=220) Hamiltonian.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

OUTDIR = "/workspace/artifacts/phase11"
os.makedirs(OUTDIR, exist_ok=True)

# ============================================================================
# Coupled 4D geometry: skew-symmetric swirl + localized invagination
# ∂ẋ_{1..3}/∂x4 ≠ 0 by construction
# ============================================================================

def generate_sphere_mesh(n_theta=9, n_phi=18):
    theta = np.linspace(0.1, np.pi-0.1, n_theta)
    phi = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    pts3 = np.stack([np.sin(th)*np.cos(ph),
                     np.sin(th)*np.sin(ph),
                     np.cos(th)], -1).reshape(-1, 3)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3), 4))
    pts4[:, :3] = pts3
    return pts4

MESH0 = generate_sphere_mesh()

def get_control():
    phi = (1 + np.sqrt(5)) / 2
    ico = []
    for i in [-1., 1.]:
        for j in [-1., 1.]:
            ico += [[0, i, j*phi], [i, j*phi, 0], [j*phi, 0, i]]
    ico = np.array(ico)
    ico /= np.linalg.norm(ico[0])
    _, idx = cKDTree(MESH0[:, :3]).query(ico, k=1)
    return np.unique(idx)[:12]

CONTROL = get_control()

def angular(a, b):
    return np.arccos(np.clip(np.dot(a, b), -1, 1))

D_INT = np.array([[angular(MESH0[CONTROL[i], :3], MESH0[CONTROL[j], :3])
                   for j in range(12)] for i in range(12)])

def coupled_vector_field(x, stage=0, strength=1.0):
    """
    Coupled R^4 flow with bounded x4 modulation.
    - tanh(x4) prevents exponential runaway
    - 4D Gaussian envelope localizes the field
    - ∂ẋ_{1..3}/∂x4 ≠ 0 still holds inside the envelope
    """
    vel = np.zeros_like(x)
    x4 = x[..., 3]
    r4 = np.linalg.norm(x, axis=-1)
    envelope = np.exp(-r4**2 / (2 * 2.5**2))          # 4D Gaussian
    x4_mod = np.tanh(x4)                               # bounded modulation
    omega = strength * (0.35 + 0.12 * stage) * (1.0 + 0.6 * x4_mod) * envelope
    # x1-x4 rotation (coupled)
    vel[..., 0] += -omega * x4_mod * 0.35
    vel[..., 3] += omega * x[..., 0] * 0.35
    # x2-x3 shear coupled to x4
    vel[..., 1] += -omega * 0.18 * x[..., 2] * (0.5 + x4_mod)
    vel[..., 2] += omega * 0.18 * x[..., 1] * (0.5 + x4_mod)
    # Localized invagination
    center = np.array([0.0, 0.0, 0.65 - 0.08*stage])
    r = np.linalg.norm(x[..., :3] - center, axis=-1)
    bump = np.exp(-(r / (0.65 + 0.04*stage))**2) * envelope
    invag = strength * (0.8 + 0.4*stage) * bump * (1.0 + 0.4*x4_mod)
    vel[..., 3] += invag * 0.7
    vel[..., :3] += invag[..., None] * 0.3 * (center - x[..., :3])
    return vel

def rk4_step(p, dt, stage, strength):
    k1 = coupled_vector_field(p, stage, strength)
    k2 = coupled_vector_field(p + 0.5*dt*k1, stage, strength)
    k3 = coupled_vector_field(p + 0.5*dt*k2, stage, strength)
    k4 = coupled_vector_field(p + dt*k3, stage, strength)
    return p + (dt/6.0)*(k1 + 2*k2 + 2*k3 + k4)

def evolve_geometry(pos0, n_stages=5, steps_per_stage=8, dt=0.08, strength=1.0):
    """Return list of positions at end of each stage (0..n_stages-1) plus initial."""
    trajectory = [pos0.copy()]
    p = pos0.copy()
    for s in range(n_stages):
        for _ in range(steps_per_stage):
            p = rk4_step(p, dt, stage=s, strength=strength)
        trajectory.append(p.copy())
    return trajectory

def reverse_rk4_invertibility(pos0, n_stages=4, steps_per_stage=8, dt=0.06, strength=1.0):
    """Forward then reverse-step RK4; return max recovery error."""
    p = pos0.copy()
    for s in range(n_stages):
        for _ in range(steps_per_stage):
            p = rk4_step(p, dt, stage=s, strength=strength)
    for s in reversed(range(n_stages)):
        for _ in range(steps_per_stage):
            p = rk4_step(p, -dt, stage=s, strength=strength)
    return float(np.max(np.abs(p - pos0)))

# Isometric control: pure rigid motion in R^4 (no relative approach)
def isometric_trajectory(pos0, n_stages=5, steps_per_stage=8, dt=0.08):
    trajectory = [pos0.copy()]
    p = pos0.copy()
    # Constant small rotation in x1-x2 plane only
    omega = 0.15
    for s in range(n_stages):
        for _ in range(steps_per_stage):
            # simple Euler rigid rotation
            c, sn = np.cos(omega*dt), np.sin(omega*dt)
            x1, x2 = p[:, 0].copy(), p[:, 1].copy()
            p[:, 0] = c*x1 - sn*x2
            p[:, 1] = sn*x1 + c*x2
        trajectory.append(p.copy())
    return trajectory

# ============================================================================
# Quantum core
# ============================================================================

N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {cfg: i for i, cfg in enumerate(BASIS)}

def distances_4d(pos):
    ctrl = pos[CONTROL]
    return np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)

def distances_3d(pos):
    ctrl = pos[CONTROL, :3]
    return np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)

def coupling_matrix(d, ell):
    J = np.exp(-d / ell) * np.exp(-D_INT / 1.1)
    np.fill_diagonal(J, 0.0)
    return J

def build_hamiltonian(J):
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, cfg in enumerate(BASIS):
        occ = set(cfg)
        for i in range(12):
            for j in range(i+1, 12):
                if J[i, j] == 0:
                    continue
                if i in occ and j not in occ:
                    new = tuple(sorted((occ - {i}) | {j}))
                    if new in INDEX:
                        m = INDEX[new]
                        H[k, m] += J[i, j]
                        H[m, k] += J[i, j]
    return H

def evolve_quantum(Js, dt, psi0):
    psi = psi0.copy()
    Us = []
    for J in Js:
        U = expm(-1j * build_hamiltonian(J) * dt)
        psi = U @ psi
        psi /= np.linalg.norm(psi)
        Us.append(U)
    return psi, Us

def purity(psi):
    return float(np.abs(np.vdot(psi, psi))**2)  # always ~1 for pure states; kept for baseline

def von_neumann(rho):
    ev = np.linalg.eigvalsh(rho)
    ev = ev[ev > 1e-12]
    return float(-np.sum(ev * np.log2(ev + 1e-16)))

def reduced_density_pair(psi, i, j):
    groups = {}
    for k, cfg in enumerate(BASIS):
        amp = psi[k]
        if abs(amp) < 1e-14:
            continue
        occ = set(cfg)
        loc = (2 if i in occ else 0) | (1 if j in occ else 0)
        rest = tuple(sorted(occ - {i, j}))
        if rest not in groups:
            groups[rest] = np.zeros(4, dtype=complex)
        groups[rest][loc] += amp
    rho = np.zeros((4, 4), dtype=complex)
    for amps in groups.values():
        rho += np.outer(amps, amps.conj())
    return rho

def mutual_information(psi, i, j):
    rho = reduced_density_pair(psi, i, j)
    ri = np.array([[rho[0,0]+rho[1,1], rho[0,2]+rho[1,3]],
                   [rho[2,0]+rho[3,1], rho[2,2]+rho[3,3]]], dtype=complex)
    rj = np.array([[rho[0,0]+rho[2,2], rho[0,1]+rho[2,3]],
                   [rho[1,0]+rho[3,2], rho[1,1]+rho[3,3]]], dtype=complex)
    return von_neumann(ri) + von_neumann(rj) - von_neumann(rho)

def mi_matrix(psi):
    M = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            M[i, j] = M[j, i] = mutual_information(psi, i, j)
    return M

def fidelity(a, b):
    return float(np.abs(np.vdot(a, b))**2)

# ============================================================================
# Experiment 1: Short-range tunneling (4D vs 3D vs isometric)
# ============================================================================

def experiment_short_range():
    print("=== Exp 1: Short-range tunneling (4D / 3D / isometric) ===")
    ells = [0.15, 0.20, 0.30, 0.42]
    n_stages = 5
    traj_4d = evolve_geometry(MESH0, n_stages=n_stages, strength=1.2, steps_per_stage=10, dt=0.05)
    traj_iso = isometric_trajectory(MESH0, n_stages=n_stages)
    init_cfg = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_cfg]] = 1.0

    results = []
    for ell in ells:
        # 4D distances
        Js_4d = [coupling_matrix(distances_4d(p), ell) for p in traj_4d[1:]]
        psi_4d, _ = evolve_quantum(Js_4d, dt=0.35, psi0=psi0)
        # 3D projected distances
        Js_3d = [coupling_matrix(distances_3d(p), ell) for p in traj_4d[1:]]
        psi_3d, _ = evolve_quantum(Js_3d, dt=0.35, psi0=psi0)
        # isometric control
        Js_iso = [coupling_matrix(distances_4d(p), ell) for p in traj_iso[1:]]
        psi_iso, _ = evolve_quantum(Js_iso, dt=0.35, psi0=psi0)

        mi4 = mi_matrix(psi_4d)
        mi3 = mi_matrix(psi_3d)
        mii = mi_matrix(psi_iso)
        rec = {
            "ell": ell,
            "purity_4d": purity(psi_4d),
            "purity_3d": purity(psi_3d),
            "purity_iso": purity(psi_iso),
            "mean_MI_4d": float(np.mean(mi4[np.triu_indices(12, 1)])),
            "mean_MI_3d": float(np.mean(mi3[np.triu_indices(12, 1)])),
            "mean_MI_iso": float(np.mean(mii[np.triu_indices(12, 1)])),
            "fid_4d_vs_iso": fidelity(psi_4d, psi_iso),
            "fid_4d_vs_3d": fidelity(psi_4d, psi_3d),
            "fid_3d_vs_iso": fidelity(psi_3d, psi_iso),
        }
        results.append(rec)
        print(f"  ell={ell:.2f}  <MI>_4d={rec['mean_MI_4d']:.4f}  "
              f"<MI>_3d={rec['mean_MI_3d']:.4f}  <MI>_iso={rec['mean_MI_iso']:.4f}  "
              f"fid(4d,iso)={rec['fid_4d_vs_iso']:.4f}")
    with open(os.path.join(OUTDIR, "mi_4d_vs_3d.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

# ============================================================================
# Experiment 2: Matched-endpoint fold-order memory on coupled flow
# ============================================================================

def experiment_fold_order():
    print("=== Exp 2: Fold-order memory on coupled 4D flow ===")
    # Two different stage orderings that are designed to approach similar endpoints
    # A: high swirl early; B: high invagination early
    def run_order(order, strength=1.0):
        p = MESH0.copy()
        positions = [p.copy()]
        for s in order:
            for _ in range(6):
                p = rk4_step(p, 0.07, stage=s, strength=strength)
            positions.append(p.copy())
        return positions

    order_AB = [0, 1, 2, 3]
    order_BA = [3, 2, 1, 0]
    pos_AB = run_order(order_AB)
    pos_BA = run_order(order_BA)
    geo_diff = float(np.max(np.abs(pos_AB[-1] - pos_BA[-1])))

    init_cfg = tuple(sorted([1, 3, 5]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_cfg]] = 1.0

    def quantum_along(positions, ell=0.25):
        Js = [coupling_matrix(distances_4d(p), ell) for p in positions[1:]]
        psi, _ = evolve_quantum(Js, dt=0.08, psi0=psi0)
        return psi

    psi_AB = quantum_along(pos_AB)
    psi_BA = quantum_along(pos_BA)
    mi_AB = mi_matrix(psi_AB)
    mi_BA = mi_matrix(psi_BA)
    mi_diff = float(np.mean(np.abs(mi_AB - mi_BA)))

    result = {
        "geo_diff": geo_diff,
        "state_fid": fidelity(psi_AB, psi_BA),
        "mean_abs_MI_diff": mi_diff,
        "purity_AB": purity(psi_AB),
        "purity_BA": purity(psi_BA),
        "mean_MI_AB": float(np.mean(mi_AB[np.triu_indices(12, 1)])),
        "mean_MI_BA": float(np.mean(mi_BA[np.triu_indices(12, 1)])),
    }
    print(f"  geo_diff={geo_diff:.4e}  state_fid={result['state_fid']:.5f}  "
          f"MI_diff={mi_diff:.5f}")
    with open(os.path.join(OUTDIR, "fold_order_coupled4d.json"), "w") as f:
        json.dump(result, f, indent=2)
    return result

# ============================================================================
# Experiment 3: Pocket-boundary entanglement + Magnus accuracy
# ============================================================================

def experiment_pocket_and_magnus():
    print("=== Exp 3: Pocket-boundary entanglement & Magnus ===")
    traj = evolve_geometry(MESH0, n_stages=4, strength=1.2)
    # Use stage 3 as the "sealed" configuration
    pos = traj[3]
    d4 = distances_4d(pos)
    ell = 0.22
    J = coupling_matrix(d4, ell)

    init_cfg = tuple(sorted([0, 2, 4]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init_cfg]] = 1.0
    # Evolve a short time under this J
    psi, _ = evolve_quantum([J]*4, dt=0.12, psi0=psi0)

    # Bipartite entropy across a "boundary" pair vs an exterior pair
    # Boundary proxy: sites 0 and 1 (near north-pole invagination)
    # Exterior: sites 8 and 9
    s_boundary = mutual_information(psi, 0, 1)  # using MI as entanglement proxy for pure state
    s_exterior = mutual_information(psi, 8, 9)

    # Magnus accuracy during rapid approach (use consecutive stages)
    Js = [coupling_matrix(distances_4d(p), ell) for p in traj[1:4]]
    dts = [0.1, 0.1, 0.1]
    psi_exact, _ = evolve_quantum(Js, dt=0.1, psi0=psi0)
    # Omega1
    intH = sum(build_hamiltonian(J)*0.1 for J in Js)
    psi1 = expm(-1j * intH) @ psi0
    psi1 /= np.linalg.norm(psi1)
    # crude Omega2
    Hs = [build_hamiltonian(J) for J in Js]
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    for i in range(len(Hs)):
        for j in range(i):
            comm = Hs[i]@Hs[j] - Hs[j]@Hs[i]
            Omega2 += -0.5 * 0.1 * 0.1 * comm
    psi2 = expm(-1j*intH + Omega2) @ psi0
    psi2 /= np.linalg.norm(psi2)

    result = {
        "MI_boundary_pair": float(s_boundary),
        "MI_exterior_pair": float(s_exterior),
        "purity": purity(psi),
        "fid_Omega1": fidelity(psi_exact, psi1),
        "fid_Omega1_Omega2": fidelity(psi_exact, psi2),
        "note": "Boundary vs exterior uses fixed site pairs as proxies; "
                "Magnus checked on stages 1-3 of coupled flow."
    }
    print(f"  MI_boundary={s_boundary:.4f}  MI_exterior={s_exterior:.4f}")
    print(f"  Fid Ω1={result['fid_Omega1']:.5f}  Fid Ω1+Ω2={result['fid_Omega1_Omega2']:.5f}")
    with open(os.path.join(OUTDIR, "magnus_accuracy.json"), "w") as f:
        json.dump(result, f, indent=2)
    return result

# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    print("Phase 11B — Bounded Coupled 4D Quantum Branch")
    print(f"Sector dimension: {DIM}")
    inv_err = reverse_rk4_invertibility(MESH0, n_stages=4, steps_per_stage=8, dt=0.06, strength=1.2)
    print(f"Reverse-RK4 invertibility error: {inv_err:.3e}")
    r1 = experiment_short_range()
    r2 = experiment_fold_order()
    r3 = experiment_pocket_and_magnus()
    # max |x4| diagnostic
    traj = evolve_geometry(MESH0, n_stages=5, strength=1.2, steps_per_stage=10, dt=0.05)
    w_max = float(np.max(np.abs(traj[-1][:, 3])))
    summary = {
        "short_range": r1,
        "fold_order": r2,
        "pocket_magnus": r3,
        "global_purity_baseline": 1.0,
        "reverse_rk4_invertibility_error": inv_err,
        "w_max_final": w_max,
        "note": "x4 modulation bounded by tanh + 4D Gaussian envelope. "
                "All states remain pure."
    }
    with open(os.path.join(OUTDIR, "phase11_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"w_max = {w_max:.3f}")
    print("\nPhase 11B complete.")
