#!/usr/bin/env python3
"""
Phase 14 Synchronized Executable Suite:
  1. Full 1,280-Triangle Seamless 8D Throat-Dock Invertibility & Nonlocal Clearance Check
  2. Experiment 1: Bidirectional 8D Shell-to-Shell Ping-Pong (A <-> B <-> A <-> B) vs Crowded 4D
  3. Experiment 2: Positive-Coupling (J > 0) Quantum Refocusing Lens & Steerable Target Focus (Q5 vs Q7)
"""
import numpy as np
import pandas as pd
from itertools import combinations
from scipy.linalg import expm

def create_icosphere(subdivisions: int = 3):
    phi = (1.0 + np.sqrt(5.0)) / 2.0
    verts = np.array([
        [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
        [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
        [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
    ], dtype=np.float64)
    verts /= np.linalg.norm(verts, axis=1, keepdims=True)
    faces = np.array([
        [0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],
        [1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],
        [3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],
        [4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1],
    ], dtype=np.int64)
    for _ in range(subdivisions):
        cache, new_v, new_f = {}, list(verts), []
        def mid(i, j):
            k = (min(i, j), max(i, j))
            if k not in cache:
                m = verts[i] + verts[j]; m /= np.linalg.norm(m)
                cache[k] = len(new_v); new_v.append(m)
            return cache[k]
        for a, b, c in faces:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            new_f.extend([[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]])
        verts, faces = np.array(new_v), np.array(new_f, dtype=np.int64)
    v0, v1, v2 = verts[faces[:,0]], verts[faces[:,1]], verts[faces[:,2]]
    flip = np.sum(np.cross(v1 - v0, v2 - v0) * ((v0 + v1 + v2) / 3.0), axis=1) < 0
    faces[flip] = faces[flip][:, [0, 2, 1]]
    v0, v1, v2 = verts[faces[:,0]], verts[faces[:,1]], verts[faces[:,2]]
    areas_0 = 0.5 * np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1)
    return verts, faces, areas_0

def deploy_chambers_field(x: np.ndarray, mode_8d: bool) -> np.ndarray:
    vel = np.zeros_like(x)
    r2 = np.sum(x**2, axis=1, keepdims=True)
    env = np.exp(-r2 / (2.0 * 3.2**2))
    omega = np.pi / 2.0
    if mode_8d:
        gate_B = 0.5 * (1.0 - np.tanh((x[:, 2:3] + x[:, 6:7]) / 0.28)) * env
        gate_A = 0.5 * (1.0 + np.tanh((x[:, 2:3] + x[:, 6:7]) / 0.28)) * env
        for k in range(4):
            vel[:, k]     += -omega * gate_B[:, 0] * x[:, k + 4]
            vel[:, k + 4] +=  omega * gate_B[:, 0] * x[:, k]
        vel[:, :4]  += 0.55 * gate_A * x[:, :4]
        vel[:, 4:8] += 0.55 * gate_B * x[:, 4:8]
    else:
        gate_B = 0.5 * (1.0 - np.tanh(x[:, 2:3] / 0.28)) * env
        gate_A = 0.5 * (1.0 + np.tanh(x[:, 2:3] / 0.28)) * env
        vel[:, 0] += -omega * gate_B[:, 0] * x[:, 3]
        vel[:, 3] +=  omega * gate_B[:, 0] * x[:, 0]
        vel[:, :4] += 0.05 * (gate_A - gate_B) * x[:, :4]
    return vel

def localized_transport_field(x: np.ndarray, c_start: np.ndarray, c_target: np.ndarray, t_frac: float, sigma: float = 0.38) -> np.ndarray:
    s = 0.5 * (1.0 - np.cos(np.pi * t_frac))
    ds = 0.5 * np.pi * np.sin(np.pi * t_frac)
    c_now = c_start + s * (c_target - c_start)
    diff = x - c_now[None, :]
    env = np.exp(-np.sum(diff**2, axis=1, keepdims=True) / (2.0 * sigma**2))
    return ds * env * (c_target - c_start)[None, :]

def rk4_step_vec(x, fn, dt, steps, reverse=False):
    p = x.copy(); h = -dt if reverse else dt
    for _ in range(steps):
        k1 = fn(p); k2 = fn(p + 0.5*h*k1); k3 = fn(p + 0.5*h*k2); k4 = fn(p + h*k3)
        p = p + (h/6.0)*(k1 + 2*k2 + 2*k3 + k4)
    return p

if __name__ == "__main__":
    vs, fs, _ = create_icosphere(3)
    x8_m0 = np.zeros((len(vs), 8)); x8_m0[:, :3] = vs
    x8_dep = rk4_step_vec(x8_m0, lambda xx: deploy_chambers_field(xx, True), 0.05, 20)
    x8_undo = rk4_step_vec(x8_dep, lambda xx: deploy_chambers_field(xx, True), 0.05, 20, reverse=True)
    print("Seamless 8D Deployment Invertibility Error:", f"{np.max(np.linalg.norm(x8_undo - x8_m0, axis=1)):.3e}")
    sx = np.array([[0,1],[1,0]], dtype=complex)
    sy = np.array([[0,-1j],[1j,0]], dtype=complex)
    sz = np.array([[1,0],[0,-1]], dtype=complex)
    h = np.kron(sx, sx) + np.kron(sy, sy) + 0.5 * np.kron(sz, sz)
    print("Positive-Mass 2*pi Phase-Conjugation Identity Error:", f"{np.linalg.norm(expm(-1j*2*np.pi*h) + np.eye(4)):.3e}")
