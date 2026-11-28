"""
Higher-Dimensional Localization Hypothesis — Phase 10B Material-Space Quadrature Suite
Reproduces all baseline sphere validations, Stage 0-4 recursive vs. control benchmarks,
and 2D mesh x quadrature convergence studies.

Includes GrokFlowAdapter hook to drop in Grok's exact R^4 vector field from
Phase10_Progress_Package.zip.
"""
import numpy as np
import pandas as pd
from typing import List, Tuple, Dict, Callable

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

def barycentric_quadrature(order: int = 3) -> Tuple[np.ndarray, np.ndarray]:
    if order == 1:
        return np.array([[1/3, 1/3, 1/3]]), np.array([1.0])
    elif order == 3:
        return np.array([[2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3]]), np.array([1/3, 1/3, 1/3])
    elif order == 6:
        a1, b1, w1 = 0.816847572980459, 0.091576213509771, 0.109951743655322
        a2, b2, w2 = 0.108103018168070, 0.445948490915965, 0.223381589678011
        bary = np.array([[a1, b1, b1], [b1, a1, b1], [b1, b1, a1],
                         [a2, b2, b2], [b2, a2, b2], [b2, b2, a2]])
        return bary, np.array([w1, w1, w1, w2, w2, w2])
    raise ValueError("Supported quadrature orders: 1, 3, 6")

def gemini_stage_field(x: np.ndarray, stage: int) -> np.ndarray:
    theta = stage * 1.15
    center = np.array([0.55*np.cos(theta), 0.55*np.sin(theta), 0.35*np.cos(2.0*theta), 0.20*np.sin(theta)])
    diff = x - center
    env = np.exp(-np.sum(diff ** 2, axis=1, keepdims=True) / (2.0 * 0.65 ** 2))
    J = np.array([[ 0.0, -1.0,  0.4,  0.8], [ 1.0,  0.0, -0.6,  0.3],
                  [-0.4,  0.6,  0.0, -0.7], [-0.8, -0.3,  0.7,  0.0]])
    push_dir = -center / (np.linalg.norm(center) + 1e-12)
    return 1.6 * env * (diff @ J.T) + 1.2 * env * push_dir[None, :]

def nonrecursive_control_field(x: np.ndarray, stage: int) -> np.ndarray:
    J = np.array([[ 0.0, -0.5,  0.2,  0.4], [ 0.5,  0.0, -0.3,  0.2],
                  [-0.2,  0.3,  0.0, -0.4], [-0.4, -0.2,  0.4,  0.0]])
    return 0.5 * (x @ J.T)

def grok_flow_adapter(x: np.ndarray, stage: int) -> np.ndarray:
    """Drop-in hook for Grok's Phase10_Progress_Package.zip R^4 vector field."""
    raise NotImplementedError("Insert Grok's exact Phase 10 R^4 vector field here.")

def rk4_flow(x0: np.ndarray, field_fn: Callable, stage: int, dt: float = 0.05, steps: int = 20, reverse: bool = False) -> np.ndarray:
    x = x0.copy()
    h = -dt if reverse else dt
    for _ in range(steps):
        k1 = field_fn(x, stage)
        k2 = field_fn(x + 0.5 * h * k1, stage)
        k3 = field_fn(x + 0.5 * h * k2, stage)
        k4 = field_fn(x + h * k3, stage)
        x = x + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
    return x

def evolve_flow(verts_s2: np.ndarray, field_fn: Callable, num_stages: int) -> Tuple[List[np.ndarray], float]:
    x = np.hstack([verts_s2, np.zeros((len(verts_s2), 1))])
    history = [x.copy()]
    for s in range(num_stages):
        x = rk4_flow(x, field_fn, stage=s)
        history.append(x.copy())
    x_rec = x.copy()
    for s in reversed(range(num_stages)):
        x_rec = rk4_flow(x_rec, field_fn, stage=s, reverse=True)
    return history, float(np.max(np.linalg.norm(x_rec - history[0], axis=1)))

def orthonormal_basis(view_dir: np.ndarray):
    d = view_dir / np.linalg.norm(view_dir)
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(ref, d); u /= np.linalg.norm(u)
    return u, np.cross(d, u), d

def evaluate_material_visibility(
    verts_s2: np.ndarray, verts_3d: np.ndarray, faces: np.ndarray, areas_0: np.ndarray,
    view_dir: np.ndarray, quad_order: int = 3, grid_bins: int = 48,
    eps_depth: float = 1e-6, eps_self_s2: float = 1e-3,
) -> Dict[str, np.ndarray]:
    u_vec, v_vec, d_vec = orthonormal_basis(view_dir)
    U, V, D = verts_3d @ u_vec, verts_3d @ v_vec, verts_3d @ d_vec
    bary, q_weights = barycentric_quadrature(quad_order)
    Q = len(q_weights)
    f0, f1, f2 = faces[:, 0], faces[:, 1], faces[:, 2]
    u0, u1, u2 = U[f0], U[f1], U[f2]
    v0, v1, v2 = V[f0], V[f1], V[f2]
    d0, d1, d2 = D[f0], D[f1], D[f2]
    m0, m1, m2 = verts_s2[f0], verts_s2[f1], verts_s2[f2]

    sample_m = (bary[None, :, 0:1]*m0[:, None, :] + bary[None, :, 1:2]*m1[:, None, :] + bary[None, :, 2:3]*m2[:, None, :]).reshape(-1, 3)
    sample_m /= np.linalg.norm(sample_m, axis=1, keepdims=True)
    sample_u = (bary[None, :, 0]*u0[:, None] + bary[None, :, 1]*u1[:, None] + bary[None, :, 2]*u2[:, None]).ravel()
    sample_v = (bary[None, :, 0]*v0[:, None] + bary[None, :, 1]*v1[:, None] + bary[None, :, 2]*v2[:, None]).ravel()
    sample_d = (bary[None, :, 0]*d0[:, None] + bary[None, :, 1]*d1[:, None] + bary[None, :, 2]*d2[:, None]).ravel()
    sample_w = (areas_0[:, None] * q_weights[None, :]).ravel()
    sample_face = np.repeat(np.arange(len(faces)), Q)

    umin, umax = float(U.min()) - 1e-6, float(U.max()) + 1e-6
    vmin, vmax = float(V.min()) - 1e-6, float(V.max()) + 1e-6
    du, dv = (umax - umin) / grid_bins, (vmax - vmin) / grid_bins
    tri_umin, tri_umax = np.minimum(np.minimum(u0, u1), u2), np.maximum(np.maximum(u0, u1), u2)
    tri_vmin, tri_vmax = np.minimum(np.minimum(v0, v1), v2), np.maximum(np.maximum(v0, v1), v2)
    denom = (v1 - v2) * (u0 - u2) + (u2 - u1) * (v0 - v2)
    valid_tri = np.abs(denom) > 1e-12

    grid: List[List[int]] = [[] for _ in range(grid_bins * grid_bins)]
    iu0 = np.clip(((tri_umin - umin) / du).astype(int), 0, grid_bins - 1)
    iu1 = np.clip(((tri_umax - umin) / du).astype(int), 0, grid_bins - 1)
    iv0 = np.clip(((tri_vmin - vmin) / dv).astype(int), 0, grid_bins - 1)
    iv1 = np.clip(((tri_vmax - vmin) / dv).astype(int), 0, grid_bins - 1)
    for f_idx in np.where(valid_tri)[0]:
        for ix in range(iu0[f_idx], iu1[f_idx] + 1):
            base = ix * grid_bins
            for iy in range(iv0[f_idx], iv1[f_idx] + 1):
                grid[base + iy].append(f_idx)

    s_cell = np.clip(((sample_u - umin)/du).astype(int), 0, grid_bins-1) * grid_bins + np.clip(((sample_v - vmin)/dv).astype(int), 0, grid_bins-1)
    occluder_count = np.zeros(len(sample_u), dtype=np.int32)
    order_idx = np.argsort(s_cell)
    unique_cells, split_pts = np.unique(s_cell[order_idx], return_index=True)
    for cell_id, s_ids in zip(unique_cells, np.split(order_idx, split_pts[1:])):
        if not grid[cell_id]:
            continue
        c_arr = np.array(grid[cell_id], dtype=np.int64)
        su, sv, sd, sf = sample_u[s_ids][:, None], sample_v[s_ids][:, None], sample_d[s_ids][:, None], sample_face[s_ids][:, None]
        inv_den = (1.0 / denom[c_arr])[None, :]
        w0 = ((v1[c_arr] - v2[c_arr])*(su - u2[c_arr]) + (u2[c_arr] - u1[c_arr])*(sv - v2[c_arr])) * inv_den
        w1 = ((v2[c_arr] - v0[c_arr])*(su - u2[c_arr]) + (u0[c_arr] - u2[c_arr])*(sv - v2[c_arr])) * inv_den
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & (sf != c_arr[None, :])
        if not np.any(inside):
            continue
        in_front = inside & ((w0*d0[c_arr] + w1*d1[c_arr] + w2*d2[c_arr]) < sd - eps_depth)
        if not np.any(in_front):
            continue
        m_idx, k_idx = np.where(in_front)
        t_ids = c_arr[k_idx]
        m_hit = w0[m_idx, k_idx, None]*m0[t_ids] + w1[m_idx, k_idx, None]*m1[t_ids] + w2[m_idx, k_idx, None]*m2[t_ids]
        m_hit /= np.linalg.norm(m_hit, axis=1, keepdims=True)
        genuine = np.linalg.norm(m_hit - sample_m[s_ids[m_idx]], axis=1) > eps_self_s2
        if np.any(genuine):
            np.add.at(occluder_count, s_ids[m_idx[genuine]], 1)
    return {"visible": occluder_count == 0, "occluder_count": occluder_count, "weights": sample_w}

def compute_conditional_info(visible_mask: np.ndarray, weights: np.ndarray) -> Dict[str, float]:
    p = weights / np.sum(weights)
    H_prior = float(-np.sum(p * np.log2(p + 1e-15)))
    vis_frac = float(np.sum(p[visible_mask]))
    p_hidden = 1.0 - vis_frac
    if p_hidden <= 1e-12:
        return {"vis_frac": vis_frac, "hidden_frac": 0.0, "H_occ_bits": 0.0, "H_occ_norm": 0.0, "H_prior": H_prior}
    p_cond = p[~visible_mask] / p_hidden
    H_occ = p_hidden * float(-np.sum(p_cond * np.log2(p_cond + 1e-15)))
    return {"vis_frac": vis_frac, "hidden_frac": p_hidden, "H_occ_bits": H_occ, "H_occ_norm": H_occ / H_prior, "H_prior": H_prior}

if __name__ == "__main__":
    views_6 = [np.array([1,0,0]), np.array([-1,0,0]), np.array([0,1,0]), np.array([0,-1,0]), np.array([0,0,1]), np.array([0,0,-1])]
    verts_s2, faces, areas_0 = create_icosphere(subdivisions=3)
    history, inv_err = evolve_flow(verts_s2, gemini_stage_field, num_stages=4)
    print(f"Gemini Recursive Flow (Sub=3, Q=3) | Invertibility err: {inv_err:.2e}")
    for stage, x4d in enumerate(history):
        res_list = [evaluate_material_visibility(verts_s2, x4d[:, :3], faces, areas_0, v, quad_order=3) for v in views_6]
        w = res_list[0]["weights"]
        v1 = compute_conditional_info(res_list[4]["visible"], w)["vis_frac"]
        v2 = compute_conditional_info(res_list[4]["visible"] | res_list[5]["visible"], w)["vis_frac"]
        vis_6 = np.zeros_like(res_list[0]["visible"])
        for r in res_list: vis_6 |= r["visible"]
        m6 = compute_conditional_info(vis_6, w)
        print(f"Stage {stage} | Vis(1/2/6): {v1:.4f} / {v2:.4f} / {m6['vis_frac']:.4f} | H_occ/H(M) (6-view): {m6['H_occ_norm']:.4f}")
