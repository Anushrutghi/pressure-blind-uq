"""Figures for manuscript v7 (exploratory analyses E001, E003, E004). Reads research/results/*.json only."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "research/results"; F = ROOT / "paper/figures"
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False})
BLUE, GREY, PURPLE, ORANGE, GREEN = "#257de0", "#666666", "#6a4ce2", "#f47230", "#00b894"
M = {"mace_mp_0_medium": "MACE-MP-0", "orb_v3_conservative_inf_omat": "ORB-v3"}
e3 = json.load(open(R / "E003_hetero_ensemble.json"))
P = [0, 25, 50, 75, 100, 125, 150]

def series(m, k):
    d = e3[m][k]["by_pressure"]; return [d[f"{p:.1f}"] for p in P]

fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
for ax, m in zip(axs, M):
    ax.plot(P, series(m, "own_baseline"), "-o", color=BLUE, lw=2, ms=6, label="model's own uncertainty")
    ax.plot(P, series(m, "chem_prior"), "--s", color=GREY, lw=2, ms=6, label="chemistry × pressure lookup")
    ax.plot(P, series(m, "deviation_from_others"), "-^", color=PURPLE, lw=2, ms=7, label="deviation from other models")
    ax.axhline(0, color="#bbbbbb", lw=1); ax.set_xticks(P[::2]); ax.set_xlabel("Pressure (GPa)"); ax.set_title(M[m])
axs[0].set_ylabel("Within-pressure Spearman with |ΔE|")
for ax, t in zip(axs, "ab"): ax.text(0.0, 1.06, f"({t})", transform=ax.transAxes, fontweight="bold", ha="right")
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(F / "fig12_baselines.png", dpi=200); plt.close(fig)

e4 = json.load(open(R / "E004_extrap_final.json"))
sel = {"mace_mp_0_medium": "dev_feat", "orb_v3_conservative_inf_omat": "dev"}
lab = {"iso_u": ("pooled, own uncertainty", BLUE, "-o"), "nearest_bin": ("nearest pressure bin (Mondrian)", GREY, "--s"),
       "lin_P": ("pressure-linear scale", ORANGE, ":D")}
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, m in zip(axs, M):
    res = e4[m]["results"]
    for k, (nm, c, st) in list(lab.items()) + [(sel[m], ("pre-registered scale (" + ("deviation + uncertainty" if sel[m] == "dev_feat" else "deviation") + ")", PURPLE, "-^"))]:
        bp = res[k]["by_pressure"]; ax.plot(P, [bp[f"{p:.1f}"]["coverage"] for p in P], st, color=c, lw=2, ms=6, label=nm)
    ax.axvspan(112.5, 155, color="#f2f2f2", zorder=0); ax.text(133, 0.42, "unseen\npressures", ha="center", fontsize=9, color=GREY)
    ax.axhline(0.9, color="#999999", lw=1, ls="--"); ax.set_xticks(P[::2]); ax.set_xlabel("Pressure (GPa)"); ax.set_title(M[m]); ax.set_ylim(0.38, 1.01)
axs[0].set_ylabel("Coverage of 90% interval (test)")
for ax, t in zip(axs, "ab"): ax.text(0.0, 1.06, f"({t})", transform=ax.transAxes, fontweight="bold", ha="right")
h1, l1 = axs[0].get_legend_handles_labels(); h2, l2 = axs[1].get_legend_handles_labels()
fig.legend(h1 + [h2[-1]], l1[:-1] + ["pre-registered: deviation + uncertainty (MACE)", "pre-registered: deviation (ORB)"], loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0.2, 1, 1)); fig.savefig(F / "fig13_transfer.png", dpi=200); plt.close(fig)
print("ok")
