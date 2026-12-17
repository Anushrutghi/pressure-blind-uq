"""Paper figures from registry-logged results (calibration split only for the pilot figures).

Run: PYTHONPATH=. .venv/bin/python paper/make_figures.py
Writes paper/figures/fig2_accuracy.png, fig4_error_correlation.png, fig5_signals.png
(and fig3_blindness*.png when a gate result exists).
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
SP = ROOT / "results" / "singlepoints"
# Validated categorical slots 1-3 (dataviz default palette, light mode); colour follows the model everywhere.
MODELS = {"mace_mp_0_medium": ("MACE-MP-0", "#257de0"),
          "orb_v3_conservative_inf_omat": ("ORB-v3", "#f47230"),
          "mattersim_v1_5m": ("MatterSim v1", "#00b894")}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
P = [0, 25, 50, 75, 100, 125, 150]

plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "lines.linewidth": 2,
                     "savefig.dpi": 200, "savefig.bbox": "tight"})


def load(m, cols=("uid", "chemsys", "p", "dE_pa", "status")):
    return pd.read_parquet(SP / f"{m}__calibration.parquet", columns=list(cols))


def label_end(ax, x, y, text, color, dy=0):
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points", color=INK, fontsize=9.5, va="center")


# ---- Fig 2: accuracy vs pressure (two panels, one axis each) ----
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 2.9)); fig.subplots_adjust(wspace=0.6)
for m, (name, c) in MODELS.items():
    d = load(m); g = d.groupby("p").dE_pa
    mae = g.apply(lambda x: x.abs().mean() * 1e3).reindex(P); med = g.median().reindex(P) * 1e3
    a1.plot(P, mae, color=c, marker="o", ms=4); label_end(a1, 150, mae.iloc[-1], name, c)
    a2.plot(P, med, color=c, marker="o", ms=4); label_end(a2, 150, med.iloc[-1], name, c)
a1.set_yscale("log"); a1.set_ylabel("Energy MAE (meV/atom, log)"); a1.set_xlabel("Pressure (GPa)")
a2.axhline(0, color=INK2, lw=0.8); a2.set_ylabel("Median signed ΔE (meV/atom)"); a2.set_xlabel("Pressure (GPa)")
for a in (a1, a2):
    a.set_xticks(P[::2]); a.set_xlim(-5, 205)
a1.set_title("a  Error grows with pressure", loc="left", fontsize=10.5, color=INK)
a2.set_title("b  Systematic errors have opposite signs", loc="left", fontsize=10.5, color=INK)
fig.text(0, -0.14, "Calibration split, 3,687 structures per pressure; 0 failed predictions. Pipeline check, not confirmatory.",
         fontsize=8.5, color=INK2)
fig.savefig(OUT / "fig2_accuracy.png"); plt.close(fig)

# ---- Fig 4: cross-model structure-level error correlation ----
d = None
for m in MODELS:
    x = load(m)[["uid", "p", "dE_pa"]].rename(columns={"dE_pa": m})
    d = x if d is None else d.merge(x[["uid", m]], on="uid")
pairs = [("mace_mp_0_medium", "orb_v3_conservative_inf_omat", "MACE–ORB (disjoint data)", "#6a4ce2"),
         ("mace_mp_0_medium", "mattersim_v1_5m", "MACE–MatterSim (shared MPtrj)", INK2),
         ("orb_v3_conservative_inf_omat", "mattersim_v1_5m", "ORB–MatterSim", "#999999")]
fig, ax = plt.subplots(figsize=(4.6, 2.8))
for a, b, name, c in pairs:
    r = [spearmanr(g[a], g[b]).statistic for _, g in d.groupby("p")]
    ax.plot(P, r, color=c, marker="o", ms=4); label_end(ax, 150, r[-1], name, c)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(P[::2]); ax.set_xlim(-5, 230); ax.set_xlabel("Pressure (GPa)")
ax.set_ylabel("Spearman ρ of signed ΔE/atom\n(within pressure bin)")
ax.set_title("No pair shares error that grows with pressure", loc="left", fontsize=10.5, color=INK)
fig.text(0, -0.14, "Calibration split; raw energy labels (offset-corrected values in text).", fontsize=8.5, color=INK2)
fig.savefig(OUT / "fig4_error_correlation.png"); plt.close(fig)

# ---- Fig 5: signal diagnostics (two panels) ----
dl = pd.read_parquet(ROOT / "results" / "delta" / "delta__mptrj__calibration.parquet"); dl["p"] = dl.uid.str[-3:].astype(int)
e1 = pd.read_parquet(ROOT / "results" / "e1" / "e1_flags__calibration.parquet"); e1["p"] = e1.uid.str[-3:].astype(int)
fig, (b1, b2) = plt.subplots(1, 2, figsize=(8.0, 2.8)); fig.subplots_adjust(wspace=0.6)
q = dl.groupby("p").delta_max.quantile([0.1, 0.5, 0.9]).unstack()
b1.fill_between(P, q[0.1], q[0.9], color="#257de0", alpha=0.18, lw=0)
b1.plot(P, q[0.5], color="#257de0", marker="o", ms=4)
b1.set_ylabel("δ_max (MPtrj reference)"); b1.set_xlabel("Pressure (GPa)")
b1.set_title("a  Contacts below training 1st percentile", loc="left", fontsize=10.5, color=INK)
b1.annotate("median; band = 10–90%", (75, q[0.5].loc[75]), xytext=(8, -14), textcoords="offset points", fontsize=8.5, color=INK2)
keep = e1.groupby("p").e1_member.mean() * 100
b2.plot(P, keep.reindex(P), color="#257de0", marker="o", ms=4)
b2.set_ylim(0, 105); b2.set_ylabel("Frames keeping 0 GPa topology (%)"); b2.set_xlabel("Pressure (GPa)")
b2.set_title("b  E1 retention", loc="left", fontsize=10.5, color=INK)
for a in (b1, b2):
    a.set_xticks(P[::2])
fig.savefig(OUT / "fig5_signals.png"); plt.close(fig)

# ---- Fig 3: blindness index (only if a gate result exists) ----
for tag in ("", "__latent_kaggle"):
    f = ROOT / "results" / "pilot" / f"stage1_blindness_by_pressure{tag}.csv"
    if not f.exists():
        continue
    b = pd.read_csv(f)
    if "label" not in b:
        b["label"] = "primary"
    combos = b[["model", "u"]].drop_duplicates().values.tolist()
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 2.9), sharey=True); fig.subplots_adjust(wspace=0.55)
    for ax, ex in zip(axes, ("E2", "E1")):
        for m, u in combos:
            name, c = MODELS[m]
            for lab, ls in (("primary", "-"), ("offset_corrected", "--")):
                s = b[(b.model == m) & (b.u == u) & (b.experiment == ex) & (b.label == lab)].sort_values("p")
                if len(s):
                    ax.plot(s.p, s.B, color=c, ls=ls, marker="o" if lab == "primary" else None, ms=3,
                            alpha=1 if u in ("u_lat_max", "u_orbconf") else 0.55)
                    if lab == "primary":
                        ends = b[(b.model == m) & (b.experiment == ex) & (b.label == lab) & (b.p == 150)].B
                        dy = 0 if len(ends) < 2 else (6 if s.B.iloc[-1] >= ends.max() else -6)
                        label_end(ax, 150, s.B.iloc[-1], f"{name}: {u}", c, dy=dy)
        ax.axhline(0, color=INK2, lw=0.8); ax.set_xticks(P[::2]); ax.set_xlim(-5, 240); ax.set_xlabel("Pressure (GPa)")
        ax.set_title(f"{'a' if ex == 'E2' else 'b'}  {ex}" + (" (all relaxed)" if ex == "E2" else " (topology-preserving)"),
                     loc="left", fontsize=10.5, color=INK)
    axes[0].set_ylabel("Blindness index B(P)\nSpearman(u, |ΔE|)")
    fig.text(0, -0.14, "Calibration split. Solid: primary label; dashed: offset-corrected. "
             f"MACE latent source: {'Kaggle GPU' if tag else 'laptop CPU'}.", fontsize=8.5, color=INK2)
    fig.savefig(OUT / f"fig3_blindness{tag}.png"); plt.close(fig)

print("figures:", sorted(p.name for p in OUT.glob("*.png")))

# ---- Fig 6: R1 on test (S_b with the 0.5 floor; scale-free Spearman complement) ----
r1f = ROOT / "results" / "stage2" / "r1_test.json"
if r1f.exists() and (SP / "mace_mp_0_medium__test.parquet").exists():
    r1 = json.loads(r1f.read_text())
    fig, (c1, c2) = plt.subplots(1, 2, figsize=(9.0, 2.9)); fig.subplots_adjust(wspace=0.85)
    for key, name, col in (("disjoint|mace_mp_0_medium|orb_v3_conservative_inf_omat|primary", "MACE–ORB (disjoint)", "#6a4ce2"),
                           ("shared|mace_mp_0_medium|mattersim_v1_5m|primary", "MACE–MatterSim (shared)", INK2)):
        S = r1[key]["S_by_pressure"]; y = [S[f"{float(p)}"] for p in P]
        c1.plot(P, y, color=col, marker="o", ms=4); label_end(c1, 150, y[-1], name, col, dy=-6 if "disjoint" in key else 6)
    c1.axhline(0.5, color=INK2, lw=0.8, ls="--"); pass
    c1.set_xticks(P[::2]); c1.set_xlim(-5, 260); c1.set_xlabel("Pressure (GPa)"); c1.set_ylabel("Shared fraction S_b")
    c1.set_title("a  S_b does not rise (pre-registered R1)", loc="left", fontsize=10.5, color=INK)
    t = None
    for m in MODELS:
        x = pd.read_parquet(SP / f"{m}__test.parquet", columns=["uid", "p", "dE_pa"]).rename(columns={"dE_pa": m})
        t = x if t is None else t.merge(x[["uid", m]], on="uid")
    for a, b, name, col in pairs:
        r = [spearmanr(g[a], g[b]).statistic for _, g in t.groupby("p")]
        c2.plot(P, r, color=col, marker="o", ms=4); label_end(c2, 150, r[-1], name.split(" (")[0], col)
    c2.axhline(0, color=INK2, lw=0.8); c2.set_xticks(P[::2]); c2.set_xlim(-5, 220); c2.set_xlabel("Pressure (GPa)")
    c2.set_ylabel("Spearman ρ of signed ΔE/atom")
    c2.set_title("b  Scale-free check (exploratory)", loc="left", fontsize=10.5, color=INK)
    fig.text(0, -0.14, "Test split, 25,480 structures, 0 failures. Dashed line: independence floor S_b = 0.5. S_b tends to 0.5 when one model's error variance dominates (MACE ≥ 100 GPa).",
             fontsize=8.5, color=INK2)
    fig.savefig(OUT / "fig6_r1_test.png"); plt.close(fig)
    print("fig6 written")

# ---- Fig 7: R2 per-pressure AUROC (secondary; pressure-confound guard) ----
r2f = ROOT / "results" / "stage2" / "r2_test.json"
if r2f.exists():
    r2 = json.loads(r2f.read_text())
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 2.9), sharey=True); fig.subplots_adjust(wspace=0.5)
    for ax, (m, tag) in zip(axs, (("mace_mp_0_medium", "a"), ("orb_v3_conservative_inf_omat", "b"))):
        v = r2[m]; pp = v["per_pressure"]; name, col = MODELS[m]
        yb = [pp[f"{float(p)}"]["auroc_base"] for p in P]; yc = [pp[f"{float(p)}"]["auroc_C"] for p in P]
        ax.plot(P, yb, color=INK2, marker="o", ms=4); label_end(ax, 150, yb[-1], f"baseline ({v['baseline']})", INK2, dy=-7)
        ax.plot(P, yc, color=col, marker="o", ms=4); label_end(ax, 150, yc[-1], "C (u + δ)", col, dy=7)
        ax.axhline(0.5, color=INK2, lw=0.8, ls="--")
        ax.set_xticks(P[::2]); ax.set_xlim(-5, 250); ax.set_xlabel("Pressure (GPa)")
        lo, hi = v["delta_auroc_CI95"]
        ax.set_title(f"{tag}  {name}\npooled ΔAUROC {v['delta_auroc']:+.3f} [{lo:+.3f}, {hi:+.3f}]; NC1 p = {v['NC1']['p_observed_vs_perm']:.2f}",
                     loc="left", fontsize=9.5, color=INK, pad=10)
    axs[0].set_ylabel("AUROC for F-abs\n(within pressure bin)")
    fig.text(0, -0.14, "Test split. Dashed line: chance. Within-bin AUROC removes the pressure confound present in the pooled metric.", fontsize=8.5, color=INK2)
    fig.savefig(OUT / "fig7_r2_test.png"); plt.close(fig)
    print("fig7 written")
