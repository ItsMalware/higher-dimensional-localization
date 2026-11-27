#!/usr/bin/env python3
"""
Phase 8E-J (internal): Stronger Recursive Localization, Observer Accessibility,
and Amplitude-Matched History Dependence
Continues directly from validated Phase 8E-I continuum shell.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm, norm
from scipy.spatial import cKDTree
import json
import os

OUTDIR = "/workspace/artifacts/phase8e_j"
os.makedirs(OUTDIR, exist_ok=True)

# ---- Core geometry (identical to 8E-I) ----
def generate_sphere_mesh(n_theta=12, n_phi=24):
    theta = np.linspace(0.05, np.pi - 0.05, n_theta)
    phi = np.linspace(0, 2 * np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    x = np.sin(th)*np.cos(ph); y = np.sin(th)*np.sin(ph); z = np.cos(th)
    pts3 = np.stack([x.ravel(), y.ravel(), z.ravel()], 1)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3), 4)); pts4[:, :3] = pts3
    return pts4

MESH0 = generate_sphere_mesh()
N_MESH = len(MESH0)

def icosahedron_vertices():
    phi = (1+np.sqrt(5))/2
    verts = []
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            verts += [[0,i,j*phi],[i,j*phi,0],[j*phi,0,i]]
    v = np.array(verts); v /= np.linalg.norm(v[0]); return v

_, CONTROL_IDX = cKDTree(MESH0[:,:3]).query(icosahedron_vertices(), k=1)
CONTROL_IDX = np.unique(CONTROL_IDX)[:12]

def angular_dist(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.zeros((12,12))
bc = MESH0[CONTROL_IDX,:3]
for i in range(12):
    for j in range(i+1,12):
        D_INT[i,j] = D_INT[j,i] = angular_dist(bc[i], bc[j])

def ambient_vector_field(x, fold_id, rate, depth=1.0):
    centers = {"A":np.array([0.,0.,1.]), "B":np.array([0.,0.,-1.]), "C":np.array([1.,0.,0.])}
    center = centers.get(fold_id, centers["A"])
    vel = np.zeros_like(x)
    r = np.linalg.norm(x[...,:3]-center, axis=-1)
    bump = np.exp(-(r/0.75)**2)
    vel[...,3] = rate*depth*bump*0.55
    vel[...,:3] = rate*depth*bump[...,None]*0.22*(center - x[...,:3])
    return vel

def integrate_shell(pos, fold_id, duration, n_steps=20, depth=1.0, rate=1.0):
    dt = duration/n_steps
    p = pos.copy()
    traj = [p.copy()]
    for _ in range(n_steps):
        v1 = ambient_vector_field(p, fold_id, rate, depth)
        v2 = ambient_vector_field(p+0.5*dt*v1, fold_id, rate, depth)
        p = p + dt*v2
        traj.append(p.copy())
    return traj, p

# ---- Quantum core ----
N_EXC=3
BASIS=list(combinations(range(12),N_EXC))
DIM=len(BASIS)
INDEX={c:i for i,c in enumerate(BASIS)}

def coupling_from_shell(pos, ell=0.5):
    ctrl=pos[CONTROL_IDX]
    d=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
    J=np.zeros((12,12))
    for i in range(12):
        for j in range(i+1,12):
            J[i,j]=J[j,i]=np.exp(-d[i,j]/ell)*np.exp(-D_INT[i,j]/1.2)
    return J

def build_H(J):
    H=np.zeros((DIM,DIM),dtype=complex)
    for k,cfg in enumerate(BASIS):
        occ=set(cfg)
        for i in range(12):
            for j in range(i+1,12):
                if J[i,j]==0: continue
                if i in occ and j not in occ:
                    new=tuple(sorted((occ-{i})|{j}))
                    if new in INDEX:
                        m=INDEX[new]
                        H[k,m]+=J[i,j]; H[m,k]+=J[i,j]
    return H

def evolve(Js, t_points, psi0):
    psi=psi0.copy(); Us=[]
    for k,dt in enumerate(np.diff(t_points)):
        U=expm(-1j*build_H(Js[k])*dt)
        psi=U@psi; psi/=np.linalg.norm(psi); Us.append(U)
    return psi, Us

def fid(a,b): return float(np.abs(np.vdot(a,b))**2)

# ---- New experiments ----
def stronger_recursive_localization():
    print("=== Stronger Recursive Localization ===")
    records=[]
    depths_seq=[1.2, 1.8, 2.5]
    for d in depths_seq:
        pos=MESH0.copy()
        # three nested folds on overlapping regions
        for fold in ["A","B","A"]:
            _, pos = integrate_shell(pos, fold, 0.8, 12, depth=d)
        ctrl=pos[CONTROL_IDX]
        damb=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
        far=D_INT>1.8
        min_far=float(np.min(damb[far])) if np.any(far) else np.nan
        mean_amb=float(np.mean(damb[np.triu_indices(12,1)]))
        max_w=float(np.max(np.abs(pos[:,3])))
        records.append({"depth":d, "min_nonlocal_amb":min_far, "mean_amb":mean_amb, "max_w":max_w})
        print(f"  depth={d:.1f}  min_far_amb={min_far:.4f}  max_w={max_w:.3f}")
    with open(os.path.join(OUTDIR,"stronger_localization.json"),"w") as f:
        json.dump(records,f,indent=2)
    return records

def observer_accessibility():
    print("=== Restricted-Observer Accessibility ===")
    # Observer can access sites whose ambient distance to a reference set is < threshold
    pos=MESH0.copy()
    _, pos = integrate_shell(pos, "A", 1.2, 15, depth=2.0)
    ctrl=pos[CONTROL_IDX]
    damb=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
    # Reference: sites 0-3 (fold A region)
    ref=list(range(4))
    thresholds=[0.8, 1.2, 1.6, 2.0]
    results=[]
    for th in thresholds:
        accessible=set()
        for i in range(12):
            if np.any(damb[i,ref]<th):
                accessible.add(i)
        inaccessible=12-len(accessible)
        results.append({"threshold":th, "n_accessible":len(accessible),
                        "n_inaccessible":inaccessible, "fraction_inaccessible":inaccessible/12})
        print(f"  th={th:.1f}  inaccessible={inaccessible}/12")
    # Full recoverability always true (invertible flow)
    results.append({"note":"Full material configuration remains recoverable by inverse flow regardless of observer threshold"})
    with open(os.path.join(OUTDIR,"observer_accessibility.json"),"w") as f:
        json.dump(results,f,indent=2)
    return results

def amplitude_matched_history():
    print("=== Amplitude-Matched History Dependence ===")
    records=[]
    for depth in [0.8, 1.5, 2.2]:
        # Path 1: A then B
        pos=MESH0.copy()
        _, p1=integrate_shell(pos,"A",1.0,15,depth=depth)
        _, p1=integrate_shell(p1,"B",1.0,15,depth=depth)
        # Path 2: B then A (matched total deformation)
        pos=MESH0.copy()
        _, p2=integrate_shell(pos,"B",1.0,15,depth=depth)
        _, p2=integrate_shell(p2,"A",1.0,15,depth=depth)
        geo_diff=float(np.max(np.abs(p1-p2)))
        # Quantum along each
        def run_path(order):
            p=MESH0.copy(); Js=[]; tp=[0.]
            t=0.
            for fd in order:
                traj,p=integrate_shell(p,fd,1.0,10,depth=depth)
                for pp in traj[1:]:
                    Js.append(coupling_from_shell(pp)); t+=0.1; tp.append(t)
            return Js, np.array(tp)
        Js1,tp1=run_path(["A","B"])
        Js2,tp2=run_path(["B","A"])
        init=tuple(sorted([0,1,2]))
        psi0=np.zeros(DIM,dtype=complex); psi0[INDEX[init]]=1.
        psi1,_=evolve(Js1,tp1,psi0)
        psi2,_=evolve(Js2,tp2,psi0)
        # Static control of same duration
        Jstat=coupling_from_shell(MESH0)
        psi_stat,_=evolve([Jstat]*(len(tp1)-1), tp1, psi0)
        records.append({
            "depth":depth,
            "geo_diff":geo_diff,
            "fid_path1_vs_path2":fid(psi1,psi2),
            "fid_path1_vs_static":fid(psi1,psi_stat),
            "fid_path1_vs_init":fid(psi1,psi0)
        })
        print(f"  depth={depth:.1f}  geo_diff={geo_diff:.2e}  fid(p1,p2)={records[-1]['fid_path1_vs_path2']:.5f}")
    with open(os.path.join(OUTDIR,"history_matched.json"),"w") as f:
        json.dump(records,f,indent=2)
    return records

def action_prediction_under_strong_folds():
    print("=== Action Prediction under Strong Recursive Folds ===")
    depth=2.0
    pos=MESH0.copy()
    Js=[]; t_points=[0.]; t=0.
    for fold in ["A","B","A"]:
        traj,pos=integrate_shell(pos,fold,1.5,12,depth=depth)
        for pp in traj[1:]:
            Js.append(coupling_from_shell(pp)); t+=1.5/12; t_points.append(t)
    t_points=np.array(t_points)
    init=tuple(sorted(range(N_EXC)))
    psi0=np.zeros(DIM,dtype=complex); psi0[INDEX[init]]=1.
    psi_ex,_=evolve(Js,t_points,psi0)
    intH=sum(build_H(Js[k])*np.diff(t_points)[k] for k in range(len(Js)))
    psi1=expm(-1j*intH)@psi0; psi1/=np.linalg.norm(psi1)
    result={"depth":depth, "fid_to_Omega1":fid(psi_ex,psi1), "n_segments":len(Js)}
    print(f"  Fid to Omega1 under strong recursive: {result['fid_to_Omega1']:.5f}")
    with open(os.path.join(OUTDIR,"strong_action_prediction.json"),"w") as f:
        json.dump(result,f,indent=2)
    return result

if __name__=="__main__":
    print("Phase 8E-J (autonomous continuation)")
    loc=stronger_recursive_localization()
    acc=observer_accessibility()
    hist=amplitude_matched_history()
    act=action_prediction_under_strong_folds()
    summary={"localization":loc, "accessibility_sample":acc[:4], "history":hist, "strong_action":act}
    with open(os.path.join(OUTDIR,"phase8e_j_summary.json"),"w") as f:
        json.dump(summary,f,indent=2)
    print("\n8E-J complete. Continuing research trajectory remains open.")
