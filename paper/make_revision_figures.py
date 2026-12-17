"""Figures 8–11 for the revision analyses (secondary / exploratory), from results/stage2/*.json.

Run: .venv/bin/python paper/make_revision_figures.py
Style follows make_figures.py: model colour = dataviz slots 1–3; frozen baseline in grey ink; C in the model colour.
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"; R = ROOT / "results" / "stage2"
MODELS = {"mace_mp_0_medium": ("MACE-MP-0", "#257de0"), "orb_v3_conservative_inf_omat": ("ORB-v3", "#f47230"),
          "mattersim_v1_5m": ("MatterSim v1", "#00b894")}
INK, INK2, INK3, GRID, PAIR = "#191919", "#666666", "#b3b3b3", "#e6e6e6", "#6a4ce2"
P = [0, 25, 50, 75, 100, 125, 150]
plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "lines.linewidth": 2, "savefig.dpi": 200,
                     "savefig.bbox": "tight", "legend.frameon": False, "legend.fontsize": 9})
J = lambda n: json.loads((R / f"{n}.json").read_text())
k = lambda p: f"{float(p)}"


def title(ax, s):
    ax.set_title(s, loc="left", fontsize=10, color=INK)


def note(fig, s, y=-0.15):
    fig.text(0, y, s, fontsize=8.5, color=INK2)


# ---- Fig 8: R1 scale-free (exploratory) ----
r1 = J("r1_scalefree_test")
pairs = [("mace_mp_0_medium|orb_v3_conservative_inf_omat", "MACE-MP-0 / ORB-v3", "disjoint data"),
         ("mace_mp_0_medium|mattersim_v1_5m", "MACE-MP-0 / MatterSim", "share MPtrj"),
         ("orb_v3_conservative_inf_omat|mattersim_v1_5m", "ORB-v3 / MatterSim", "both Alexandria-derived")]
fig, axs = plt.subplots(1, 3, figsize=(9.6, 2.8), sharey=True); fig.subplots_adjust(wspace=0.15)
for i, (ax, (key, name, kind)) in enumerate(zip(axs, pairs)):
    v = r1[key]["S_z"]; rho = [2 * v[k(p)]["value"] - 1 for p in P]
    lo = [2 * v[k(p)]["ci"][0] - 1 for p in P]; hi = [2 * v[k(p)]["ci"][1] - 1 for p in P]
    ax.fill_between(P, lo, hi, color=PAIR, alpha=0.18, lw=0); ax.plot(P, rho, color=PAIR, marker="o", ms=4)
    ax.axhline(0, color=INK2, lw=0.8); ax.set_xticks(P[::2]); ax.set_xlabel("Pressure (GPa)")
    t = r1[key]["S_z_trend"]
    title(ax, f"{'abc'[i]}  {name}\n{kind}\ntrend {t['value']:+.2f} [{t['ci'][0]:+.2f}, {t['ci'][1]:+.2f}]")
axs[0].set_ylabel("Pearson ρ of signed ΔE\n(within pressure)")
note(fig, "Test split. Band: 95% grouped-bootstrap CI (chemical systems, 2,000). ρ = 2·S_z − 1, the shared fraction on standardised errors. Exploratory.", -0.17)
fig.savefig(OUT / "fig8_r1_scalefree.png"); plt.close(fig)

# ---- Fig 9: conformal coverage vs pressure (secondary) — validation-calibrated (calibration_v2) ----
cv = J("calibration_v2_test"); cal = J("calibration_test")
fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.0), sharey=True); fig.subplots_adjust(wspace=0.12)
for i, (ax, m) in enumerate(zip(axs, ("mace_mp_0_medium", "orb_v3_conservative_inf_omat"))):
    name, col = MODELS[m]; c = cv[m]["results"]
    g = lambda s, v, f="coverage": [c[s]["variants"][v]["by_pressure"][k(p)][f] for p in P]
    ax.plot(P, g("none", "structure|pooled"), color=INK3, marker="o", ms=3.5, label="no uncertainty, one calibration")
    ax.plot(P, g("baseline", "structure|pooled"), color=INK2, marker="o", ms=3.5, label="frozen baseline, one calibration")
    ci = g("C", "structure|pooled", "coverage_CI95")
    ax.fill_between(P, [x[0] for x in ci], [x[1] for x in ci], color=col, alpha=0.18, lw=0)
    ax.plot(P, g("C", "structure|pooled"), color=col, marker="o", ms=3.5, label="C, one calibration")
    ax.plot(P, g("C", "structure|mondrian"), color=col, ls="--", marker="s", ms=3, label="C, calibrated per pressure")
    ax.axhline(0.9, color=INK, lw=0.8, ls=":"); ax.set_xticks(P[::2]); ax.set_xlabel("Pressure (GPa)"); ax.set_ylim(0.6, 1.01)
    title(ax, f"{'ab'[i]}  {name}")
    ax.legend(loc="lower left")
axs[0].set_ylabel("Empirical coverage of\n90% interval on |ΔE| (test)")
note(fig, "Scale s(u) and C fitted on calibration; conformal quantile on the separate validation split; evaluated on test.\n"
          "Band: 95% grouped-bootstrap CI. Dotted line: nominal 90%. Secondary analysis (coverage pre-listed in v6).", -0.22)
fig.savefig(OUT / "fig9_coverage.png"); plt.close(fig)

# ---- Fig 10: risk–coverage within pressure (exploratory) ----
fig, axs = plt.subplots(1, 2, figsize=(8.0, 2.8)); fig.subplots_adjust(wspace=0.35)
for i, (ax, m) in enumerate(zip(axs, ("mace_mp_0_medium", "orb_v3_conservative_inf_omat"))):
    name, col = MODELS[m]; rc = cal[m]["risk_coverage_within_pressure_mean"]
    x = 100 * np.array(rc["baseline"]["reject_frac"])
    for key, c_, ls, lab in (("random", INK3, "-", "random"), ("baseline", INK2, "-", "frozen baseline"),
                             ("delta", col, ":", "δ only"), ("C", col, "-", "C (u + δ)"), ("oracle", INK, "--", "oracle")):
        ax.plot(x, rc[key]["mae_meV"], color=c_, ls=ls, lw=1.6 if key != "C" else 2.2, label=lab)
    ax.set_yscale("log"); ax.set_xlabel("Sent to DFT, most uncertain first (%)")
    title(ax, f"{'ab'[i]}  {name}"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=8.5)
axs[0].set_ylabel("MAE of structures kept\n(meV/atom, mean over pressures)")
note(fig, "Test split. Ranking within each pressure bin, then averaged over the seven bins. Exploratory.", -0.42)
fig.savefig(OUT / "fig10_risk_coverage.png"); plt.close(fig)

# ---- Fig 11: physics (exploratory) ----
ph = J("physics_test")
fig, axs = plt.subplots(1, 2, figsize=(8.4, 2.8)); fig.subplots_adjust(wspace=0.75)
ax = axs[0]; B = ph["orb_v3_conservative_inf_omat"]["blindness_index_other_targets"]
for key, c_, lab, dy in (("u_orbconf_mean|F_rmse", MODELS["orb_v3_conservative_inf_omat"][1], "force RMSE", 0),
                         ("u_orbconf_mean|dP", INK2, "|ΔP|", 0), ("u_orbconf_mean|absE", INK3, "|ΔE|", 0)):
    y = [B[key]["by_pressure"][k(p)] for p in P]
    ax.plot(P, y, color=c_, marker="o", ms=3.5); ax.annotate(lab, (150, y[-1]), xytext=(6, dy), textcoords="offset points", fontsize=9.5, va="center")
ax.axhline(0, color=INK2, lw=0.8); ax.set_xticks(P[::2]); ax.set_xlim(-5, 200); ax.set_xlabel("Pressure (GPa)")
ax.set_ylabel("Spearman(ORB confidence, error)"); title(ax, "a  ORB-v3 head: target matters")
ax = axs[1]
for m, (name, c_) in MODELS.items():
    y = [ph[m]["delta_only_auroc_within_pressure"][k(p)] for p in P]
    ax.plot(P, y, color=c_, marker="o", ms=3.5); ax.annotate(name, (150, y[-1]), xytext=(6, 0), textcoords="offset points", fontsize=9.5, va="center")
ax.axhline(0.5, color=INK2, lw=0.8, ls="--"); ax.set_xticks(P[::2]); ax.set_xlim(-5, 215); ax.set_xlabel("Pressure (GPa)")
ax.set_ylabel("AUROC of δ alone for F-abs\n(within pressure)"); title(ax, "b  δ transfers to a third architecture")
note(fig, "Test split. (b) MatterSim uses the MPtrj distance reference as a proxy for its unpublished training data. Exploratory.")
fig.savefig(OUT / "fig11_physics.png"); plt.close(fig)
print("figs 8–11 written")
