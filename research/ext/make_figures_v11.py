"""Version 11 figures. Reads result files only; fits nothing. Run: PYTHONPATH=. .venv/bin/python research/ext/make_figures_v11.py"""
import json, numpy as np
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent; R, F = H / "results", H / "figures"
BLUE, ORANGE, AQUA, YELLOW, GREY, INK = "#257de0", "#f47230", "#00b894", "#f2a600", "#8a8a8a", "#333333"
plt.rcParams.update({"font.size": 10, "legend.fontsize": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999", "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True, "savefig.dpi": 300, "legend.frameon": False})
J = lambda n: json.load(open(R / n)) if (R / n).exists() else None
def save(f, n): f.savefig(F / n, bbox_inches="tight"); plt.close(f); print("wrote", n)
# v11_calibration: coverage by transfer, overall and worst subgroup
d = J("E022.json"); V = [("global | constant", "One width"), ("pressure x chemistry | constant", "By pressure and chemistry"), ("global | u", "Scaled by latent distance"), ("pressure x chemistry | u", "By pressure and chemistry,\nscaled by latent distance")]
f, ax = plt.subplots(1, 3, figsize=(10.5, 2.9), sharey=True, sharex=True)
for a, k, t in zip(ax, ("alexandria", "alexandria -> OpenCSP (E019)", "OpenCSP E014 -> E019 (new systems)"), ("(a) Alexandria → Alexandria", "(b) Alexandria → OpenCSP", "(c) OpenCSP → new OpenCSP systems")):
    for i, (v, _) in enumerate(V):
        q = d[k][v]; a.plot([q["worst_subgroup"], q["coverage"]], [i, i], color="#cccccc", lw=2, zorder=1); a.plot(q["coverage"], i, "o", color=BLUE, ms=8, label="all structures" if i == 0 else None); a.plot(q["worst_subgroup"], i, "s", color=ORANGE, ms=7, label="worst subgroup" if i == 0 else None)
    a.axvline(.9, color=INK, lw=1, ls="--", label="nominal 90%"); a.set_title(t, fontsize=10); a.set_xlabel("Coverage"); a.set_xlim(.15, 1)
ax[0].set_yticks(range(4), [n for _, n in V]); ax[0].invert_yaxis(); f.tight_layout(); f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.55, 1), ncol=3); save(f, "v11_calibration.png")
# v11_guard: recall of severe errors against DFT budget, both prospective datasets
P = [(J("E025.json"), "OpenCSP, new systems"), (J("E024.json"), "OMat24, second dataset")]
if all(p for p, _ in P):
    f, ax = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True); S = [("learned", "PRESSURE-GUARD, learned", BLUE, "-"), ("simple", "PRESSURE-GUARD, simple", AQUA, "-"), ("ens", "ensemble spread", ORANGE, "-"), ("u", "latent distance", YELLOW, "-")]
    for a, (p, t), l in zip(ax, P, "ab"):
        q = p["detection"][f"{p['severe_threshold']:.3g}"]
        for s, n, c, ls in S: r = q[s]["recall"]; b = sorted(map(float, r)); a.plot([0] + b, [0] + [r[str(x)] for x in b], ls, color=c, lw=2, marker="o", ms=4, label=n)
        a.plot([0, .5], [0, .5], ":", color=GREY, lw=1.5, label="random"); a.set_title(f"({l}) {t}: > {p['severe_threshold']:.2g} eV/atom, {q['events']} events", fontsize=10); a.set_xlabel("Share of structures sent to DFT"); a.set_xlim(0, .51); a.set_ylim(0, 1.02)
    ax[0].set_ylabel("Share of severe errors found"); f.tight_layout(); f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.5, 1), ncol=5); save(f, "v11_guard.png")
# v11_cross: recall of severe errors against budget with the cross-architecture signal (E027)
q = J("E027.json")
if q:
    f, ax = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True); S = [("cross1", "cross-model guard", BLUE, "-", "o"), ("het", "disagreement MACE–CHGNet", AQUA, "-", "s"), ("learned", "learned guard", YELLOW, "--", "^"), ("ens", "ensemble spread", ORANGE, "-", "D"), ("u", "latent distance", GREY, "-", "v")]
    for a, k, t, l in zip(ax, ("E025", "E024"), ("OpenCSP, new systems", "OMat24, second dataset"), "ab"):
        for s, n, c, ls, m in S: r = q[k]["recall"][s]; b = sorted(map(float, r)); a.plot([0] + b, [0] + [r[str(x)] for x in b], ls, color=c, lw=2, marker=m, ms=4.5, label=n)
        a.plot([0, .5], [0, .5], ":", color=INK, lw=1.2, label="random"); a.set_title(f"({l}) {t}: > {q[k]['threshold']:.2g} eV/atom, {q[k]['events']} events", fontsize=10); a.set_xlabel("Share of structures sent to DFT"); a.set_xlim(0, .51); a.set_ylim(0, 1.02)
    ax[0].set_ylabel("Share of severe errors found"); f.tight_layout(); f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(.5, 1), ncol=3); save(f, "v11_cross.png")
# v11_accept: large-error rate among accepted structures by pressure (E025 post hoc, E028 secondary)
e = J("E028.json")
if e:
    import pandas as pd
    q0 = J("E027.json"); d = pd.read_parquet(R / "E027_E025_rows.parquet"); te = d[d.set == "test"]; k = int(round(q0["E025"]["accept"]["cross0.5"]["accepted"] * len(te))); a5 = te.nsmallest(k, "cross0.5"); r5 = [(a5[a5.bin == b].e > .5).mean() for b in range(5)]; r8 = e["accept"]["cross0.5"]["by_bin"]; d8 = pd.read_parquet(R / "E028_rows.parquet"); t8 = d8[d8.set == "test"]
    f, ax = plt.subplots(figsize=(6.2, 3.4)); x = np.arange(5); ax.bar(x - .27, [(t8[t8.bin == b].e > .5).mean() for b in range(5)], .25, color="#cfcfcf", label="E028, all structures"); ax.bar(x, r5, .25, color=AQUA, label="E025, accepted"); ax.bar(x + .27, [r8[str(b)][0] / r8[str(b)][1] if str(b) in r8 and r8[str(b)][1] else 0 for b in range(5)], .25, color=BLUE, label="E028, accepted"); ax.axhline(.1, color=INK, ls="--", lw=1, label="10% limit"); ax.set_xticks(x, ["0–20", "20–40", "40–60", "60–80", "80–100"]); ax.set_xlabel("Pressure (GPa)"); ax.set_ylabel("Share of errors > 0.5 eV/atom"); ax.grid(axis="x", visible=False); ax.legend(); f.tight_layout(); save(f, "v11_accept.png")

