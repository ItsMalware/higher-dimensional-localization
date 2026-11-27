#!/usr/bin/env python3
"""
Phase 8E-I: Geometry Validation, True Closed Loops and Recursive Information
Builds on Phase 8E-H continuum shell. Priority corrections only.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_i"
os.makedirs(OUTDIR, exist_ok=True)

# ============================================================================
# Core geometry (preserved from 8E-H)
# ============================================================================

def generate_sphere_mesh(n_theta=12, n_phi=24):
    theta = np.linspace(0.05, np.pi - 0.05, n_theta)
    phi = np.linspace(0, 2 * np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    x = np.sin(th) * np.cos(ph)
    y = np.sin(th) * np.sin(ph)
    z = np.cos(th)
    pts3 = np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3), 4))
    pts4[:, :3] = pts3
    return pts4, n_theta, n_phi

MESH0, N_TH, N_PH = generate_sphere_mesh()
N_MESH = len(MESH0)

def icosahedron_vertices():
    phi = (1 + np.sqrt(5)) / 2
    verts = []
    for i in [-1., 1.]:
        for j in [-1., 1.]:
            verts.append([0, i, j*phi])
            verts.append([i, j*phi, 0])
            verts.append([j*phi, 0, i])
    v = np.array(verts)
    v /= np.linalg.norm(v[0])
    return v

ICO = icosahedron_vertices()
_, CONTROL_IDX = cKDTree(MESH0[:, :3]).query(ICO, k=1)
CONTROL_IDX = np.unique(CONTROL_IDX)[:12]

def angular_dist(a, b):
    return np.arccos(np.clip(np.dot(a, b), -1, 1))

D_INT = np.zeros((12, 12))
base_ctrl = MESH0[CONTROL_IDX, :3]
for i in range(12):
    for j in range(i+1, 12):
        D_INT[i, j] = D_INT[j, i] = angular_dist(base_ctrl[i], base_ctrl[j])

def smooth_profile(r, width=0.75):
    return np.exp(-(r / width)**2)

def ambient_vector_field(x, fold_id, rate, depth=1.0):
    centers = {"A": np.array([0., 0., 1.]), "B": np.array([0., 0., -1.]), "C": np.array([1., 0., 0.])}
    center = centers.get(fold_id, centers["A"])
    vel = np.zeros_like(x)
    r = np.linalg.norm(x[..., :3] - center, axis=-1)
    bump = smooth_profile(r)
    vel[..., 3] = rate * depth * bump * 0.55
    direction = center - x[..., :3]
    vel[..., :3] = rate * depth * bump[..., None] * 0.22 * direction
    return vel

def integrate_shell(pos, fold_id, duration, n_steps=30, depth=1.0, rate=1.0):
    dt = duration / n_steps
    traj = [pos.copy()]
    p = pos.copy()
    for _ in range(n_steps):
        v1 = ambient_vector_field(p, fold_id, rate, depth)
        v2 = ambient_vector_field(p + 0.5*dt*v1, fold_id, rate, depth)
        p = p + dt * v2
        traj.append(p.copy())
    return traj, p

# ============================================================================
# Induced surface area in R^4 (triangulated lat-lon mesh)
# ============================================================================

def build_triangles(n_theta, n_phi):
    """Faces for latitude-longitude grid (quads split into triangles)."""
    faces = []
    for i in range(n_theta - 1):
        for j in range(n_phi):
            j2 = (j + 1) % n_phi
            a = i * n_phi + j
            b = i * n_phi + j2
            c = (i + 1) * n_phi + j
            d = (i + 1) * n_phi + j2
            faces.append([a, b, c])
            faces.append([b, d, c])
    return np.array(faces)

FACES = build_triangles(N_TH, N_PH)

def triangle_area_4d(p0, p1, p2):
    """Area of triangle embedded in R^4 via cross-product magnitude in the plane."""
    v1 = p1 - p0
    v2 = p2 - p0
    # ||v1 × v2|| = sqrt( ||v1||^2 ||v2||^2 - (v1·v2)^2 )
    cross_sq = np.dot(v1, v1)*np.dot(v2, v2) - np.dot(v1, v2)**2
    return 0.5 * np.sqrt(max(cross_sq, 0.0))

def total_surface_area(pos):
    area = 0.0
    for f in FACES:
        area += triangle_area_4d(pos[f[0]], pos[f[1]], pos[f[2]])
    return area

def local_area_stats(pos):
    areas = np.array([triangle_area_4d(pos[f[0]], pos[f[1]], pos[f[2]]) for f in FACES])
    return float(np.mean(areas)), float(np.std(areas)), float(np.min(areas)), float(np.max(areas))

# ============================================================================
# Quantum (preserved)
# ============================================================================

N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {c: i for i, c in enumerate(BASIS)}
ELL, XI = 0.5, 1.2

def coupling_from_shell(pos, ell=ELL):
    ctrl = pos[CONTROL_IDX]
    d_amb = np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)
    J = np.zeros((12, 12))
    for i in range(12):
        for j in range(i+1, 12):
            g = np.exp(-D_INT[i, j] / XI)
            J[i, j] = J[j, i] = np.exp(-d_amb[i, j] / ell) * g
    return J

def build_hamiltonian(J):
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, config in enumerate(BASIS):
        occ = set(config)
        for i in range(12):
            for j in range(i+1, 12):
                if J[i, j] == 0: continue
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
    for k, dt in enumerate(np.diff(t_points)):
        U = expm(-1j * build_hamiltonian(Js[k]) * dt)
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
    return float(np.abs(np.vdot(a, b))**2)

def magnus_omega1_omega2(Js, t_points):
    dts = np.diff(t_points)
    n = len(dts)
    Hs = [build_hamiltonian(J) for J in Js]
    intH = sum(Hs[k] * dts[k] for k in range(n))
    Omega1 = -1j * intH
    Omega2 = np.zeros((DIM, DIM), dtype=complex)
    for i in range(n):
        for j in range(i):
            comm = Hs[i] @ Hs[j] - Hs[j] @ Hs[i]
            Omega2 += -0.5 * dts[i] * dts[j] * comm
    return Omega1, Omega2

# ============================================================================
# Priority experiments
# ============================================================================

def experiment_commutator_scaling():
    """Corrected AB vs BA with matched amplitude and duration; scale with strength."""
    print("=== Corrected Geometric Commutator (matched AB vs BA) ===")
    records = []
    for depth in [0.3, 0.6, 1.0, 1.5]:
        dur = 1.0
        n_steps = 25
        # AB
        _, posA = integrate_shell(MESH0.copy(), "A", dur, n_steps, depth=depth)
        _, posAB = integrate_shell(posA, "B", dur, n_steps, depth=depth)
        # BA
        _, posB = integrate_shell(MESH0.copy(), "B", dur, n_steps, depth=depth)
        _, posBA = integrate_shell(posB, "A", dur, n_steps, depth=depth)
        comm = np.max(np.abs(posAB - posBA))
        records.append({"depth": depth, "duration": dur, "commutator_inf": float(comm)})
        print(f"  depth={depth:.1f}  ||AB-BA||_∞ = {comm:.4e}")
    with open(os.path.join(OUTDIR, "commutator_scaling.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_true_closed_loop():
    """Genuine inverse-return: A B B^{-1} A^{-1}."""
    print("=== True Closed Loop ABB^{-1}A^{-1} ===")
    pos = MESH0.copy()
    segments = []
    schedule = [("A", 1.0), ("B", 1.0), ("B", -1.0), ("A", -1.0)]
    for fold, sgn in schedule:
        traj, pos = integrate_shell(pos, fold, duration=1.0, n_steps=20, depth=sgn)
        segments.append(traj[1:])
    geo_err = np.max(np.abs(pos - MESH0))
    # Quantum
    Js, t_points = [], [0.0]
    t, dt = 0.0, 1.0/20
    for seg in segments:
        for p in seg:
            Js.append(coupling_from_shell(p))
            t += dt
            t_points.append(t)
    t_points = np.array(t_points)
    init = tuple(sorted([0, 2, 4]))
    psi0 = np.zeros(DIM, dtype=complex)
    psi0[INDEX[init]] = 1.0
    psi_cycle, Us = evolve_and_store(Js, t_points, psi0)
    psi_echo = exact_echo(psi_cycle.copy(), Us)
    # Static geometry control (same total time)
    J_static = coupling_from_shell(MESH0)
    Js_static = [J_static] * (len(t_points)-1)
    psi_static, _ = evolve_and_store(Js_static, t_points, psi0)
    results = {
        "sequence": "ABB^{-1}A^{-1}",
        "geo_return_error": float(geo_err),
        "fid_after_cycle": fidelity(psi_cycle, psi0),
        "fid_exact_echo": fidelity(psi_echo, psi0),
        "fid_static_control": fidelity(psi_static, psi0),
    }
    print(f"  Geo return: {geo_err:.2e}")
    print(f"  Fid cycle:  {results['fid_after_cycle']:.6f}")
    print(f"  Fid echo:   {results['fid_exact_echo']:.6f}")
    print(f"  Fid static: {results['fid_static_control']:.6f}")
    with open(os.path.join(OUTDIR, "true_closed_loop.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_area():
    """Induced area in R^4; local/total changes; convergence."""
    print("=== Induced Surface Area (R^4) ===")
    area0 = total_surface_area(MESH0)
    mean0, std0, min0, max0 = local_area_stats(MESH0)
    _, posA = integrate_shell(MESH0.copy(), "A", 1.0, 30, depth=1.0)
    areaA = total_surface_area(posA)
    meanA, stdA, minA, maxA = local_area_stats(posA)
    # Convergence under refinement
    conv = []
    for nt, nph in [(8, 16), (12, 24), (16, 32)]:
        m, _, _ = generate_sphere_mesh(nt, nph)
        faces = build_triangles(nt, nph)
        def area(pos, faces=faces):
            return sum(triangle_area_4d(pos[f[0]], pos[f[1]], pos[f[2]]) for f in faces)
        a0 = area(m)
        _, pA = integrate_shell(m, "A", 1.0, 20, depth=1.0)
        aA = area(pA)
        conv.append({"n_points": len(m), "area0": float(a0), "area_after_A": float(aA),
                     "relative_change": float((aA - a0)/a0)})
        print(f"  {len(m):4d} pts  Δarea/area = {(aA-a0)/a0:.4e}")
    results = {
        "area_initial": float(area0),
        "area_after_A": float(areaA),
        "relative_change": float((areaA - area0)/area0),
        "local_initial": {"mean": mean0, "std": std0, "min": min0, "max": max0},
        "local_after_A": {"mean": meanA, "std": stdA, "min": minA, "max": maxA},
        "refinement": conv,
    }
    with open(os.path.join(OUTDIR, "area_diagnostics.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_magnus_refinement():
    """Timestep refinement; unitary vs single-state fidelity."""
    print("=== Magnus Timestep Refinement ===")
    records = []
    for n_steps in [10, 20, 40]:
        T = 4.0
        pos = MESH0.copy()
        Js = []
        t_points = np.linspace(0, T, n_steps+1)
        for k in range(n_steps):
            _, pos = integrate_shell(pos, "A", T/n_steps, n_steps=1, depth=1.0)
            Js.append(coupling_from_shell(pos))
        init = tuple(sorted(range(N_EXC)))
        psi0 = np.zeros(DIM, dtype=complex)
        psi0[INDEX[init]] = 1.0
        psi_ex, _ = evolve_and_store(Js, t_points, psi0)
        Omega1, Omega2 = magnus_omega1_omega2(Js, t_points)
        psi1 = expm(Omega1) @ psi0; psi1 /= np.linalg.norm(psi1)
        psi2 = expm(Omega1+Omega2) @ psi0; psi2 /= np.linalg.norm(psi2)
        # Operator-norm proxy: fidelity on a second orthogonal-ish state
        init2 = tuple(sorted([1, 2, 3]))
        psi0b = np.zeros(DIM, dtype=complex)
        psi0b[INDEX[init2]] = 1.0
        psi_ex_b, _ = evolve_and_store(Js, t_points, psi0b)
        psi1b = expm(Omega1) @ psi0b; psi1b /= np.linalg.norm(psi1b)
        records.append({
            "n_steps": n_steps,
            "fid_state1_Omega1": fidelity(psi_ex, psi1),
            "fid_state1_Omega2": fidelity(psi_ex, psi2),
            "fid_state2_Omega1": fidelity(psi_ex_b, psi1b),
        })
        print(f"  n={n_steps:2d}  Fid1={records[-1]['fid_state1_Omega1']:.6f}  Fid2={records[-1]['fid_state2_Omega1']:.6f}")
    with open(os.path.join(OUTDIR, "magnus_refinement.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_time_vs_deformation():
    """Separate physical time from geometric deformation strength."""
    print("=== Time vs Deformation Separation ===")
    records = []
    for T in [2.0, 5.0, 10.0]:
        for depth in [0.5, 1.0, 1.5]:
            n_steps = 20
            pos = MESH0.copy()
            Js = []
            t_points = np.linspace(0, T, n_steps+1)
            for k in range(n_steps):
                _, pos = integrate_shell(pos, "A", T/n_steps, 1, depth=depth)
                Js.append(coupling_from_shell(pos))
            init = tuple(sorted(range(N_EXC)))
            psi0 = np.zeros(DIM, dtype=complex)
            psi0[INDEX[init]] = 1.0
            psi_ex, _ = evolve_and_store(Js, t_points, psi0)
            intH = sum(build_hamiltonian(Js[k])*(T/n_steps) for k in range(n_steps))
            psi1 = expm(-1j*intH) @ psi0
            psi1 /= np.linalg.norm(psi1)
            records.append({"T": T, "depth": depth, "fid_Omega1": fidelity(psi_ex, psi1)})
            print(f"  T={T:.0f} depth={depth:.1f}  Fid1={records[-1]['fid_Omega1']:.4f}")
    with open(os.path.join(OUTDIR, "time_vs_deformation.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_recursive_folding():
    """Successive flows transforming previously folded geometry."""
    print("=== Recursive Folding Diagnostics ===")
    pos = MESH0.copy()
    history = []
    for step, (fold, depth) in enumerate([("A", 1.0), ("B", 0.8), ("A", 0.5), ("C", 1.0)]):
        area_before = total_surface_area(pos)
        traj, pos = integrate_shell(pos, fold, 1.0, 15, depth=depth)
        area_after = total_surface_area(pos)
        # Ambient proximity among control sites
        ctrl = pos[CONTROL_IDX]
        d_amb = np.linalg.norm(ctrl[:, None]-ctrl[None, :], axis=2)
        mean_amb = float(np.mean(d_amb[np.triu_indices(12, 1)]))
        # Quantum snapshot
        J = coupling_from_shell(pos)
        history.append({
            "step": step, "fold": fold, "depth": depth,
            "area_change": float(area_after - area_before),
            "mean_control_amb": mean_amb,
            "max_w": float(np.max(np.abs(pos[:, 3]))),
            "mean_J": float(np.mean(J[np.triu_indices(12, 1)])),
        })
        print(f"  step {step} ({fold}): Δarea={history[-1]['area_change']:.4e}  <d_amb>={mean_amb:.3f}")
    with open(os.path.join(OUTDIR, "recursive_folding.json"), "w") as f:
        json.dump(history, f, indent=2)
    return history

if __name__ == "__main__":
    print("Phase 8E-I")
    print(f"Mesh: {N_MESH} points, {len(FACES)} triangles")
    print(f"Initial area: {total_surface_area(MESH0):.6f}")
    comm = experiment_commutator_scaling()
    loop = experiment_true_closed_loop()
    area = experiment_area()
    mag = experiment_magnus_refinement()
    tvsd = experiment_time_vs_deformation()
    rec = experiment_recursive_folding()
    summary = {
        "commutator_scaling": comm,
        "true_closed_loop": loop,
        "area": {"relative_change": area["relative_change"]},
        "magnus_refinement": mag,
        "n_time_deform": len(tvsd),
        "n_recursive_steps": len(rec),
    }
    with open(os.path.join(OUTDIR, "phase8e_i_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\nPhase 8E-I complete.")
