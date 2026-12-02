#!/usr/bin/env python3
"""
Phase 15 Synchronized Executable Suite — 8D Chiral Throat Router:
  1. Compact-Support C^infty Deployment & Orbital Stirring on Sub=3 (1,280) and Sub=4 (5,120) S^2 Meshes
  2. 9-Qubit Reference-Bit Tracker Across 3 Stationary Shell-B Ports via SO(8) Plane Selection
  3. Crowded-4D, Static-Relay (w=0), and 3D-Projected Shadow Controls + Period Resonance Sweep
"""
import numpy as np
from itertools import combinations
from scipy.linalg import expm

def c_inf_step(s):
    out = np.zeros_like(s, dtype=np.float64)
    mid = (s > 0.0) & (s < 1.0)
    sm = s[mid]
    e_s, e_1ms = np.exp(-1.0 / sm), np.exp(-1.0 / (1.0 - sm))
    out[mid] = e_s / (e_s + e_1ms)
    out[s >= 1.0] = 1.0
    return out

def face_plane(pA, pB, pC):
    c = (pA + pB + pC) / 3.0
    u1 = pA - c; u1 /= np.linalg.norm(u1)
    v_tmp = pB - c
    u2 = v_tmp - np.dot(v_tmp, u1) * u1; u2 /= np.linalg.norm(u2)
    return c, u1, u2

def make_sector(n_sites, n_exc):
    basis = list(combinations(range(n_sites), n_exc))
    idx_map = {cfg: k for k, cfg in enumerate(basis)}
    dim = len(basis); off_diag, diag_zz = {}, {}
    for p in range(n_sites):
        for q in range(p+1, n_sites):
            rows, cols = [], []; zz = np.zeros(dim)
            for k, cfg in enumerate(basis):
                in_p, in_q = (p in cfg), (q in cfg)
                zz[k] = 0.5 if (in_p == in_q) else -0.5
                if in_p and not in_q:
                    rows.append(k); cols.append(idx_map[tuple(sorted((set(cfg)-{p})|{q}))])
            off_diag[(p, q)] = (np.array(rows, dtype=int), np.array(cols, dtype=int))
            diag_zz[(p, q)] = zz
    return basis, idx_map, dim, off_diag, diag_zz

def build_H_sector(J_mat, sec):
    basis, idx_map, dim, off_diag, diag_zz = sec
    H = np.zeros((dim, dim), dtype=np.complex128); diag_t = np.zeros(dim)
    for (p, q), (r, c) in off_diag.items():
        J = J_mat[p, q]
        if J == 0.0: continue
        H[r, c] += 2.0 * J; H[c, r] += 2.0 * J; diag_t += J * diag_zz[(p, q)]
    np.fill_diagonal(H, diag_t)
    return H

if __name__ == "__main__":
    b = 0.32
    ports = np.zeros((4, 8))
    ports[0, 0] = b; ports[1, 4] = b; ports[2, 5] = b; ports[3, 6] = b
    d_p = np.linalg.norm(ports[:,None,:] - ports[None,:,:], axis=2)
    print("Verified 8D Regular Tetrahedron Port Pairwise Distances:\n", np.round(d_p, 5))
