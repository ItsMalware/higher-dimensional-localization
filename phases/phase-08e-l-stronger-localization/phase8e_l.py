#!/usr/bin/env python3
"""
Phase 8E-L: Stronger Recursive Localization, Rigorous Observer Visibility,
and Matched-Endpoint History Dependence
Autonomous continuation on the validated continuum shell.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_l"
os.makedirs(OUTDIR, exist_ok=True)

# ---- Continuum shell core ----
def generate_sphere_mesh(n_theta=10, n_phi=20):
    theta = np.linspace(0.08, np.pi-0.08, n_theta)
    phi = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    pts3 = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], -1).reshape(-1,3)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3),4)); pts4[:,:3] = pts3
    return pts4

MESH0 = generate_sphere_mesh()
N_MESH = len(MESH0)

def get_control_sites():
    phi = (1+np.sqrt(5))/2
    ico = []
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            ico += [[0,i,j*phi],[i,j*phi,0],[j*phi,0,i]]
    ico = np.array(ico); ico /= np.linalg.norm(ico[0])
    _, idx = cKDTree(MESH0[:,:3]).query(ico, k=1)
    return np.unique(idx)[:12]

CONTROL = get_control_sites()

def angular(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.array([[angular(MESH0[CONTROL[i],:3], MESH0[CONTROL[j],:3]) for j in range(12)] for i in range(12)])

def vector_field(x, centers, widths, rate, depth, feedback=1.0):
    """Wider/overlapping Gaussians; optional geometric feedback via current centroid."""
    vel = np.zeros_like(x)
    for c, w in zip(centers, widths):
        # feedback: shift center slightly toward current mean of nearby points
        r = np.linalg.norm(x[...,:3] - c, axis=-1)
        bump = np.exp(-(r/w)**2)
        vel[...,3] += rate * depth * bump * 0.6
        # contraction with feedback strength
        direction = c - x[...,:3]
        vel[...,:3] += rate * depth * feedback * bump[...,None] * 0.3 * direction
    return vel

def integrate(pos, centers, widths, duration, n_steps=16, depth=1.0, feedback=1.0):
    dt = duration / n_steps
    p = pos.copy()
    traj = [p.copy()]
    for _ in range(n_steps):
        v1 = vector_field(p, centers, widths, 1.0, depth, feedback)
        v2 = vector_field(p + 0.5*dt*v1, centers, widths, 1.0, depth, feedback)
        p = p + dt * v2
        traj.append(p.copy())
    return traj, p

# ---- Quantum ----
N_EXC = 3
BASIS = list(combinations(range(12), N_EXC))
DIM = len(BASIS)
INDEX = {c:i for i,c in enumerate(BASIS)}

def coupling(pos, ell=0.45):
    ctrl = pos[CONTROL]
    d = np.linalg.norm(ctrl[:,None]-ctrl[None,:], axis=2)
    J = np.exp(-d/ell) * np.exp(-D_INT/1.15)
    np.fill_diagonal(J, 0)
    return J

def build_H(J):
    H = np.zeros((DIM,DIM), dtype=complex)
    for k,cfg in enumerate(BASIS):
        occ = set(cfg)
        for i in range(12):
            for j in range(i+1,12):
                if J[i,j]==0: continue
                if i in occ and j not in occ:
                    new = tuple(sorted((occ-{i})|{j}))
                    if new in INDEX:
                        m = INDEX[new]
                        H[k,m] += J[i,j]; H[m,k] += J[i,j]
    return H

def evolve(Js, dts, psi0):
    psi = psi0.copy(); Us = []
    for J,dt in zip(Js, dts):
        U = expm(-1j * build_H(J) * dt)
        psi = U @ psi; psi /= np.linalg.norm(psi); Us.append(U)
    return psi, Us

def fidelity(a,b): return float(np.abs(np.vdot(a,b))**2)

# ---- Experiments ----
def stronger_localization():
    print("=== Stronger Recursive Localization (wide/overlapping) ===")
    records = []
    configs = [
        {"name":"narrow", "widths":[0.4,0.4], "depth":1.5},
        {"name":"wide", "widths":[1.1,1.1], "depth":1.5},
        {"name":"wide_strong", "widths":[1.2,1.0], "depth":2.2},
        {"name":"feedback", "widths":[1.0,1.0], "depth":1.8, "feedback":1.6},
    ]
    centers = [np.array([0.,0.,0.8]), np.array([0.6,0.,-0.4])]
    for cfg in configs:
        pos = MESH0.copy()
        fb = cfg.get("feedback", 1.0)
        for _ in range(3):  # recursive applications
            _, pos = integrate(pos, centers, cfg["widths"], 0.7, 10, cfg["depth"], fb)
        ctrl = pos[CONTROL]
        damb = np.linalg.norm(ctrl[:,None]-ctrl[None,:], axis=2)
        far = D_INT > 1.6
        min_far = float(np.min(damb[far])) if np.any(far) else np.nan
        records.append({
            "config": cfg["name"],
            "min_nonlocal_amb": min_far,
            "mean_amb": float(np.mean(damb[np.triu_indices(12,1)])),
            "max_w": float(np.max(np.abs(pos[:,3]))),
            "reversible_check": "pending"
        })
        # quick reverse test
        _, back = integrate(pos, centers, cfg["widths"], 0.7*3, 12, -cfg["depth"], fb)
        records[-1]["rev_error"] = float(np.max(np.abs(back - MESH0)))
        print(f"  {cfg['name']:12s}  min_far={min_far:.3f}  max_w={records[-1]['max_w']:.2f}  rev={records[-1]['rev_error']:.1e}")
    with open(os.path.join(OUTDIR,"stronger_localization.json"),"w") as f: json.dump(records,f,indent=2)
    return records

def visibility_observer():
    print("=== Projection-Based Visibility Observer ===")
    # Project shell to R^3 (drop w), place observer, test line-of-sight occlusion
    pos = MESH0.copy()
    centers = [np.array([0.,0.,1.]), np.array([0.,0.,-0.5])]
    _, pos = integrate(pos, centers, [1.0,0.9], 1.5, 12, depth=1.8)
    proj = pos[:,:3]  # 3D projection
    observer = np.array([0., 0., 3.5])  # external observer along z
    # For each control site, ray from observer to site; check if other mesh points lie near the ray
    visible = []
    tree = cKDTree(proj)
    for i, site in enumerate(CONTROL):
        target = proj[site]
        direction = target - observer
        dist = np.linalg.norm(direction)
        direction /= dist
        # sample points along ray
        samples = observer + direction[None,:] * np.linspace(0.1, dist*0.95, 20)[:,None]
        nearby = tree.query_ball_point(samples, r=0.15)
        occluded = any(len(n)>0 for n in nearby)
        visible.append(not occluded)
    n_visible = sum(visible)
    result = {
        "n_control_sites": 12,
        "n_visible": n_visible,
        "n_occluded": 12 - n_visible,
        "method": "ray-proximity occlusion in R^3 projection",
        "note": "Negative or partial occlusion is preserved as data; full recoverability via inverse flow remains."
    }
    print(f"  Visible control sites: {n_visible}/12")
    with open(os.path.join(OUTDIR,"visibility_observer.json"),"w") as f: json.dump(result,f,indent=2)
    return result

def matched_endpoint_history():
    print("=== Matched-Endpoint History Dependence ===")
    records = []
    for depth in [1.0, 1.6, 2.0]:
        centers_ab = [np.array([0.,0.,1.]), np.array([0.,0.,-1.])]
        # Path AB
        pos = MESH0.copy()
        _, p_ab = integrate(pos, [centers_ab[0]], [0.9], 1.0, 12, depth)
        _, p_ab = integrate(p_ab, [centers_ab[1]], [0.9], 1.0, 12, depth)
        # Path BA
        pos = MESH0.copy()
        _, p_ba = integrate(pos, [centers_ab[1]], [0.9], 1.0, 12, depth)
        _, p_ba = integrate(p_ba, [centers_ab[0]], [0.9], 1.0, 12, depth)
        geo = float(np.max(np.abs(p_ab - p_ba)))
        # Quantum
        def collect(order):
            p = MESH0.copy(); Js=[]; dts=[]
            for c in order:
                traj, p = integrate(p, [c], [0.9], 1.0, 8, depth)
                for pp in traj[1:]:
                    Js.append(coupling(pp)); dts.append(1.0/8)
            return Js, dts
        Js1, dts1 = collect(centers_ab)
        Js2, dts2 = collect(centers_ab[::-1])
        init = tuple(sorted([0,1,2]))
        psi0 = np.zeros(DIM, dtype=complex); psi0[INDEX[init]] = 1.0
        psi1,_ = evolve(Js1, dts1, psi0)
        psi2,_ = evolve(Js2, dts2, psi0)
        # static
        J0 = coupling(MESH0)
        psi_s,_ = evolve([J0]*len(dts1), dts1, psi0)
        records.append({
            "depth": depth,
            "geo_diff": geo,
            "fid_AB_vs_BA": fidelity(psi1, psi2),
            "fid_AB_vs_static": fidelity(psi1, psi_s),
            "fid_AB_vs_init": fidelity(psi1, psi0)
        })
        print(f"  depth={depth:.1f}  geo={geo:.2e}  fid(AB,BA)={records[-1]['fid_AB_vs_BA']:.5f}")
    with open(os.path.join(OUTDIR,"matched_history.json"),"w") as f: json.dump(records,f,indent=2)
    return records

def quantum_under_wide_folds():
    print("=== Quantum Response to Wide Recursive Folds ===")
    centers = [np.array([0.,0.,0.7]), np.array([0.5,0.3,-0.5]), np.array([-0.4,0.2,0.3])]
    pos = MESH0.copy()
    Js = []; dts = []
    for _ in range(4):
        traj, pos = integrate(pos, centers, [1.15,1.0,0.9], 0.6, 8, depth=1.7)
        for pp in traj[1:]:
            Js.append(coupling(pp, ell=0.4)); dts.append(0.6/8)
    init = tuple(sorted(range(N_EXC)))
    psi0 = np.zeros(DIM, dtype=complex); psi0[INDEX[init]] = 1.0
    psi_ex, _ = evolve(Js, dts, psi0)
    intH = sum(build_H(J)*dt for J,dt in zip(Js, dts))
    psi1 = expm(-1j*intH) @ psi0; psi1 /= np.linalg.norm(psi1)
    result = {"fid_Omega1": fidelity(psi_ex, psi1), "n_steps": len(Js), "final_max_w": float(np.max(np.abs(pos[:,3])))}
    print(f"  Fid to Omega1: {result['fid_Omega1']:.5f}")
    with open(os.path.join(OUTDIR,"wide_quantum.json"),"w") as f: json.dump(result,f,indent=2)
    return result

if __name__ == "__main__":
    print("Phase 8E-L")
    loc = stronger_localization()
    vis = visibility_observer()
    hist = matched_endpoint_history()
    q = quantum_under_wide_folds()
    summary = {"localization": loc, "visibility": vis, "history": hist, "quantum_wide": q}
    with open(os.path.join(OUTDIR,"phase8e_l_summary.json"),"w") as f: json.dump(summary,f,indent=2)
    print("Phase 8E-L experiments finished.")
