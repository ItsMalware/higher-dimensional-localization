#!/usr/bin/env python3
"""
Phase 8E-J: Stronger Recursive Localization, Observer Accessibility,
History-Dependent Memory, and Area-Aware Comparison
Autonomous continuation from Phase 8E-I.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.spatial import cKDTree
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_j"
os.makedirs(OUTDIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Core geometry and quantum (identical to validated 8E-I baseline)
# ---------------------------------------------------------------------------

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
base = MESH0[CONTROL_IDX, :3]
for i in range(12):
    for j in range(i+1, 12):
        D_INT[i, j] = D_INT[j, i] = angular_dist(base[i], base[j])

def smooth_profile(r, width=0.75):
    return np.exp(-(r / width)**2)

def ambient_vector_field(x, fold_id, rate, depth=1.0, area_correction=False):
    """Baseline field. Optional simple tangential correction to reduce area drift."""
    centers = {"A": np.array([0., 0., 1.]), "B": np.array([0., 0., -1.]), "C": np.array([1., 0., 0.])}
    center = centers.get(fold_id, centers["A"])
    vel = np.zeros_like(x)
    r = np.linalg.norm(x[..., :3] - center, axis=-1)
    bump = smooth_profile(r)
    vel[..., 3] = rate * depth * bump * 0.55
    direction = center - x[..., :3]
    vel[..., :3] = rate * depth * bump[..., None] * 0.22 * direction
    if area_correction:
        # crude divergence-reducing tangential term (proportional to radial component)
        radial = x[..., :3]
        rad_norm = np.linalg.norm(radial, axis=-1, keepdims=True) + 1e-12
        # subtract a fraction of the radial velocity to limit expansion
        vel[..., :3] -= 0.15 * rate * depth * bump[..., None] * (radial / rad_norm)
    return vel

def integrate_shell(pos, fold_id, duration, n_steps=25, depth=1.0, rate=1.0, area_correction=False):
    dt = duration / n_steps
    traj = [pos.copy()]
    p = pos.copy()
    for _ in range(n_steps):
        v1 = ambient_vector_field(p, fold_id, rate, depth, area_correction)
        v2 = ambient_vector_field(p + 0.5*dt*v1, fold_id, rate, depth, area_correction)
        p = p + dt * v2
        traj.append(p.copy())
    return traj, p

def build_triangles(n_theta, n_phi):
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
    v1, v2 = p1 - p0, p2 - p0
    cross_sq = np.dot(v1, v1)*np.dot(v2, v2) - np.dot(v1, v2)**2
    return 0.5 * np.sqrt(max(cross_sq, 0.0))

def total_surface_area(pos):
    return sum(triangle_area_4d(pos[f[0]], pos[f[1]], pos[f[2]]) for f in FACES)

# Quantum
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

def mean_mi(psi):
    # cheap proxy: average pairwise mutual info on a few pairs
    from collections import defaultdict
    def mi(i, j):
        groups = defaultdict(lambda: np.zeros(4, dtype=complex))
        for k, config in enumerate(BASIS):
            amp = psi[k]
            if abs(amp) < 1e-14: continue
            occ = set(config)
            local = (2 if i in occ else 0) | (1 if j in occ else 0)
            rest = tuple(sorted(occ - {i, j}))
            groups[rest][local] += amp
        rho = sum(np.outer(a, a.conj()) for a in groups.values())
        def S(r):
            ev = np.linalg.eigvalsh(r)
            ev = ev[ev > 1e-12]
            return -np.sum(ev * np.log2(ev + 1e-16))
        rho_i = np.array([[rho[0,0]+rho[1,1], rho[0,2]+rho[1,3]],
                          [rho[2,0]+rho[3,1], rho[2,2]+rho[3,3]]])
        rho_j = np.array([[rho[0,0]+rho[2,2], rho[0,1]+rho[2,3]],
                          [rho[1,0]+rho[3,2], rho[1,1]+rho[3,3]]])
        return S(rho_i) + S(rho_j) - S(rho)
    pairs = [(0,1), (2,3), (4,5), (0,6), (1,7)]
    return float(np.mean([mi(i, j) for i, j in pairs]))

# ---------------------------------------------------------------------------
# New experiments
# ---------------------------------------------------------------------------

def experiment_area_aware_comparison():
    print("=== Area-aware vs baseline field ===")
    results = {}
    for name, corr in [("baseline", False), ("area_corrected", True)]:
        _, pos = integrate_shell(MESH0.copy(), "A", 1.0, 30, depth=1.2, area_correction=corr)
        area0 = total_surface_area(MESH0)
        area = total_surface_area(pos)
        # reversibility
        _, back = integrate_shell(pos, "A", 1.0, 30, depth=-1.2, area_correction=corr)
        rev = np.max(np.abs(back - MESH0))
        results[name] = {
            "relative_area_change": float((area - area0) / area0),
            "reversibility_error": float(rev),
            "max_w": float(np.max(np.abs(pos[:, 3]))),
        }
        print(f"  {name}: Δarea={results[name]['relative_area_change']:.4e}  rev={rev:.2e}")
    with open(os.path.join(OUTDIR, "area_aware_comparison.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results

def experiment_strong_recursive():
    print("=== Stronger recursive localization ===")
    records = []
    pos = MESH0.copy()
    sequence = [("A", 1.5), ("B", 1.5), ("A", 1.2), ("C", 1.8), ("B", 1.0)]
    for step, (fold, depth) in enumerate(sequence):
        area_before = total_surface_area(pos)
        _, pos = integrate_shell(pos, fold, 1.2, 20, depth=depth)
        area_after = total_surface_area(pos)
        ctrl = pos[CONTROL_IDX]
        d_amb = np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)
        # nonlocal: pairs with large intrinsic distance
        far = D_INT > 1.8
        min_far = float(np.min(d_amb[far])) if np.any(far) else np.nan
        records.append({
            "step": step, "fold": fold, "depth": depth,
            "area_rel_change": float((area_after - area_before) / area_before),
            "mean_amb": float(np.mean(d_amb[np.triu_indices(12, 1)])),
            "min_far_amb": min_far,
            "max_w": float(np.max(np.abs(pos[:, 3]))),
        })
        print(f"  step {step} {fold} d={depth}: min_far_amb={min_far:.3f}  max_w={records[-1]['max_w']:.3f}")
    with open(os.path.join(OUTDIR, "strong_recursive.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_observer_accessibility():
    """Restricted observer: sites whose ambient distance to a reference exceeds threshold
    are considered inaccessible. Measure fraction of control material that becomes inaccessible.
    """
    print("=== Observer accessibility ===")
    records = []
    pos = MESH0.copy()
    thresholds = [1.2, 1.5, 1.8]
    for depth in [0.5, 1.0, 1.5, 2.0]:
        _, pos_f = integrate_shell(pos, "A", 1.0, 20, depth=depth)
        ctrl = pos_f[CONTROL_IDX]
        d = np.linalg.norm(ctrl[:, None] - ctrl[None, :], axis=2)
        for thr in thresholds:
            # fraction of pairs that are "inaccessible" (d_amb > thr while d_int large)
            inaccessible = np.sum((d > thr) & (D_INT > 1.0)) / 2  # upper triangle count
            total_far = np.sum(D_INT > 1.0) / 2
            frac = float(inaccessible / total_far) if total_far > 0 else 0.0
            records.append({"depth": depth, "threshold": thr, "frac_inaccessible_far_pairs": frac})
        print(f"  depth={depth:.1f}  frac@1.5={records[-2]['frac_inaccessible_far_pairs']:.3f}")
    with open(os.path.join(OUTDIR, "observer_accessibility.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_history_sweep():
    """Amplitude-matched history dependence: AB vs BA at increasing depth,
    plus cycle-minus-static residual.
    """
    print("=== History-dependence sweep ===")
    records = []
    for depth in [0.6, 1.0, 1.4, 1.8]:
        # AB path
        def run_path(folds, depth):
            p = MESH0.copy()
            Js, tp = [], [0.0]
            t = 0.0
            for fold in folds:
                traj, p = integrate_shell(p, fold, 1.0, 12, depth=depth)
                for pp in traj[1:]:
                    Js.append(coupling_from_shell(pp))
                    t += 1.0/12
                    tp.append(t)
            return Js, np.array(tp), p
        Js_ab, tp_ab, pos_ab = run_path(["A", "B"], depth)
        Js_ba, tp_ba, pos_ba = run_path(["B", "A"], depth)
        geo_diff = float(np.max(np.abs(pos_ab - pos_ba)))
        init = tuple(sorted([1, 3, 5]))
        psi0 = np.zeros(DIM, dtype=complex)
        psi0[INDEX[init]] = 1.0
        psi_ab, _ = evolve_and_store(Js_ab, tp_ab, psi0)
        psi_ba, _ = evolve_and_store(Js_ba, tp_ba, psi0)
        # static
        Jstat = coupling_from_shell(MESH0)
        n = len(tp_ab) - 1
        psi_stat, _ = evolve_and_store([Jstat]*n, tp_ab, psi0)
        records.append({
            "depth": depth,
            "geo_diff_AB_BA": geo_diff,
            "fid_AB_vs_BA": fidelity(psi_ab, psi_ba),
            "fid_AB_vs_static": fidelity(psi_ab, psi_stat),
            "mean_mi_AB": mean_mi(psi_ab),
        })
        print(f"  depth={depth:.1f}  geo={geo_diff:.2e}  fid(AB,BA)={records[-1]['fid_AB_vs_BA']:.5f}")
    with open(os.path.join(OUTDIR, "history_sweep.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def experiment_memory_vs_strength():
    """Closed-loop residual versus fold strength (true inverse return)."""
    print("=== Memory vs strength ===")
    records = []
    for depth in [0.5, 1.0, 1.5, 2.0]:
        pos = MESH0.copy()
        segments = []
        for fold, sgn in [("A", depth), ("B", depth), ("B", -depth), ("A", -depth)]:
            traj, pos = integrate_shell(pos, fold[0] if isinstance(fold, str) else fold, 1.0, 15, depth=sgn)
            segments.append(traj[1:])
        geo_err = float(np.max(np.abs(pos - MESH0)))
        Js, tp = [], [0.0]
        t = 0.0
        for seg in segments:
            for p in seg:
                Js.append(coupling_from_shell(p))
                t += 1.0/15
                tp.append(t)
        tp = np.array(tp)
        init = tuple(sorted([0, 2, 4]))
        psi0 = np.zeros(DIM, dtype=complex)
        psi0[INDEX[init]] = 1.0
        psi_c, Us = evolve_and_store(Js, tp, psi0)
        psi_e = exact_echo(psi_c.copy(), Us)
        Jstat = coupling_from_shell(MESH0)
        psi_s, _ = evolve_and_store([Jstat]*(len(tp)-1), tp, psi0)
        records.append({
            "depth": depth,
            "geo_return": geo_err,
            "fid_cycle": fidelity(psi_c, psi0),
            "fid_echo": fidelity(psi_e, psi0),
            "fid_static": fidelity(psi_s, psi0),
            "cycle_minus_static": fidelity(psi_c, psi0) - fidelity(psi_s, psi0),
        })
        print(f"  depth={depth:.1f}  fid_cycle={records[-1]['fid_cycle']:.4f}  Δ(static)={records[-1]['cycle_minus_static']:.4f}")
    with open(os.path.join(OUTDIR, "memory_vs_strength.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

if __name__ == "__main__":
    print("Phase 8E-J autonomous continuation")
    print(f"Mesh {N_MESH} points")
    area_cmp = experiment_area_aware_comparison()
    strong = experiment_strong_recursive()
    access = experiment_observer_accessibility()
    hist = experiment_history_sweep()
    mem = experiment_memory_vs_strength()
    summary = {
        "area_comparison": area_cmp,
        "strong_recursive_steps": len(strong),
        "accessibility_records": len(access),
        "history_sweep": hist,
        "memory_vs_strength": mem,
    }
    with open(os.path.join(OUTDIR, "phase8e_j_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\nPhase 8E-J complete.")
