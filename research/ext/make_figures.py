"""Figures for the extension. Reads result JSONs only; fits nothing. Run: .venv/bin/python research/ext/make_figures.py"""
import json, numpy as np
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; R, F = H / "results", H / "figures"
BLUE, ORANGE, AQUA, YELLOW, GREY, INK = "#257de0", "#f47230", "#00b894", "#f2a600", "#8a8a8a", "#333333"
plt.rcParams.update({"font.size": 10, "legend.fontsize": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999", "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True, "savefig.dpi": 300, "legend.frameon": False})
J = lambda n: json.load(open(R / n)) if (R / n).exists() else None
def save(f, n, leg=0):
    f.tight_layout()
    if leg: f.legend(*f.axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.5, 1), ncol=leg)
    f.savefig(F / n, bbox_inches="tight"); plt.close(f); print("wrote", n)
def err(ax, y, est, ci, c, m, lab=None): ax.errorbar(est, y, xerr=[[est - ci[0]], [ci[1] - est]], fmt=m, color=c, ms=7, lw=2, label=lab)

d = J("E013.json")["models"]; names = [("med", "MACE medium\n(latent)"), ("small", "MACE small\n(latent)"), ("chg", "CHGNet\n(latent)"), ("ens", "MACE small/med/large\n(ensemble spread)")]
f, ax = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True, sharex=True)
for a, c, t in zip(ax, "NL", ("(a) Non-lanthanide", "(b) Lanthanide")):
    for i, (k, _) in enumerate(names):
        q = d[k][c]; err(a, i - .13, q["B_u"], q["B_u_ci95"], BLUE, "o", "model uncertainty" if i == 0 else None); err(a, i + .13, q["B_S"], q["B_S_ci95"], ORANGE, "s", "compression strain" if i == 0 else None)
    a.set_yticks(range(4), [n for _, n in names]); a.set_title(f"{t} (n = {d['med'][c]['n']:,})", fontsize=10); a.set_xlabel("Mean Spearman with |energy error|")
ax[0].invert_yaxis(); save(f, "figA_models.png", 2)

d = J("E015_E016.json")["E015"]["mace_mp_0_medium"]; S = [("u", "latent distance", BLUE, "-"), ("strain_DFT", "strain (DFT volumes)", ORANGE, "-"), ("u_strain", "both, fitted", AQUA, "-"), ("lookup", "chemistry lookup (labelled)", YELLOW, "--")]
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
for a, (k, t) in zip(ax, (("gt100meV", "(a) > 100 meV/atom"), ("gt1eV", "(b) > 1 eV/atom"), ("worst5pct", "(c) worst 5% per pressure"))):
    for s, l, c, ls in S:
        q = d[k]["by_score"][s]; b = sorted(float(x.split("@")[1]) for x in q if x.startswith("recall@")); a.plot([0] + b, [0] + [q[f"recall@{x:g}"] for x in b], ls, color=c, lw=2, marker="o", ms=3.5, label=l)
    a.plot([0, 1], [0, 1], ":", color=GREY, lw=1.5, label="random"); a.axhline(.8, color=GREY, lw=.7); a.set_title(f"{t}\n{d[k]['n_events']:,} events", fontsize=10); a.set_xlabel("Share of structures sent to DFT"); a.set_xlim(0, max(b)); a.set_ylim(0, 1.02)
ax[0].set_ylabel("Share of failures found"); save(f, "figB_budget_alexandria.png", 5)

d = J("E017.json")["directions"]; E = [("raw MatPES labels", None), ("Huber", "huber"), ("least squares", "ols"), ("least abs. dev.", "lad"), ("Huber, ε = 3", "huber3"), ("Huber, 25 GPa fit", "huber_25only"), ("Alexandria labels", "A")]
f, ax = plt.subplots(1, 2, figsize=(9, 3.5), sharey=True, sharex=True)
for a, c, t in zip(ax, "NL", ("(a) Non-lanthanide", "(b) Lanthanide")):
    for j, (dr, col, m, l) in enumerate((("E005->E010", BLUE, "o", "fit E005, test E010"), ("E010->E005", ORANGE, "s", "fit E010, test E005"))):
        for i, (n, k) in enumerate(E):
            q = d[dr][c]; h = q["H1_eM"] if k is None else q["H1_eA"] if k == "A" else q["est"][k]["H1"]; err(a, i - .14 + .28 * j, h["estimate"], h["ci95"], col, m, l if i == 0 else None)
    a.axvline(0, color=INK, lw=.8); a.set_yticks(range(len(E)), [n for n, _ in E]); a.set_title(t, fontsize=10); a.set_xlabel("Change in ranking, 150 − 25 GPa (Spearman)")
ax[0].invert_yaxis(); save(f, "figC_reference.png", 2)

d = J("E015_E016.json")["E016"]; f, ax = plt.subplots(1, 2, figsize=(9, 2.9), sharey=True)
for a, (m, t) in zip(ax, (("mace_mp_0_medium", "(a) MACE-MP-0: latent distance"), ("orb_v3_conservative_inf_omat", "(b) ORB-v3: confidence head"))):
    ks = [k for k in d[m] if k.endswith("|all")]
    for i, k in enumerate(ks):
        q = d[m][k]; err(a, i - .13, q["B"]["u"], q["ci95"]["u"], BLUE, "o", "uncertainty" if i == 0 else None); err(a, i + .13, q["B"]["strain_DFT"], q["ci95"]["strain_DFT"], ORANGE, "s", "strain" if i == 0 else None)
    a.set_yticks(range(len(ks)), [k.split("|")[0].replace("_rmse", " RMSE") for k in ks]); a.axvline(0, color=INK, lw=.8); a.set_title(t, fontsize=10); a.set_xlabel("Mean within-pressure Spearman")
ax[0].invert_yaxis(); save(f, "figD_targets.png", 2)

d = J("E014.json")
if d:
    bins = ["0–20", "20–40", "40–60", "60–80", "80–100"]; S = d["secondary"]; f, ax = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for a, c, t in zip(ax[:2], "NL", ("(a) Non-lanthanide", "(b) Lanthanide")):
        for k, l, col, m in (("u_by_bin", "latent distance", BLUE, "o"), ("S_by_bin", "model strain", ORANGE, "s")): a.plot(range(5), [S[c][k][str(b)] for b in range(5)], color=col, marker=m, lw=2, ms=6, label=l)
        a.axhline(0, color=INK, lw=.8); a.set_xticks(range(5), bins); a.set_title(f"{t} (n = {S[c]['n']:,})", fontsize=10); a.set_xlabel("DFT pressure (GPa)"); a.set_ylim(-.25, .9)
    ax[0].set_ylabel("Spearman with |energy error|"); ax[0].legend(loc="upper left")
    Q = J("E014_posthoc.json")["Q4"]; a = ax[2]; a.grid(axis="y", visible=False)
    for i, (s, l, c) in enumerate((("u", "latent distance", BLUE), ("Sf", "model strain", ORANGE), ("u_ens", "ensemble spread", AQUA))):
        v, w = Q["all"]["B"][s], Q["finite u"]["B"][s]; a.plot([v, w], [i, i], color="#cccccc", lw=2, zorder=1); a.plot(v, i, "o", color=c, ms=8, mfc="white", mew=2); a.plot(w, i, "o", color=c, ms=8)
        for x, dy in ((v, -.22), (w, -.22)): a.text(x, i + dy, f"{x:.2f}", ha="center", fontsize=8.5, color=INK)
    a.plot([], [], "o", color=GREY, mfc="white", mew=2, ms=7, label="all 5,000"); a.plot([], [], "o", color=GREY, ms=7, label="without noble gases (3,743)"); a.axvline(0, color=INK, lw=.8)
    a.set_yticks(range(3), ["latent\ndistance", "model\nstrain", "ensemble\nspread"]); a.set_ylim(3.1, -.5); a.set_xlim(-.12, .45); a.set_xlabel("Mean Spearman with |energy error|"); a.set_title("(c) Effect of noble gases (post hoc)", fontsize=10); a.legend(loc="lower right", fontsize=8)
    save(f, "figE_external.png")
d = J("E018.json")
if d:
    f, ax = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True); P = ["50.0", "100.0", "150.0"]
    for a, c, t in zip(ax, "NL", ("(a) Non-lanthanide", "(b) Lanthanide")):
        for k, l, col, m, ls in (("u_lat_max", "latent distance", BLUE, "o", "-"), ("S_iso", "model strain", ORANGE, "s", "-"), ("S", "strain (DFT volumes)", GREY, "^", "--")): a.plot([50, 100, 150], [d[c]["B"]["e"][k][p] for p in P], ls, color=col, marker=m, lw=2, ms=6, label=l)
        a.set_xticks([50, 100, 150]); a.set_ylim(0, .8); a.set_title(f"{t} ({d[c]['n_materials']:,} materials)", fontsize=10); a.set_xlabel("Pressure (GPa)")
    ax[0].set_ylabel("Spearman with |energy error|"); save(f, "figF_lanthanide.png", 3)
