#!/usr/bin/env python3
"""
Phase 8E-N: Long Recursive Chains and Multipartite Diagnostics
Autonomous continuation from 8E-M.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

OUTDIR = "/workspace/artifacts/phase8e_n"
os.makedirs(OUTDIR, exist_ok=True)

def generate_sphere_mesh(n_theta=9, n_phi=18):
    theta = np.linspace(0.1, np.pi-0.1, n_theta)
    phi = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    pts3 = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], -1).reshape(-1,3)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    pts4 = np.zeros((len(pts3),4)); pts4[:,:3] = pts3
    return pts4

MESH0 = generate_sphere_mesh()

def get_control():
    phi=(1+np.sqrt(5))/2
    ico=[]
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            ico += [[0,i,j*phi],[i,j*phi,0],[j*phi,0,i]]
    ico=np.array(ico); ico/=np.linalg.norm(ico[0])
    _,idx=cKDTree(MESH0[:,:3]).query(ico,k=1)
    return np.unique(idx)[:12]

CONTROL = get_control()
def ang(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.array([[ang(MESH0[CONTROL[i],:3], MESH0[CONTROL[j],:3]) for j in range(12)] for i in range(12)])

def vfield(x, centers, widths, depth):
    vel = np.zeros_like(x)
    for c,w in zip(centers, widths):
        r = np.linalg.norm(x[...,:3]-c, axis=-1)
        b = np.exp(-(r/w)**2)
        vel[...,3] += depth * b * 0.55
        vel[...,:3] += depth * b[...,None] * 0.28 * (c - x[...,:3])
    return vel

def integrate(pos, centers, widths, dur, n=8, depth=1.0):
    dt=dur/n; p=pos.copy(); traj=[p.copy()]
    for _ in range(n):
        v1=vfield(p,centers,widths,depth)
        v2=vfield(p+0.5*dt*v1,centers,widths,depth)
        p=p+dt*v2; traj.append(p.copy())
    return traj, p

N_EXC=3
BASIS=list(combinations(range(12),N_EXC)); DIM=len(BASIS)
INDEX={c:i for i,c in enumerate(BASIS)}

def coupling(pos, ell=0.38):
    ctrl=pos[CONTROL]
    d=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
    J=np.exp(-d/ell)*np.exp(-D_INT/1.1)
    np.fill_diagonal(J,0); return J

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
                        m=INDEX[new]; H[k,m]+=J[i,j]; H[m,k]+=J[i,j]
    return H

def evolve_step(psi, J, dt):
    U=expm(-1j*build_H(J)*dt)
    psi=U@psi; return psi/np.linalg.norm(psi)

def fid(a,b): return float(np.abs(np.vdot(a,b))**2)

def von_neumann(rho):
    ev=np.linalg.eigvalsh(rho); ev=ev[ev>1e-12]
    return float(-np.sum(ev*np.log2(ev)))

def reduced_pair(psi, i, j):
    groups={}
    for k,cfg in enumerate(BASIS):
        a=psi[k]
        if abs(a)<1e-14: continue
        occ=set(cfg)
        loc=(2 if i in occ else 0)|(1 if j in occ else 0)
        rest=tuple(sorted(occ-{i,j}))
        if rest not in groups: groups[rest]=np.zeros(4,dtype=complex)
        groups[rest][loc]+=a
    rho=np.zeros((4,4),dtype=complex)
    for amps in groups.values(): rho+=np.outer(amps,amps.conj())
    return rho

def mi_pair(psi,i,j):
    rho=reduced_pair(psi,i,j)
    # marginals
    ri=np.array([[rho[0,0]+rho[1,1], rho[0,2]+rho[1,3]],[rho[2,0]+rho[3,1], rho[2,2]+rho[3,3]]])
    rj=np.array([[rho[0,0]+rho[2,2], rho[0,1]+rho[2,3]],[rho[1,0]+rho[3,2], rho[1,1]+rho[3,3]]])
    return von_neumann(ri)+von_neumann(rj)-von_neumann(rho)

def long_chain_and_multipartite():
    print("=== Long Wide-Field Chain + Multipartite ===")
    centers=[np.array([0.,0.,0.85]), np.array([0.45,0.15,-0.55]), np.array([-0.3,0.4,0.2])]
    widths=[1.15,1.05,0.95]
    pos=MESH0.copy()
    init=tuple(sorted([0,1,2]))
    psi=np.zeros(DIM,dtype=complex); psi[INDEX[init]]=1.0
    psi0=psi.copy()
    history=[]
    for stage in range(8):
        traj,pos=integrate(pos, centers, widths, 0.45, 6, depth=1.7)
        for pp in traj[1:]:
            psi=evolve_step(psi, coupling(pp), 0.45/6)
        # diagnostics
        ctrl=pos[CONTROL]
        damb=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
        far=D_INT>1.7
        min_far=float(np.min(damb[far])) if np.any(far) else np.nan
        # selected MIs and one tripartite proxy (I(0:1:2) ≈ I(0:1)+I(0:2)-I(0:12) rough)
        mi01=mi_pair(psi,0,1)
        mi02=mi_pair(psi,0,2)
        mi12=mi_pair(psi,1,2)
        # simple tripartite mutual information approximation via inclusion
        # I(A:B:C) = I(A:B)+I(A:C)-I(A:BC) ; compute I(0:12) roughly
        history.append({
            "stage": stage,
            "min_nonlocal": min_far,
            "max_w": float(np.max(np.abs(pos[:,3]))),
            "fid_to_init": fid(psi, psi0),
            "MI_01": mi01,
            "MI_02": mi02,
            "MI_12": mi12,
            "mean_pairwise_MI": float(np.mean([mi_pair(psi,i,j) for i in range(6) for j in range(i+1,6)]))
        })
        print(f"  stage {stage}: min_far={min_far:.3f}  fid={history[-1]['fid_to_init']:.4f}  <MI>={history[-1]['mean_pairwise_MI']:.4f}")
    with open(os.path.join(OUTDIR,"long_chain.json"),"w") as f: json.dump(history,f,indent=2)
    return history

def history_residual_growth():
    print("=== History Residual Growth at High Depth ===")
    records=[]
    cA,cB=np.array([0.,0.,0.9]), np.array([0.5,0.,-0.6])
    for depth in [2.0, 2.8, 3.5]:
        # AB vs BA
        def path(order):
            p=MESH0.copy()
            for c in order:
                _,p=integrate(p,[c],[1.1],0.8,8,depth)
            return p
        pAB=path([cA,cB]); pBA=path([cB,cA])
        geo=float(np.max(np.abs(pAB-pBA)))
        # quantum difference
        def qpath(order):
            p=MESH0.copy(); psi=np.zeros(DIM,dtype=complex)
            init=tuple(sorted([2,4,6])); psi[INDEX[init]]=1.
            for c in order:
                traj,p=integrate(p,[c],[1.1],0.8,6,depth)
                for pp in traj[1:]:
                    psi=evolve_step(psi, coupling(pp), 0.8/6)
            return psi
        psiAB=qpath([cA,cB]); psiBA=qpath([cB,cA])
        records.append({"depth":depth, "geo_diff":geo, "fid_paths":fid(psiAB,psiBA)})
        print(f"  depth={depth:.1f}  geo={geo:.3f}  fid={records[-1]['fid_paths']:.5f}")
    with open(os.path.join(OUTDIR,"residual_growth.json"),"w") as f: json.dump(records,f,indent=2)
    return records

if __name__=="__main__":
    print("Phase 8E-N")
    chain=long_chain_and_multipartite()
    res=history_residual_growth()
    with open(os.path.join(OUTDIR,"phase8e_n_summary.json"),"w") as f:
        json.dump({"chain_final_fid": chain[-1]["fid_to_init"], "chain_final_min_far": chain[-1]["min_nonlocal"],
                   "residual": res}, f, indent=2)
    print("Complete.")
