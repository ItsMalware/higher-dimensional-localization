#!/usr/bin/env python3
"""
Phase 8E-M: Visibility Controls and Strong-Localization History Test
Autonomous continuation.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

OUTDIR = "/workspace/artifacts/phase8e_m"
os.makedirs(OUTDIR, exist_ok=True)

def generate_sphere_mesh(n_theta=10, n_phi=20):
    theta = np.linspace(0.08, np.pi-0.08, n_theta)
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

def angular(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.array([[angular(MESH0[CONTROL[i],:3], MESH0[CONTROL[j],:3]) for j in range(12)] for i in range(12)])

def vector_field(x, centers, widths, depth, feedback=1.0):
    vel = np.zeros_like(x)
    for c,w in zip(centers, widths):
        r = np.linalg.norm(x[...,:3]-c, axis=-1)
        bump = np.exp(-(r/w)**2)
        vel[...,3] += depth * bump * 0.6
        vel[...,:3] += depth * feedback * bump[...,None] * 0.3 * (c - x[...,:3])
    return vel

def integrate(pos, centers, widths, duration, n_steps=12, depth=1.0, feedback=1.0):
    dt = duration/n_steps
    p = pos.copy()
    traj=[p.copy()]
    for _ in range(n_steps):
        v1 = vector_field(p, centers, widths, depth, feedback)
        v2 = vector_field(p+0.5*dt*v1, centers, widths, depth, feedback)
        p = p + dt*v2
        traj.append(p.copy())
    return traj, p

N_EXC=3
BASIS=list(combinations(range(12),N_EXC))
DIM=len(BASIS)
INDEX={c:i for i,c in enumerate(BASIS)}

def coupling(pos, ell=0.4):
    ctrl=pos[CONTROL]
    d=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
    J=np.exp(-d/ell)*np.exp(-D_INT/1.15)
    np.fill_diagonal(J,0)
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

def evolve(Js, dts, psi0):
    psi=psi0.copy()
    for J,dt in zip(Js,dts):
        U=expm(-1j*build_H(J)*dt)
        psi=U@psi; psi/=np.linalg.norm(psi)
    return psi

def fid(a,b): return float(np.abs(np.vdot(a,b))**2)

def visibility_controls():
    print("=== Visibility Radius & Multi-Observer Controls ===")
    centers=[np.array([0.,0.,1.]), np.array([0.,0.,-0.6])]
    _, pos = integrate(MESH0.copy(), centers, [1.05,0.95], 1.4, 12, depth=1.9)
    proj = pos[:,:3]
    tree = cKDTree(proj)
    observers = {
        "north": np.array([0.,0.,4.0]),
        "equator": np.array([4.0,0.,0.]),
        "south": np.array([0.,0.,-4.0])
    }
    radii = [0.05, 0.10, 0.15, 0.25]
    results = []
    for oname, obs in observers.items():
        for rad in radii:
            n_vis = 0
            for site in CONTROL:
                target = proj[site]
                direction = target - obs
                dist = np.linalg.norm(direction)
                if dist < 1e-6: continue
                direction /= dist
                samples = obs + direction[None,:]*np.linspace(0.05, dist*0.92, 25)[:,None]
                nearby = tree.query_ball_point(samples, r=rad)
                occluded = any(len(n)>1 for n in nearby)  # >1 to ignore self-ish
                if not occluded: n_vis += 1
            results.append({"observer":oname, "radius":rad, "n_visible":n_vis})
            print(f"  {oname:8s} r={rad:.2f}  visible={n_vis}/12")
    with open(os.path.join(OUTDIR,"visibility_controls.json"),"w") as f: json.dump(results,f,indent=2)
    return results

def strong_localization_history():
    print("=== History Dependence in Strong-Localization Regime ===")
    records=[]
    widths=[1.1,1.0]
    for depth in [1.5, 2.0, 2.5]:
        cA, cB = np.array([0.,0.,0.9]), np.array([0.4,0.,-0.7])
        # AB
        pos=MESH0.copy()
        _,pAB=integrate(pos,[cA], [widths[0]], 0.9, 10, depth)
        _,pAB=integrate(pAB,[cB], [widths[1]], 0.9, 10, depth)
        # BA
        pos=MESH0.copy()
        _,pBA=integrate(pos,[cB], [widths[1]], 0.9, 10, depth)
        _,pBA=integrate(pBA,[cA], [widths[0]], 0.9, 10, depth)
        geo=float(np.max(np.abs(pAB-pBA)))
        def collect(order_centers, order_w):
            p=MESH0.copy(); Js=[]; dts=[]
            for c,w in zip(order_centers, order_w):
                traj,p=integrate(p,[c],[w],0.9,8,depth)
                for pp in traj[1:]:
                    Js.append(coupling(pp)); dts.append(0.9/8)
            return Js,dts
        Js1,d1=collect([cA,cB], widths)
        Js2,d2=collect([cB,cA], widths[::-1])
        init=tuple(sorted([1,3,5]))
        psi0=np.zeros(DIM,dtype=complex); psi0[INDEX[init]]=1.
        psi1=evolve(Js1,d1,psi0)
        psi2=evolve(Js2,d2,psi0)
        records.append({"depth":depth, "geo_diff":geo, "fid_paths":fid(psi1,psi2)})
        print(f"  depth={depth:.1f}  geo={geo:.2e}  fid={records[-1]['fid_paths']:.5f}")
    with open(os.path.join(OUTDIR,"strong_history.json"),"w") as f: json.dump(records,f,indent=2)
    return records

def correlation_redistribution():
    print("=== Correlation Redistribution under Repeated Wide Folds ===")
    centers=[np.array([0.,0.,0.8]), np.array([0.5,0.2,-0.5])]
    pos=MESH0.copy()
    snapshots=[]
    init=tuple(sorted([0,2,4]))
    psi=np.zeros(DIM,dtype=complex); psi[INDEX[init]]=1.
    for stage in range(5):
        traj,pos=integrate(pos, centers, [1.1,1.0], 0.5, 6, depth=1.6)
        J=coupling(pos)
        # evolve a bit
        dts=[0.5/6]*6
        Js=[coupling(pp) for pp in traj[1:]]
        psi=evolve(Js, dts, psi)
        # mean MI proxy: average pairwise correlation strength via J for now + state fidelity to init
        mean_J=float(np.mean(J[np.triu_indices(12,1)]))
        snapshots.append({"stage":stage, "mean_J":mean_J, "fid_to_init":fid(psi, np.eye(1)[0] if False else psi*0+psi), "max_w":float(np.max(np.abs(pos[:,3])))})
        # fix fid
        psi0=np.zeros(DIM,dtype=complex); psi0[INDEX[init]]=1.
        snapshots[-1]["fid_to_init"]=fid(psi, psi0)
        print(f"  stage {stage}: mean_J={mean_J:.4f}  fid_init={snapshots[-1]['fid_to_init']:.4f}")
    with open(os.path.join(OUTDIR,"redistribution.json"),"w") as f: json.dump(snapshots,f,indent=2)
    return snapshots

if __name__=="__main__":
    print("Phase 8E-M")
    vis=visibility_controls()
    hist=strong_localization_history()
    red=correlation_redistribution()
    with open(os.path.join(OUTDIR,"phase8e_m_summary.json"),"w") as f:
        json.dump({"visibility":vis, "strong_history":hist, "redistribution":red}, f, indent=2)
    print("Done.")
