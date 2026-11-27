#!/usr/bin/env python3
"""
Phases 8E-O / 8E-P: Echo after long recursion + stronger-coupling history test
Final 8E stages before Phase 9 synthesis.
"""
import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

def generate_sphere_mesh(n_theta=8, n_phi=16):
    theta = np.linspace(0.12, np.pi-0.12, n_theta)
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
CONTROL=get_control()
def ang(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT=np.array([[ang(MESH0[CONTROL[i],:3],MESH0[CONTROL[j],:3]) for j in range(12)] for i in range(12)])

def vfield(x,centers,widths,depth):
    vel=np.zeros_like(x)
    for c,w in zip(centers,widths):
        r=np.linalg.norm(x[...,:3]-c,axis=-1)
        b=np.exp(-(r/w)**2)
        vel[...,3]+=depth*b*0.5
        vel[...,:3]+=depth*b[...,None]*0.25*(c-x[...,:3])
    return vel

def integrate(pos,centers,widths,dur,n=6,depth=1.0):
    dt=dur/n; p=pos.copy(); traj=[p.copy()]
    for _ in range(n):
        v1=vfield(p,centers,widths,depth)
        v2=vfield(p+0.5*dt*v1,centers,widths,depth)
        p+=dt*v2; traj.append(p.copy())
    return traj,p

N_EXC=3; BASIS=list(combinations(range(12),N_EXC)); DIM=len(BASIS)
INDEX={c:i for i,c in enumerate(BASIS)}

def coupling(pos,ell=0.35):
    ctrl=pos[CONTROL]
    d=np.linalg.norm(ctrl[:,None]-ctrl[None,:],axis=2)
    J=np.exp(-d/ell)*np.exp(-D_INT/1.05)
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

def evolve_and_store(Js,dts,psi0):
    psi=psi0.copy(); Us=[]
    for J,dt in zip(Js,dts):
        U=expm(-1j*build_H(J)*dt)
        psi=U@psi; psi/=np.linalg.norm(psi); Us.append(U)
    return psi,Us

def exact_echo(psi,Us):
    for U in reversed(Us):
        psi=U.conj().T@psi; psi/=np.linalg.norm(psi)
    return psi

def fid(a,b): return float(np.abs(np.vdot(a,b))**2)

def phase_8e_o():
    print("=== 8E-O: Echo after long recursion ===")
    out="/workspace/artifacts/phase8e_o"
    os.makedirs(out,exist_ok=True)
    centers=[np.array([0.,0.,0.8]),np.array([0.4,0.2,-0.5])]
    widths=[1.1,1.0]
    pos=MESH0.copy()
    init=tuple(sorted([0,1,2]))
    psi0=np.zeros(DIM,dtype=complex); psi0[INDEX[init]]=1.
    Js=[]; dts=[]
    for stage in range(6):
        traj,pos=integrate(pos,centers,widths,0.5,5,depth=1.8)
        for pp in traj[1:]:
            Js.append(coupling(pp)); dts.append(0.5/5)
    psi_final,Us=evolve_and_store(Js,dts,psi0)
    psi_echo=exact_echo(psi_final.copy(),Us)
    # geometric return attempt
    _,pos_back=integrate(pos,centers,widths,0.5*6,8,depth=-1.8)
    result={
        "fid_after_chain":fid(psi_final,psi0),
        "fid_exact_echo":fid(psi_echo,psi0),
        "geo_return_error":float(np.max(np.abs(pos_back-MESH0))),
        "final_max_w":float(np.max(np.abs(pos[:,3])))
    }
    print(f"  Fid after chain: {result['fid_after_chain']:.4f}")
    print(f"  Exact echo:      {result['fid_exact_echo']:.6f}")
    print(f"  Geo return err:  {result['geo_return_error']:.2e}")
    with open(os.path.join(out,"echo_long_chain.json"),"w") as f: json.dump(result,f,indent=2)
    return result

def phase_8e_p():
    print("=== 8E-P: Stronger coupling history residual ===")
    out="/workspace/artifacts/phase8e_p"
    os.makedirs(out,exist_ok=True)
    records=[]
    for ell in [0.5, 0.3, 0.2]:
        cA,cB=np.array([0.,0.,0.9]),np.array([0.5,0.,-0.6])
        def qpath(order,ell):
            p=MESH0.copy()
            psi=np.zeros(DIM,dtype=complex); psi[INDEX[tuple(sorted([1,3,5]))]]=1.
            for c in order:
                traj,p=integrate(p,[c],[1.05],0.7,5,depth=2.2)
                for pp in traj[1:]:
                    J=coupling(pp,ell=ell)
                    U=expm(-1j*build_H(J)*(0.7/5))
                    psi=U@psi; psi/=np.linalg.norm(psi)
            return psi
        psiAB=qpath([cA,cB],ell)
        psiBA=qpath([cB,cA],ell)
        records.append({"ell":ell, "fid_paths":fid(psiAB,psiBA)})
        print(f"  ell={ell:.1f}  fid(AB,BA)={records[-1]['fid_paths']:.5f}")
    with open(os.path.join(out,"strong_coupling_history.json"),"w") as f: json.dump(records,f,indent=2)
    return records

if __name__=="__main__":
    o=phase_8e_o()
    p=phase_8e_p()
    print("8E-O and 8E-P complete.")
