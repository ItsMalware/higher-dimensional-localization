#!/usr/bin/env python3
"""
Phase 8E-H: Continuum Shell Reconstruction and Geometric Memory
Higher-Dimensional Localization Hypothesis

Genuine smooth ambient flow on a resolved S^2 mesh embedded in R^4.
12-site quantum control sampled from the continuous shell.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_h"
os.makedirs(OUTDIR, exist_ok=True)

# ============================================================================
# Continuum shell: resolved S^2 mesh
# ============================================================================

def generate_sphere_mesh(n_theta=10, n_phi=20):
    """Latitude-longitude mesh, poles excluded to avoid singularity."""
    theta = np.linspace(0.05, np.pi - 0.05, n_theta)
    phi = np.linspace(0, 2 * np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    x = np.sin(th) * np.cos(ph)
    y = np.sin(th) * np.sin(ph)
    z = np.cos(th)
    pts3 = np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
    # Normalize exactly onto S^2
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3), 4))
    pts4[:, :3] = pts3
    return pts4

MESH0 = generate_sphere_mesh(12, 24)  # 288 points
N_MESH = len(MESH0)
print(f"Mesh resolution: {N_MESH} points")

# Fixed material labels = mesh indices
# Select 12 control sites nearest to original icosahedron vertices
def icosahedron_vertices():
    phi = (1 + np.sqrt(5)) / 2
    verts = []
    for i in [-1.0, 1.0]:
        for j in [-1.0, 1.0]:
            verts.append([0, i, j * phi])
            verts.append([i, j * phi, 0])
            verts.append([j * phi, 0, i])
    v = np.array(verts, dtype=float)
    v /= np.linalg.norm(v[0])
    return v

ICO = icosahedron_vertices()
tree = cKDTree(MESH0[:, :3])
_, CONTROL_IDX = tree.query(ICO, k=1)
CONTROL_IDX = np.unique(CONTROL_IDX)  # ensure distinct
if len(CONTROL_IDX) < 12:
    # fallback: first 12
    CONTROL_IDX = np.arange(12)
CONTROL_IDX = CONTROL_IDX[:12]
print(f"Control sites: {CONTROL_IDX}")

# Intrinsic distances among control sites (fixed)
def angular_dist(a, b):
    c = np.clip(np.dot(a, b), -1, 1)
    return np.arccos(c)

D_INT = np.zeros((12, 12))
base_ctrl = MESH0[CONTROL_IDX, :3]
for i in range(12):
    for j in range(i + 1, 12):
        D_INT[i, j] = D_INT[j, i] = angular_dist(base_ctrl[i], base_ctrl[j])

# ============================================================================
# Smooth ambient vector field on R^4
# ============================================================================

def smooth_profile(r, width=0.7):
    """C^∞ compact-support-like bump (Gaussian)."""
    return np.exp(-(r / width) ** 2)

def ambient_vector_field(x, fold_id, rate, depth=1.0, centers=None):
    """
    Smooth vector field V: R^4 → R^4.
    x: (..., 4) array of points
    Defined everywhere; depends on R^3 projection and fixed centers.
    """
    if centers is None:
        centers = {
            "A": np.array([0.0, 0.0, 1.0]),
            "B": np.array([0.0, 0.0, -1.0]),
            "C": np.array([1.0, 0.0, 0.0]),
        }
    center = centers.get(fold_id, centers["A"])
    vel = np.zeros_like(x)
    r = np.linalg.norm(x[..., :3] - center, axis=-1)
    bump = smooth_profile(r, width=0.75)
    # Push into 4th dimension
    vel[..., 3] = rate * depth * bump * 0.55
    # Mild contraction in R^3 toward center (ambient, uses current position)
    direction = center - x[..., :3]
    vel[..., :3] = rate * depth * bump[..., None] * 0.22 * direction
    return vel

def integrate_shell(pos, fold_id, duration, n_steps=30, depth=1.0, rate=1.0):
    """RK2 integration of the ambient field on the entire mesh."""
    dt = duration / n_steps
    trajectory = [pos.copy()]
    p = pos.copy()
    for _ in range(n_steps):
        v1 = ambient_vector_field(p, fold_id, rate, depth)
        v2 = ambient_vector_field(p + 0.5 * dt * v1, fold_id, rate, depth)
        p = p + dt * v2
        trajectory.append(p.copy())
    return trajectory, p

# ============================================================================
# Geometry diagnostics
# ============================================================================

def shell_diagnostics(pos, pos0=None):
    if pos0 is None:
        pos0 = MESH0
    # Embedding quality: mean distance from origin in R^3 component
    r3 = np.linalg.norm(pos[:, :3], axis=1)
    # Area proxy: local nearest-neighbor distances
    tree = cKDTree(pos[:, :3])
    dists, _ = tree.query(pos[:, :3], k=6)
    mean_nn = np.mean(dists[:, 1:])  # exclude self
    # Nonlocal proximity: min ambient distance among control sites that are intrinsically far
    ctrl = pos[CONTROL_IDX]
    d_amb = np.linalg.norm(ctrl[:, None, :] - ctrl[None, :, :], axis=2)
    far_mask = D_INT > 1.5
    min_far_amb = np.min(d_amb[far_mask]) if np.any(far_mask) else np.nan
    return {
        "mean_r3": float(np.mean(r3)),
        "std_r3": float(np.std(r3)),
        "mean_nn_dist": float(mean_nn),
        "min_nonlocal_amb": float(min_far_amb),
        "max_w": float(np.max(np.abs(pos[:, 3]))),
    }

# ============================================================================
# Quantum control (identical 12-site N=3 sector)
# ============================================================================

N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {c: i for i, c in enumerate(BASIS)}

ELL = 0.5
XI = 1.2

def coupling_from_shell(pos, ell=ELL):
    ctrl = pos[CONTROL_IDX]
    d_amb = np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)
    J = np.zeros((12, 12))
    for i in range(12):
        for j in range(i + 1, 12):
            g = np.exp(-D_INT[i, j] / XI)
            J[i, j] = J[j, i] = np.exp(-d_amb[i, j] / ell) * g
    return J

def build_hamiltonian(J):
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, config in enumerate(BASIS):
        occ = set(config)
        for i in range(12):
            for j in range(i + 1, 12):
                if J[i, j] == 0:
                    continue
                if i in occ and j not in occ:
                    new = tuple(sorted((occ - {i}) | {j}))
                    if new in INDEX:
                        m = INDEX[new]
                        H[k, m] += J[i, j]
                        H[m, k] += J[i, j]
    return H

def evolve_and_store(Js, t_points, psi0):
    psi = psi0.copy()
    Us = []
    dts = np.diff(t_points)
    for k, dt in enumerate(dts):
        H = build_hamiltonian(Js[k])
        U = expm(-1j * H * dt)
        psi = U @ psi
        psi /= np.linalg.norm(psi)
        Us.append(U)
    return psi, Us

def exact_echo(psi, Us):
    for U in reversed(Us):
        psi = U.conj().T @ psi
        psi /= np.linalg.norm(psi)
    return psi

def fidelity(a, b):
    return float(np.abs(np.vdot(a, b)) ** 2)

# Improved second-order Magnus quadrature
def magnus_omega1_omega2(Js, t_points):
    """Trapezoidal-style sampling for Ω1 and a better nested integral for Ω2."""
    dts = np.diff(t_points)
    n = len(dts)
    intH = np.zeros((DIM, DIM), dtype=complex)
    Hs = [build_hamiltonian(J) for J in Js]
    for k in range(n):
        intH += Hs[k] * dts[k]
    Omega1 = -1j * intH

    # Ω2 ≈ -1/2 ∫_0^T dt1 ∫_0^{t1} dt2 [H(t1), H(t2)]
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    # Sample pairs with proper time weights
    for i in range(n):
        for j in range(i):
            # midpoint times
            comm = Hs[i] @ Hs[j] - Hs[j] @ Hs[i]
            weight = dts[i] * dts[j]
            Omega2 += -0.5 * weight * comm
    return Omega1, Omega2, intH

# ============================================================================
# Experiments
# ============================================================================

def experiment_geometry():
    print("=== Continuum Geometry Validation ===")
    pos = MESH0.copy()
    # Forward A
    traj, posA = integrate_shell(pos, "A", duration=1.2, n_steps=40, depth=1.0)
    # Reverse A
    _, pos_back = integrate_shell(posA, "A", duration=1.2, n_steps=40, depth=-1.0)
    rev_err = np.max(np.abs(pos_back - MESH0))
    # Sequential AB vs BA
    _, posAB = integrate_shell(posA, "B", 1.0, n_steps=30, depth=1.0)
    _, posB = integrate_shell(MESH0.copy(), "B", 1.0, n_steps=30, depth=1.0)
    _, posBA = integrate_shell(posB, "A", 1.0, n_steps=30, depth=1.0)
    comm = np.max(np.abs(posAB - posBA))
    diag0 = shell_diagnostics(MESH0)
    diagA = shell_diagnostics(posA)
    diagAB = shell_diagnostics(posAB)
    results = {
        "n_mesh": N_MESH,
        "reversibility_error": float(rev_err),
        "geometric_commutator_inf": float(comm),
        "diag_initial": diag0,
        "diag_after_A": diagA,
        "diag_after_AB": diagAB,
    }
    print(f"  Reversibility: {rev_err:.2e}")
    print(f"  Commutator:    {comm:.2e}")
    print(f"  Nonlocal amb after A: {diagA['min_nonlocal_amb']:.4f}")
    with open(os.path.join(OUTDIR, "geometry_validation.json"), "w") as f:
        json.dump(results, f, indent=2)
    # Save a sample trajectory slice for figure
    np.save(os.path.join(OUTDIR, "shell_after_A.npy"), posA)
    return results

def experiment_magnus():
    print("=== Magnus with Corrected Ω2 ===")
    duration = 4.0
    n_steps = 24
    pos = MESH0.copy()
    t = np.linspace(0, 1, n_steps)
    rates = 1.4 * np.exp(-((t - 0.5) / 0.22) ** 2)
    Js = []
    t_points = [0.0]
    tt = 0.0
    dt = duration / n_steps
    for k in range(n_steps):
        _, pos = integrate_shell(pos, "A", dt, n_steps=1, depth=1.0, rate=rates[k])
        Js.append(coupling_from_shell(pos))
        tt += dt
        t_points.append(tt)
    t_points = np.array(t_points)
    init = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init]] = 1.0
    psi_exact, Us = evolve_and_store(Js, t_points, psi0)
    Omega1, Omega2, intH = magnus_omega1_omega2(Js, t_points)
    psi1 = expm(Omega1) @ psi0
    psi1 /= np.linalg.norm(psi1)
    psi2 = expm(Omega1 + Omega2) @ psi0
    psi2 /= np.linalg.norm(psi2)
    H_e = build_hamiltonian(Js[2])
    H_l = build_hamiltonian(Js[-3])
    results = {
        "fid_Omega1": fidelity(psi_exact, psi1),
        "fid_Omega1_Omega2": fidelity(psi_exact, psi2),
        "commutator_norm": float(norm(H_e @ H_l - H_l @ H_e)),
        "Omega2_norm": float(norm(Omega2)),
        "note": "Ω2 uses pairwise time-weighted nested commutators (improved quadrature)",
    }
    print(f"  Fid Ω1:     {results['fid_Omega1']:.6f}")
    print(f"  Fid Ω1+Ω2:  {results['fid_Omega1_Omega2']:.6f}")
    with open(os.path.join(OUTDIR, "magnus_corrected.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_closed_loop():
    print("=== Closed Geometric Loop + Exact Echo ===")
    pos = MESH0.copy()
    segments = []
    # A forward, B forward, A reverse, B reverse
    for fold, sign, dur in [("A", 1.0, 1.0), ("B", 1.0, 1.0), ("A", -1.0, 1.0), ("B", -1.0, 1.0)]:
        traj, pos = integrate_shell(pos, fold, dur, n_steps=15, depth=sign)
        segments.append(traj[1:])
    geo_return = np.max(np.abs(pos - MESH0))
    # Build Js
    Js = []
    t_points = [0.0]
    t = 0.0
    dt = 1.0 / 15
    for seg in segments:
        for p in seg:
            Js.append(coupling_from_shell(p))
            t += dt
            t_points.append(t)
    t_points = np.array(t_points)
    init = tuple(sorted([0, 1, 2]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init]] = 1.0
    psi_cycle, Us = evolve_and_store(Js, t_points, psi0)
    psi_echo = exact_echo(psi_cycle.copy(), Us)
    # Ordinary forward on reverse schedule
    psi_rev, _ = evolve_and_store(Js[::-1], t_points, psi0)
    results = {
        "geo_return_error": float(geo_return),
        "fid_after_cycle": fidelity(psi_cycle, psi0),
        "fid_exact_echo": fidelity(psi_echo, psi0),
        "fid_reverse_path": fidelity(psi_rev, psi0),
    }
    print(f"  Geo return: {geo_return:.2e}")
    print(f"  Fid cycle:  {results['fid_after_cycle']:.6f}")
    print(f"  Fid echo:   {results['fid_exact_echo']:.6f}")
    with open(os.path.join(OUTDIR, "closed_loop.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_history_dependence():
    """Compare two paths that end at similar geometry but differ in history."""
    print("=== History Dependence ===")
    # Path 1: A then B
    pos = MESH0.copy()
    _, pos1 = integrate_shell(pos, "A", 1.0, 20, depth=0.8)
    _, pos1 = integrate_shell(pos1, "B", 1.0, 20, depth=0.8)
    # Path 2: B then A
    pos = MESH0.copy()
    _, pos2 = integrate_shell(pos, "B", 1.0, 20, depth=0.8)
    _, pos2 = integrate_shell(pos2, "A", 1.0, 20, depth=0.8)
    geo_diff = np.max(np.abs(pos1 - pos2))
    # Quantum evolution along each full path
    def evolve_path(folds):
        p = MESH0.copy()
        Js = []
        t_points = [0.0]
        t = 0.0
        for fold in folds:
            traj, p = integrate_shell(p, fold, 1.0, n_steps=12, depth=0.8)
            for pp in traj[1:]:
                Js.append(coupling_from_shell(pp))
                t += 1.0 / 12
                t_points.append(t)
        return Js, np.array(t_points), p
    Js1, tp1, _ = evolve_path(["A", "B"])
    Js2, tp2, _ = evolve_path(["B", "A"])
    init = tuple(sorted([1, 3, 5]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init]] = 1.0
    psi1, _ = evolve_and_store(Js1, tp1, psi0)
    psi2, _ = evolve_and_store(Js2, tp2, psi0)
    results = {
        "final_geometry_diff": float(geo_diff),
        "fid_between_paths": fidelity(psi1, psi2),
        "note": "Nonzero state difference despite similar endpoints indicates history dependence",
    }
    print(f"  Geo diff: {geo_diff:.2e}")
    print(f"  State fid between paths: {results['fid_between_paths']:.6f}")
    with open(os.path.join(OUTDIR, "history_dependence.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_sweep():
    print("=== Strong-coupling / long-duration sweep ===")
    records = []
    for ell in [0.4, 0.7, 1.0]:
        for depth in [1.0, 1.8]:
            for T in [3.0, 6.0, 10.0]:
                n_steps = 16
                pos = MESH0.copy()
                Js = []
                t_points = np.linspace(0, T, n_steps + 1)
                for k in range(n_steps):
                    _, pos = integrate_shell(pos, "A", T / n_steps, n_steps=1, depth=depth)
                    Js.append(coupling_from_shell(pos, ell=ell))
                init = tuple(sorted(range(N_EXC)))
                psi0 = np.zeros(DIM, dtype=complex)
                psi0[INDEX[init]] = 1.0
                psi_ex, _ = evolve_and_store(Js, t_points, psi0)
                intH = sum(build_hamiltonian(Js[k]) * (T / n_steps) for k in range(n_steps))
                psi1 = expm(-1j * intH) @ psi0
                psi1 /= np.linalg.norm(psi1)
                fid = fidelity(psi_ex, psi1)
                records.append({"ell": ell, "depth": depth, "T": T, "fid_Omega1": fid})
                print(f"  ell={ell} depth={depth} T={T:.0f}  Fid1={fid:.4f}")
    with open(os.path.join(OUTDIR, "sweep.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def mesh_refinement_check():
    print("=== Mesh Refinement ===")
    errors = []
    for nt, np_ in [(8, 16), (12, 24), (16, 32)]:
        mesh = generate_sphere_mesh(nt, np_)
        _, final = integrate_shell(mesh, "A", 1.0, n_steps=20, depth=1.0)
        _, back = integrate_shell(final, "A", 1.0, n_steps=20, depth=-1.0)
        err = np.max(np.abs(back - mesh))
        errors.append({"n_theta": nt, "n_phi": np_, "n_points": len(mesh), "rev_error": float(err)})
        print(f"  {len(mesh):4d} pts  rev_error={err:.2e}")
    with open(os.path.join(OUTDIR, "mesh_refinement.json"), "w") as f:
        json.dump(errors, f, indent=2)
    return errors

if __name__ == "__main__":
    print("Phase 8E-H: Continuum Shell")
    geo = experiment_geometry()
    mag = experiment_magnus()
    loop = experiment_closed_loop()
    hist = experiment_history_dependence()
    sweep = experiment_sweep()
    refine = mesh_refinement_check()
    summary = {
        "geometry": geo,
        "magnus": mag,
        "closed_loop": loop,
        "history": hist,
        "n_sweep": len(sweep),
        "refinement": refine,
    }
    with open(os.path.join(OUTDIR, "phase8e_h_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\nPhase 8E-H complete.")
