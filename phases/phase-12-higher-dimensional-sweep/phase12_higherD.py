#!/usr/bin/env python3
"""
Phase 12 — Higher Ambient Dimension Sweep
S^2 embedded in R^D for D=4,5,6,7.
Locate when extra dimensions stop improving localization
and ambient-vs-projected separation.
"""

import numpy as np
from itertools import combinations
from scipy.linalg import expm
from scipy.spatial import cKDTree
import json, os

OUTDIR = "/workspace/artifacts/phase12_higherD"
os.makedirs(OUTDIR, exist_ok=True)

def generate_sphere(n_theta=8, n_phi=16):
    theta = np.linspace(0.12, np.pi-0.12, n_theta)
    phi = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    th, ph = np.meshgrid(theta, phi, indexing="ij")
    pts3 = np.stack([np.sin(th)*np.cos(ph),
                     np.sin(th)*np.sin(ph),
                     np.cos(th)], -1).reshape(-1, 3)
    pts3 /= np.linalg.norm(pts3, axis=1, keepdims=True)
    return pts3

BASE3 = generate_sphere()
N_PTS = len(BASE3)

def get_control_idx():
    phi = (1+np.sqrt(5))/2
    ico = []
    for i in [-1.,1.]:
        for j in [-1.,1.]:
            ico += [[0,i,j*phi],[i,j*phi,0],[j*phi,0,i]]
    ico = np.array(ico); ico /= np.linalg.norm(ico[0])
    _, idx = cKDTree(BASE3).query(ico, k=1)
    return np.unique(idx)[:12]

CONTROL = get_control_idx()

def ang(a,b): return np.arccos(np.clip(np.dot(a,b),-1,1))
D_INT = np.array([[ang(BASE3[CONTROL[i]], BASE3[CONTROL[j]])
                   for j in range(12)] for i in range(12)])

def embed(pts3, D):
    """Embed into R^D with extra coordinates zero."""
    pts = np.zeros((len(pts3), D))
    pts[:, :3] = pts3
    return pts

def coupled_field(x, D, stage, strength):
    """
    Coupled flow in R^D.
    Extra coordinates beyond 3 are driven by localized bumps
    and mild cross-rotations so that projections to R^3 cannot
    reproduce the ambient distances.
    """
    vel = np.zeros_like(x)
    r3 = np.linalg.norm(x[:, :3], axis=1)
    # envelope
    r_full = np.linalg.norm(x, axis=1)
    env = np.exp(-r_full**2 / (2*3.0**2))
    # primary invagination into the first extra coordinate (index 3)
    center = np.array([0., 0., 0.6])
    r = np.linalg.norm(x[:, :3] - center, axis=1)
    bump = np.exp(-(r/(0.6+0.05*stage))**2) * env
    inv = strength * (0.7 + 0.35*stage) * bump
    if D > 3:
        vel[:, 3] += inv * 0.8
        vel[:, :3] += inv[:, None] * 0.22 * (center - x[:, :3])
    # additional extra dimensions get weaker, phase-shifted bumps
    for k in range(4, D):
        phase = 0.4 * (k-3)
        c_k = np.array([0.3*np.cos(phase), 0.3*np.sin(phase), 0.2])
        r_k = np.linalg.norm(x[:, :3] - c_k, axis=1)
        b_k = np.exp(-(r_k/0.7)**2) * env
        vel[:, k] += strength * 0.45 * b_k * (0.5 + 0.2*stage)
        # mild back-reaction so the map is coupled
        vel[:, :3] += (strength * 0.08 * b_k)[:, None] * (c_k - x[:, :3])
    # bounded swirl using tanh of first extra coord
    if D > 3:
        x_extra = np.tanh(x[:, 3])
        omega = strength * 0.25 * (1 + 0.4*x_extra) * env
        vel[:, 0] += -omega * x_extra * 0.2
        vel[:, 3] += omega * x[:, 0] * 0.2
    return vel

def rk4(p, dt, D, stage, strength):
    k1 = coupled_field(p, D, stage, strength)
    k2 = coupled_field(p+0.5*dt*k1, D, stage, strength)
    k3 = coupled_field(p+0.5*dt*k2, D, stage, strength)
    k4 = coupled_field(p+dt*k3, D, stage, strength)
    return p + (dt/6)*(k1+2*k2+2*k3+k4)

def run_flow(D, n_stages=5, steps=8, dt=0.07, strength=1.1):
    p = embed(BASE3, D)
    traj = [p.copy()]
    for s in range(n_stages):
        for _ in range(steps):
            p = rk4(p, dt, D, s, strength)
        traj.append(p.copy())
    return traj

def invertibility(D, n_stages=4, steps=6, dt=0.06, strength=1.0):
    p0 = embed(BASE3, D)
    p = p0.copy()
    for s in range(n_stages):
        for _ in range(steps):
            p = rk4(p, dt, D, s, strength)
    for s in reversed(range(n_stages)):
        for _ in range(steps):
            p = rk4(p, -dt, D, s, strength)
    return float(np.max(np.abs(p-p0)))

def min_nonlocal(pos):
    ctrl = pos[CONTROL]
    d = np.linalg.norm(ctrl[:,None]-ctrl[None,:], axis=2)
    far = D_INT > 1.5
    return float(np.min(d[far])) if np.any(far) else np.nan

def min_projected(pos):
    ctrl = pos[CONTROL, :3]
    d = np.linalg.norm(ctrl[:,None]-ctrl[None,:], axis=2)
    far = D_INT > 1.5
    return float(np.min(d[far])) if np.any(far) else np.nan

# Quantum (same 12-site N=3)
N_EXC=3
BASIS=list(combinations(range(12),N_EXC))
DIMQ=len(BASIS)
INDEX={c:i for i,c in enumerate(BASIS)}

def make_J(d, ell):
    J = np.exp(-d/ell)*np.exp(-D_INT/1.1)
    np.fill_diagonal(J,0)
    return J

def build_H(J):
    H=np.zeros((DIMQ,DIMQ),dtype=complex)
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

def evolve_q(Js, dt, psi0):
    psi=psi0.copy()
    for J in Js:
        U=expm(-1j*build_H(J)*dt)
        psi=U@psi; psi/=np.linalg.norm(psi)
    return psi

def mean_mi(psi):
    # cheap proxy: use only a few pairs to save time, or full if fast
    from numpy.linalg import eigvalsh
    def vn(rho):
        ev=eigvalsh(rho); ev=ev[ev>1e-12]
        return -np.sum(ev*np.log2(ev+1e-16))
    def rd(i,j):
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
    mis=[]
    for i in range(6):
        for j in range(i+1,6):
            rho=rd(i,j)
            ri=np.array([[rho[0,0]+rho[1,1],rho[0,2]+rho[1,3]],
                         [rho[2,0]+rho[3,1],rho[2,2]+rho[3,3]]])
            rj=np.array([[rho[0,0]+rho[2,2],rho[0,1]+rho[2,3]],
                         [rho[1,0]+rho[3,2],rho[1,1]+rho[3,3]]])
            mis.append(vn(ri)+vn(rj)-vn(rho))
    return float(np.mean(mis))

def sweep():
    print("=== Higher-D Sweep ===")
    results=[]
    init=tuple(sorted(range(N_EXC)))
    psi0=np.zeros(DIMQ,dtype=complex); psi0[INDEX[init]]=1.
    ell=0.35
    for D in [4,5,6,7]:
        traj=run_flow(D)
        inv=invertibility(D)
        final=traj[-1]
        mn_amb=min_nonlocal(final)
        mn_proj=min_projected(final)
        # quantum on ambient distances of last few frames
        Js=[make_J(np.linalg.norm(traj[k][CONTROL][:,None]-traj[k][CONTROL][None,:],axis=2), ell)
            for k in range(1,len(traj))]
        psi=evolve_q(Js, 0.25, psi0)
        mi=mean_mi(psi)
        # projected quantum
        Js_p=[make_J(np.linalg.norm(traj[k][CONTROL,:3][:,None]-traj[k][CONTROL,:3][None,:],axis=2), ell)
              for k in range(1,len(traj))]
        psi_p=evolve_q(Js_p, 0.25, psi0)
        mi_p=mean_mi(psi_p)
        rec={
            "D": D,
            "min_nonlocal_ambient": mn_amb,
            "min_nonlocal_projected": mn_proj,
            "gap_proj_minus_amb": mn_proj-mn_amb,  # negative means proj closer
            "invertibility_error": inv,
            "mean_MI_ambient": mi,
            "mean_MI_projected": mi_p,
            "MI_gap": mi_p-mi,
            "w_max": float(np.max(np.abs(final[:,3:])))
        }
        results.append(rec)
        print(f"  D={D}  min_amb={mn_amb:.3f}  min_proj={mn_proj:.3f}  "
              f"inv={inv:.1e}  MI_amb={mi:.4f}  MI_proj={mi_p:.4f}")
    with open(os.path.join(OUTDIR,"higherD_sweep.json"),"w") as f:
        json.dump(results,f,indent=2)
    return results

if __name__=="__main__":
    print("Phase 12: Higher Ambient Dimension")
    res=sweep()
    # find saturation: where min_amb improvement < 5% from previous
    print("\nSaturation check:")
    for i in range(1,len(res)):
        prev,cur=res[i-1]["min_nonlocal_ambient"], res[i]["min_nonlocal_ambient"]
        rel=(prev-cur)/prev if prev>0 else 0
        print(f"  D={res[i-1]['D']}→{res[i]['D']}: relative drop in min_amb = {rel:.2%}")
    print("Done.")
