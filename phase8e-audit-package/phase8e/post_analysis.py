#!/usr/bin/env python3
"""
Phase 8E post-analysis: correlations, plots, refined diagnostics.
"""
import json
import numpy as np
import matplotlib.pyplot as plt
import os

OUTDIR = "/workspace/artifacts/phase8e"

# Load summary
with open(os.path.join(OUTDIR, "phase8e_summary.json")) as f:
    summary = json.load(f)

# --- Action vs MI correlation analysis (from Exp A, using linear as reference) ---
# Recompute a representative A and MI for correlation
from phase8e_research import (
    embedding_at, coupling_matrix, build_hamiltonian, evolve_piecewise,
    all_pairwise_mi, make_schedule, INDEX, DIM, N_EXC, compute_action, BASE_POS
)

print("Computing full matrix correlation for linear schedule...")
T = 5.0
n = 40
t_norm, s = make_schedule("linear", n)
t_points = t_norm * T
J_mid = []
for k in range(len(t_points)-1):
    sm = 0.5 * (s[k] + s[k+1])
    pos = embedding_at(sm, 0, 0)
    J_mid.append(coupling_matrix(pos))
init_config = tuple(sorted([0] + list(range(1, N_EXC))))
psi0 = np.zeros(DIM, dtype=complex)
psi0[INDEX[init_config]] = 1.0
psi_f = evolve_piecewise(J_mid, t_points, psi0)
A = compute_action(J_mid, t_points)
mi = all_pairwise_mi(psi_f)

# Upper triangle correlation
idx = np.triu_indices(12, 1)
A_vals = A[idx]
MI_vals = mi[idx]
corr = np.corrcoef(A_vals, MI_vals)[0, 1]
print(f"Pearson correlation A_ij vs MI_ij (linear schedule): {corr:.4f}")

# Plot
fig, ax = plt.subplots(figsize=(6, 5))
ax.scatter(A_vals, MI_vals, alpha=0.7, s=30)
ax.set_xlabel(r"Integrated action $A_{ij}$")
ax.set_ylabel(r"Pairwise mutual information $I(i:j)$")
ax.set_title(f"Action vs MI (corr = {corr:.3f})")
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "action_vs_mi.png"), dpi=150)
plt.close()

# --- Exp E history plot ---
with open(os.path.join(OUTDIR, "expE_history.json")) as f:
    hist = json.load(f)
ts = [h["t"] for h in hist]
mi_mean = [h["MI_mean"] for h in hist]
mi_01 = [h["MI_01"] for h in hist]
mi_max = [h["MI_max"] for h in hist]
folds = [h["fold"] for h in hist]

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(ts, mi_mean, label="mean MI", lw=2)
ax.plot(ts, mi_01, label="MI(0,1)", alpha=0.8)
ax.plot(ts, mi_max, label="max MI", alpha=0.7)
# Mark fold transitions
ax.set_xlabel("Time")
ax.set_ylabel("Mutual information")
ax.set_title("Recursive evolution of pairwise MI under successive folds")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "recursive_mi_evolution.png"), dpi=150)
plt.close()

# --- Fold order bar plot ---
orders = list(summary["experiment_D"].keys())
mi_means = [summary["experiment_D"][o]["MI_mean"] for o in orders]
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(orders, mi_means, color="steelblue")
ax.set_ylabel(r"$\langle I \rangle$")
ax.set_title("Mean pairwise MI after different fold orders")
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "fold_order_mi.png"), dpi=150)
plt.close()

# --- Adiabatic fidelity vs T ---
Ts = sorted([float(k) for k in summary["experiment_F"].keys()])
fids = [summary["experiment_F"][str(T)]["fidelity_to_final_gs"] for T in Ts]
excess = [summary["experiment_F"][str(T)]["energy_excess"] for T in Ts]
fig, ax1 = plt.subplots(figsize=(6, 4))
ax1.plot(Ts, fids, "o-", color="tab:blue", label="Fidelity to final GS")
ax1.set_xlabel("Total ramp time T")
ax1.set_ylabel("Fidelity", color="tab:blue")
ax1.tick_params(axis="y", labelcolor="tab:blue")
ax2 = ax1.twinx()
ax2.plot(Ts, excess, "s--", color="tab:red", label="Energy excess")
ax2.set_ylabel("Energy excess", color="tab:red")
ax2.tick_params(axis="y", labelcolor="tab:red")
ax1.set_title("Adiabatic comparator (initial state not GS)")
fig.tight_layout()
plt.savefig(os.path.join(OUTDIR, "adiabatic_comparator.png"), dpi=150)
plt.close()

# Save correlation result
analysis = {
    "action_mi_pearson_linear": float(corr),
    "A_mean": float(np.mean(A_vals)),
    "MI_mean": float(np.mean(MI_vals)),
    "note": "High Magnus fidelity in Exp B explains why scalar action is predictive even with nonzero commutators."
}
with open(os.path.join(OUTDIR, "analysis_extra.json"), "w") as f:
    json.dump(analysis, f, indent=2)

print("Plots and analysis written.")
print("Key finding: Pearson A vs MI =", round(corr, 4))
