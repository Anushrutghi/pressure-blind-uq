"""New figures for manuscript v8. Reads committed per-structure predictions and result JSONs only; fits nothing.
  fig14_references.png   B(P) of MACE-MP-0 latent distance by chemistry class, under two DFT references
  fig15_information.png  B(P) of u, compression strain and chemistry lookup (Alexandria test), by chemistry class
  fig16_increments.png   incremental value (strain-only test): u beyond strain, strain beyond u, labels beyond both
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python paper/make_v8_figures.py
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "research/results"; F = ROOT / "paper/figures"
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False})
BLUE, GREY, PURPLE, ORANGE, GREEN = "#257de0", "#666666", "#6a4ce2", "#f47230", "#00b894"
LAN = {"La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
is_lan = lambda cs: bool(LAN & set(cs.split("-")))


def B(df, score, err, P):
    return [spearmanr(np.nan_to_num(df[score][df.p == p].to_numpy(float), posinf=1e300), df[err][df.p == p])[0] for p in P]


def main():
    from pbu.stage2 import load
    from pbu.research_v7 import chem_prior
    te = load("mace_mp_0_medium", "test"); te = te[te.dE_pa.notna()].copy(); te["e"] = te.dE_pa.abs(); te["lan"] = te.chemsys.map(is_lan)
    ca = load("mace_mp_0_medium", "calibration"); ca = ca[ca.dE_pa.notna()]
    v0 = te[te.p == 0].set_index("mat_id").vol_pa; te["strain"] = 1 - te.vol_pa / te.mat_id.map(v0)
    te["lookup"] = chem_prior(ca, te)
    PA = [0, 25, 50, 75, 100, 125, 150]; PW = [25, 50, 75, 100, 125, 150]
    wbm = []
    for f, tag in ((R / "wbm/wbm_test_mace.parquet", "E005 (test chemsys)"), (R / "e010/e010_mace.parquet", "E010 (calibration chemsys, pre-registered)")):
        w = pd.read_parquet(f); w = w[w.status == "ok"].copy(); w["e"] = ((w.H_pred - w.H_dft) / w.natoms).abs(); w["lan"] = w.chemsys.map(is_lan)
        wbm.append((w, tag))

    # ---- Fig 14
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    for ax, lanv, title in ((axs[0], False, "Non-lanthanide compounds"), (axs[1], True, "Lanthanide compounds")):
        d = te[te.lan == lanv]; ax.plot(PA, B(d, "u_lat_max", "e", PA), "-o", color=BLUE, lw=2, ms=6, label="Alexandria PBE (test split)")
        for (w, tag), st in zip(wbm, ("--s", "-^")):
            ww = w[w.lan == lanv]; ax.plot(PW, B(ww, "u_lat_max", "e", PW), st, color=ORANGE if "E005" in tag else PURPLE, lw=2, ms=6,
                                           label=f"WBM-MatPES PBE, {tag}")
        ax.axhline(0, color="#bbbbbb", lw=1); ax.set_xticks(PA); ax.set_xlabel("Pressure (GPa)"); ax.set_title(title)
    axs[0].set_ylabel("Within-pressure Spearman, $u_{lat}$ vs |error|")
    for ax, t in zip(axs, "ab"): ax.text(0.0, 1.06, f"({t})", transform=ax.transAxes, fontweight="bold", ha="right")
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(F / "fig14_references.png", dpi=200); plt.close(fig)

    # ---- Fig 15
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    for ax, lanv, title in ((axs[0], False, "Non-lanthanide compounds"), (axs[1], True, "Lanthanide compounds")):
        d = te[te.lan == lanv]
        ax.plot(PA, B(d, "u_lat_max", "e", PA), "-o", color=BLUE, lw=2, ms=6, label="latent distance $u_{lat}$ (no labels)")
        ax.plot(PW, B(d, "strain", "e", PW), "-D", color=GREEN, lw=2, ms=6, label="compression strain (no energy labels; DFT volumes)")
        ax.plot(PA, B(d, "lookup", "e", PA), "--s", color=GREY, lw=2, ms=6, label="chemistry × pressure lookup (labelled)")
        ax.axhline(0, color="#bbbbbb", lw=1); ax.set_xticks(PA); ax.set_xlabel("Pressure (GPa)"); ax.set_title(title)
    axs[0].set_ylabel("Within-pressure Spearman with |ΔE|")
    for ax, t in zip(axs, "ab"): ax.text(0.0, 1.06, f"({t})", transform=ax.transAxes, fontweight="bold", ha="right")
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(F / "fig15_information.png", dpi=200); plt.close(fig)

    # ---- Fig 16
    s4 = json.load(open(R / "STEP4_f1only.json"))
    items = [("u_beyond_F1", "uncertainty beyond strain", BLUE), ("F1_beyond_u", "strain beyond uncertainty", GREEN),
             ("labels_beyond_F1+u", "labelled lookup beyond both", GREY)]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    for ax, m, title in ((axs[0], "mace_mp_0_medium", "MACE-MP-0"), (axs[1], "orb_v3_conservative_inf_omat", "ORB-v3")):
        x = np.arange(3); wdt = 0.26
        for j, (k, nm, c) in enumerate(items):
            v = [s4[m][s]["DE"]["increments"][k]["spearman"] for s in ("A", "N", "L")]
            val = np.array([q["value"] for q in v]); lo = val - np.array([q["ci95"][0] for q in v]); hi = np.array([q["ci95"][1] for q in v]) - val
            ax.bar(x + (j - 1) * wdt, val, wdt * 0.9, color=c, label=nm, yerr=[lo, hi], capsize=3, error_kw=dict(lw=1))
        ax.axhline(0.05, color="#999999", ls="--", lw=1, label="meaningful-gain threshold (0.05)")
        ax.set_xticks(x); ax.set_xticklabels(["all", "non-lanthanide", "lanthanide"]); ax.set_title(title); ax.axhline(0, color="#bbbbbb", lw=1)
    axs[0].set_ylabel("Gain in mean within-pressure Spearman")
    for ax, t in zip(axs, "ab"): ax.text(0.0, 1.06, f"({t})", transform=ax.transAxes, fontweight="bold", ha="right")
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(F / "fig16_increments.png", dpi=200); plt.close(fig)
    print("figures written")


if __name__ == "__main__":
    main()
