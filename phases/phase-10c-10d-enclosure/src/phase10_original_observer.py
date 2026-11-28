"""
Higher-Dimensional Localization Hypothesis — Phase 10 Original Observer Script
Preserved for reproducibility of the Phase 10 audit (image-plane raycast bias &
Grok vertex-rasterization falsification).
"""
import numpy as np
from typing import List, Tuple, Dict

def create_icosphere(subdivisions: int = 3) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    phi = (1.0 + np.sqrt(5.0)) / 2.0
    verts = np.array([
        [-1,  phi, 0], [ 1,  phi, 0], [-1, -phi, 0], [ 1, -phi, 0],
        [ 0, -1,  phi], [ 0,  1,  phi], [ 0, -1, -phi], [ 0,  1, -phi],
        [ phi, 0, -1], [ phi, 0,  1], [-phi, 0, -1], [-phi, 0,  1],
    ], dtype=np.float64)
    verts /= np.linalg.norm(verts, axis=1, keepdims=True)
    faces = np.array([
        [0,11,5], [0,5,1], [0,1,7], [0,7,10], [0,10,11],
        [1,5,9], [5,11,4], [11,10,2], [10,7,6], [7,1,8],
        [3,9,4], [3,4,2], [3,2,6], [3,6,8], [3,8,9],
        [4,9,5], [2,4,11], [6,2,10], [8,6,7], [9,8,1],
    ], dtype=np.int64)
    for _ in range(subdivisions):
        edge_cache = {}
        new_verts = list(verts)
        new_faces = []
        def midpoint(i, j):
            key = (min(i, j), max(i, j))
            if key not in edge_cache:
                mid = verts[i] + verts[j]
                mid /= np.linalg.norm(mid)
                edge_cache[key] = len(new_verts)
                new_verts.append(mid)
            return edge_cache[key]
        for a, b, c in faces:
            ab, bc, ca = midpoint(a, b), midpoint(b, c), midpoint(c, a)
            new_faces.extend([[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]])
        verts = np.array(new_verts, dtype=np.float64)
        faces = np.array(new_faces, dtype=np.int64)
    v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    areas_0 = 0.5 * np.linalg.norm(np.cross(v1 - v0, v2 - v0), axis=1)
    return verts, faces, areas_0

def orthonormal_basis(view_dir: np.ndarray):
    d = view_dir / np.linalg.norm(view_dir)
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(ref, d); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return u, v, d

def observe_vertex_raster_baseline(verts_3d: np.ndarray, view_dir: np.ndarray, grid_res: int = 64) -> float:
    """Reproduces Grok Phase-10 vertex-rasterization depth-buffer artifact with dynamic bounds."""
    u_vec, v_vec, d_vec = orthonormal_basis(view_dir)
    U, V, D = verts_3d @ u_vec, verts_3d @ v_vec, verts_3d @ d_vec
    iu = np.clip(((U - U.min()) / (U.ptp() + 1e-12) * (grid_res - 1)).astype(int), 0, grid_res - 1)
    iv = np.clip(((V - V.min()) / (V.ptp() + 1e-12) * (grid_res - 1)).astype(int), 0, grid_res - 1)
    zbuf = np.full((grid_res, grid_res), np.inf)
    vbuf = np.full((grid_res, grid_res), -1, dtype=int)
    for idx in range(len(verts_3d)):
        if D[idx] < zbuf[iu[idx], iv[idx]]:
            zbuf[iu[idx], iv[idx]] = D[idx]
            vbuf[iu[idx], iv[idx]] = idx
    return float(len(np.unique(vbuf[vbuf >= 0])) / len(verts_3d))
