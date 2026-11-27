#!/usr/bin/env python3
"""
Phase 10: Observer Reconstruction, Recursive Information Accessibility
& Emergent Geometric Structure
Builds on the validated continuum shell.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

OUTDIR = "/workspace/artifacts/phase10"
os.makedirs(OUTDIR, exist_ok=True)

# ---- Shell ----
def generate_sphere_mesh(n_theta=10, n_phi=20):
    theta = np.linspace(0.07, np.pi-0.07, n_theta)
    phi = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    pts3 = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], -1).reshape(-1,3)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3),4)); pts4[:,:3] = pts3
    labels = np.arange(len(pts3))  # persistent material labels
    return pts4, labels

MESH0, LABELS = generate_sphere_mesh()
N = len(MESH0)

def get_control():
    phi = (1+np.sqrt(5))/2
    ico = []
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            ico += [[0,i,j*phi],[i,j*phi,0],[j*phi,0,i]]
    ico = np.array(ico); ico /= np.linalg.norm(ico[0])
    _, idx = cKDTree(MESH0[:,:3]).query(ico, k=1)
    return np.unique(idx)[:12]

CONTROL = get_control()
def ang(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.array([[ang(MESH0[CONTROL[i],:3], MESH0[CONTROL[j],:3]) for j in range(12)] for i in range(12)])

def vfield(x, centers, widths, depth):
    vel = np.zeros_like(x)
    for c, w in zip(centers, widths):
        r = np.linalg.norm(x[...,:3] - c, axis=-1)
        b = np.exp(-(r/w)**2)
        vel[...,3] += depth * b * 0.55
        vel[...,:3] += depth * b[...,None] * 0.25 * (c - x[...,:3])
    return vel

def integrate(pos, centers, widths, dur, n=10, depth=1.0):
    dt = dur/n; p = pos.copy(); traj = [p.copy()]
    for _ in range(n):
        v1 = vfield(p, centers, widths, depth)
        v2 = vfield(p + 0.5*dt*v1, centers, widths, depth)
        p = p + dt*v2
        traj.append(p.copy())
    return traj, p

# ---- Observer: orthographic projection + depth buffer ----
def observe(pos, view_axis=2, resolution=32):
    """
    Orthographic projection onto the plane perpendicular to view_axis.
    Depth buffer keeps the front-most material label per pixel.
    Returns set of visible material labels and a simple depth map.
    """
    # Project coordinates
    axes = [i for i in range(3) if i != view_axis]
    proj = pos[:, axes]
    depth = pos[:, view_axis]
    # Bin into grid
    pmin, pmax = proj.min(0)-0.1, proj.max(0)+0.1
    bins = ((proj - pmin) / (pmax - pmin) * (resolution-1)).astype(int)
    bins = np.clip(bins, 0, resolution-1)
    visible = {}
    for i in range(len(pos)):
        key = (bins[i,0], bins[i,1])
        d = depth[i]
        if key not in visible or d > visible[key][0]:  # larger depth = closer for +axis view
            visible[key] = (d, LABELS[i])
    visible_labels = {v[1] for v in visible.values()}
    return visible_labels, len(visible)

def reconstruction_error(visible_labels, true_labels=None):
    if true_labels is None:
        true_labels = set(LABELS)
    recovered = len(visible_labels & true_labels)
    return 1.0 - recovered / len(true_labels)

# ---- Quantum ----
N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {c:i for i,c in enumerate(BASIS)}

def coupling(pos, ell=0.42):
    ctrl = pos[CONTROL]
    d = np.linalg.norm(ctrl[:,None] - ctrl[None,:], axis=2)
    J = np.exp(-d/ell) * np.exp(-D_INT / 1.12)
    np.fill_diagonal(J, 0)
    return J

def build_H(J):
    H = np.zeros((DIM, DIM), dtype=complex)
    for k, cfg in enumerate(BASIS):
        occ = set(cfg)
        for i in range(12):
            for j in range(i+1, 12):
                if J[i,j] == 0: continue
                if i in occ and j not in occ:
                    new = tuple(sorted((occ - {i}) | {j}))
                    if new in INDEX:
                        m = INDEX[new]
                        H[k,m] += J[i,j]; H[m,k] += J[i,j]
    return H

def evolve(psi, J, dt):
    U = expm(-1j * build_H(J) * dt)
    psi = U @ psi
    return psi / np.linalg.norm(psi)

def von_neumann(rho):
    ev = np.linalg.eigvalsh(rho)
    ev = ev[ev > 1e-12]
    return float(-np.sum(ev * np.log2(ev)))

def reduced_pair(psi, i, j):
    groups = {}
    for k, cfg in enumerate(BASIS):
        a = psi[k]
        if abs(a) < 1e-14: continue
        occ = set(cfg)
        loc = (2 if i in occ else 0) | (1 if j in occ else 0)
        rest = tuple(sorted(occ - {i,j}))
        if rest not in groups: groups[rest] = np.zeros(4, dtype=complex)
        groups[rest][loc] += a
    rho = np.zeros((4,4), dtype=complex)
    for amps in groups.values():
        rho += np.outer(amps, amps.conj())
    return rho

def mi(psi, i, j):
    rho = reduced_pair(psi, i, j)
    ri = np.array([[rho[0,0]+rho[1,1], rho[0,2]+rho[1,3]],
                   [rho[2,0]+rho[3,1], rho[2,2]+rho[3,3]]])
    rj = np.array([[rho[0,0]+rho[2,2], rho[0,1]+rho[2,3]],
                   [rho[1,0]+rho[3,2], rho[1,1]+rho[3,3]]])
    return von_neumann(ri) + von_neumann(rj) - von_neumann(rho)

def all_mi(psi):
    M = np.zeros((12,12))
    for i in range(12):
        for j in range(i+1,12):
            M[i,j] = M[j,i] = mi(psi, i, j)
    return M

# ---- Experiments ----
def observer_reconstruction():
    print("=== Observer Reconstruction under Recursive Folding ===")
    centers = [np.array([0.,0.,0.8]), np.array([0.4,0.1,-0.5])]
    widths = [1.1, 1.0]
    pos = MESH0.copy()
    records = []
    for stage in range(6):
        _, pos = integrate(pos, centers, widths, 0.6, 8, depth=1.6)
        vis0, npix0 = observe(pos, view_axis=2, resolution=24)
        vis1, npix1 = observe(pos, view_axis=0, resolution=24)
        err0 = reconstruction_error(vis0)
        err1 = reconstruction_error(vis1)
        # union of two views
        err_union = reconstruction_error(vis0 | vis1)
        records.append({
            "stage": stage,
            "err_view_z": err0,
            "err_view_x": err1,
            "err_two_views": err_union,
            "n_visible_z": len(vis0),
            "n_pixels_z": npix0
        })
        print(f"  stage {stage}: err_z={err0:.3f}  err_x={err1:.3f}  err_union={err_union:.3f}")
    with open(os.path.join(OUTDIR, "reconstruction.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def full_mi_under_localization():
    print("=== Full Mutual-Information Matrix under Localization ===")
    centers = [np.array([0.,0.,0.85]), np.array([0.35,0.2,-0.55])]
    pos = MESH0.copy()
    init = tuple(sorted([0,1,2]))
    psi = np.zeros(DIM, dtype=complex); psi[INDEX[init]] = 1.0
    mi_history = []
    for stage in range(5):
        traj, pos = integrate(pos, centers, [1.05,1.0], 0.5, 6, depth=1.7)
        for pp in traj[1:]:
            psi = evolve(psi, coupling(pp), 0.5/6)
        M = all_mi(psi)
        mi_history.append({
            "stage": stage,
            "mean_MI": float(np.mean(M[np.triu_indices(12,1)])),
            "max_MI": float(np.max(M)),
            "MI_matrix": M.tolist()
        })
        print(f"  stage {stage}: <MI>={mi_history[-1]['mean_MI']:.4f}  max={mi_history[-1]['max_MI']:.4f}")
    with open(os.path.join(OUTDIR, "full_mi.json"), "w") as f:
        json.dump(mi_history, f, indent=2)
    return mi_history

def matched_history_complete():
    print("=== Matched-Endpoint History (complete state) ===")
    cA, cB = np.array([0.,0.,0.9]), np.array([0.5,0.,-0.65])
    records = []
    for depth in [1.2, 1.8, 2.4]:
        def run(order):
            p = MESH0.copy()
            psi = np.zeros(DIM, dtype=complex)
            psi[INDEX[tuple(sorted([1,3,5]))]] = 1.0
            for c in order:
                traj, p = integrate(p, [c], [1.05], 0.8, 6, depth)
                for pp in traj[1:]:
                    psi = evolve(psi, coupling(pp), 0.8/6)
            return p, psi
        pAB, psiAB = run([cA, cB])
        pBA, psiBA = run([cB, cA])
        geo = float(np.max(np.abs(pAB - pBA)))
        state_fid = float(np.abs(np.vdot(psiAB, psiBA))**2)
        records.append({"depth": depth, "geo_diff": geo, "state_fid": state_fid})
        print(f"  depth={depth:.1f}  geo={geo:.3f}  state_fid={state_fid:.5f}")
    with open(os.path.join(OUTDIR, "matched_history.json"), "w") as f:
        json.dump(records, f, indent=2)
    return records

def scaling_diagnostics():
    print("=== Scaling Diagnostics ===")
    centers = [np.array([0.,0.,0.8]), np.array([0.4,0.,-0.5])]
    pos = MESH0.copy()
    scales = []
    for stage in range(7):
        _, pos = integrate(pos, centers, [1.15,1.05], 0.4, 5, depth=1.5)
        ctrl = pos[CONTROL]
        damb = np.linalg.norm(ctrl[:,None]-ctrl[None,:], axis=2)
        far = D_INT > 1.6
        min_far = float(np.min(damb[far])) if np.any(far) else np.nan
        vis, _ = observe(pos, 2, 20)
        scales.append({"stage": stage, "min_nonlocal": min_far, "recon_err": reconstruction_error(vis)})
        print(f"  stage {stage}: min_far={min_far:.3f}  recon_err={scales[-1]['recon_err']:.3f}")
    with open(os.path.join(OUTDIR, "scaling.json"), "w") as f:
        json.dump(scales, f, indent=2)
    return scales

if __name__ == "__main__":
    print("Phase 10")
    rec = observer_reconstruction()
    mih = full_mi_under_localization()
    hist = matched_history_complete()
    sc = scaling_diagnostics()
    summary = {
        "final_recon_err_z": rec[-1]["err_view_z"],
        "final_mean_MI": mih[-1]["mean_MI"],
        "history": hist,
        "final_min_nonlocal": sc[-1]["min_nonlocal"]
    }
    with open(os.path.join(OUTDIR, "phase10_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("Phase 10 core experiments complete.")
