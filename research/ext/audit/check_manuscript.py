"""Compares the numbers printed in the version 11 manuscript with the result files. Run: python research/ext/audit/check_manuscript.py (needs pandas, pyarrow)"""
import json, re, sys, pathlib, numpy as np, pandas as pd
X = pathlib.Path(__file__).resolve().parents[1]; R = X / "results"; J = lambda n: json.load(open(R / f"{n}.json")); t = (X / "manuscript/v11/MANUSCRIPT_V11.md").read_text().replace("−", "-").replace("**", ""); bad, n = [], 0
body = t[:t.index("# References")]; rows = {}; cur = None
for l in body.splitlines():
    m = re.match(r"Table (\d+)\. ", l)
    if m: cur = int(m[1]); rows[cur] = []
    elif cur and l.startswith("|") and not l.startswith("|---"): rows[cur].append([c.strip() for c in l.strip("|").split("|")])
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])[-+]?\d[\d,]*\.?\d*", s)]
dp = lambda s: [len(x.split(".")[1]) if "." in x else 0 for x in re.findall(r"(?<![\w.])[-+]?\d[\d,]*\.?\d*", s)]
def eq(w, cell, vals):
    """each printed number equals the stored value after rounding to the printed precision (half a unit plus float tolerance)"""
    global n
    v, d = num(cell), dp(cell)
    for a, p, b in zip(v, d, vals):
        n += 1
        if abs(a - b) > .5 * 10 ** -p + 1e-6: bad.append(f"{w}: printed {a}, stored {b:.5f}")
    if len(v) < len(vals): bad.append(f"{w}: {len(vals)} values expected, cell '{cell}'")
def dec(tb, D, pct=()):
    for r in rows[tb][1:]:
        k = r[0]; q = D[k]; c = r[-2]
        if q["estimate"] is None: continue
        if k in pct: eq(f"T{tb} {k}", c.replace("%", ""), [100 * q["estimate"], 100 * (q.get("upper_adj") if q.get("upper_adj") is not None else q["lower_adj"])])
        else: eq(f"T{tb} {k}", c, [q["estimate"], *q["ci_adj"]])
        if not r[-1].startswith(q["verdict"]) and not (k == "G5"): bad.append(f"T{tb} {k}: verdict {r[-1]} / {q['verdict']}")
e14, e19, e24, e25, e26, e27, e28, e23, e22 = (J(x) for x in ("E014", "E019", "E024", "E025", "E026", "E027", "E028", "E023", "E022"))
dec(4, e14["decisions"]); dec(5, e19["decisions"]); dec(11, {**e24["decisions"], **e25["decisions"]}, ("G6",)); dec(13, e27["decisions"], ("H8", "H9")); dec(14, e28["decisions"], ("K1", "K2")); dec(15, e26["decisions"])
K7 = [("alexandria", "global | constant"), ("alexandria", "pressure x chemistry | constant"), ("alexandria", "pressure | u"), ("alexandria -> OpenCSP (E019)", "global | constant"), ("alexandria -> OpenCSP (E019)", "pressure x chemistry | constant"), ("alexandria -> OpenCSP (E019)", "chemistry | u"), ("OpenCSP E014 -> E019 (new systems)", "global | constant"), ("OpenCSP E014 -> E019 (new systems)", "missing element | ens")]
for r, (a, b) in zip(rows[7][1:], K7): q = e22[a][b]; [eq(f"T7 {a} {b}", c, [v]) for c, v in zip(r[2:], (q["coverage"], q["worst_subgroup"], q["median_halfwidth"]))]
M8 = {"Ensemble": "ensemble energy spread", "Pressure spread": "pressure spread", "Latent distance, mean": "latent distance, mean", "Latent distance, max": "latent distance, max", "Mahalanobis": "Mahalanobis, max", "Force disagreement, largest": "largest atomic force disagreement", "Force disagreement, mean": "mean atomic force disagreement", "Model force": "model force size", "Model pressure": "model pressure"}; b = e23["benchmark"]; e19d = J("E019_disagreement")
for r in rows[8][1:]:
    if r[0].startswith("Cross"): q = b["E014"]["MACE-CHGNet disagreement, aligned"]; eq("T8 cross S1", r[1], [q["B_covered"], *q["ci_covered"]]); eq("T8", r[2], [q["recall10_covered"]]); eq("T8 cross S2", r[3], [e19d["B_covered"], *e19d["ci95"]]); eq("T8", r[4], [e19d["recall10_covered"]]); continue
    k = next(v for a, v in M8.items() if r[0].startswith(a))
    for s, i in (("E014", 1), ("E019", 3)):
        if k in b[s]: eq(f"T8 {k} {s}", r[i], [b[s][k]["B_covered"]]); eq(f"T8 {k} {s} recall", r[i + 1], [b[s][k]["recall10_covered"]])
M9 = {"All": "all", "No missing element": "no missing element", "Missing element": "missing element", "Noble gas": "noble gas", "Lanthanide": "lanthanide", "Transition metal": "transition metal", "Oxide or halide": "oxide or halide"}
for r in rows[9][1:]: q = e23["chemistry"][M9[r[0]]]; eq("T9 n", r[1], [q["n"]]); eq("T9 med", r[2], [q["median_e"]]); eq("T9 sev " + r[0], r[3].replace("%", ""), [100 * q["severe"]]); (r[0] != "Missing element") and eq("T9 u " + r[0], r[4], [q["u"]]); eq("T9 ens " + r[0], r[5], [q["ens"]])
M10 = {"Random": "random", "Model pressure": "model pressure", "Force disagreement, largest atom": "largest atomic force disagreement", "Ensemble spread": "ensemble spread", "Latent distance": "latent distance", "Missing element, then ensemble spread": "flag, then ensemble"}
for r in rows[10][1:]: q = e23["100 of 1000"][M10[r[0]]]; eq("T10 " + r[0], r[1], [q["severe_found"]]); eq("T10 left " + r[0], r[2].replace("%", ""), [100 * q["large_left"]]); eq("T10 MAE " + r[0], r[3], [q["MAE_left"]])
M12 = {"Learned guard": "learned", "Simple guard": "simple", "Ensemble spread": "ens", "Latent distance, maximum": "u", "Model strain": "S"}
for r in rows[12][1:]:
    for e, i in ((e25, 1), (e24, 3)):
        q = e["detection"][f"{e['severe_threshold']:.3g}"].get(M12[r[0]])
        if q: eq(f"T12 {r[0]}", r[i], [q["recall"]["0.1"]]); eq(f"T12 {r[0]}", r[i + 1], [q["recall"]["0.2"]])
c = e28["accept"]["cross0.5"]; a5, a4 = e27["E025"], e27["E024"]
S = {"it found 52% of severe errors": 100 * a5["recall"]["het"]["0.1"], "and 52% on OMat24": 100 * a4["recall"]["het"]["0.1"], "against 24% and": 100 * a5["recall"]["ens"]["0.1"], "and 41% for a three-member": 100 * a4["recall"]["ens"]["0.1"], "It accepted 61% of them": 100 * c["accepted"], "them; 4.8% of the accepted": 100 * c["rate"], "against 25% in the whole sample, and 3": 100 * e28["base_rate"], "and 3 of 349": c["severe"], "among the 1,817 accepted": c["n"], "ranks errors at 0.58 and": a5["B"]["het"], "ensemble at 0.25. Its": a5["B"]["ens"], "errors is 0.91 against": a5["AUROC"]["het"], "against 0.66. It needs": a5["AUROC"]["ens"], "guard accepted 72% of": 100 * a5["accept"]["cross0.5"]["accepted"], "contain 24 of the 353": a5["accept"]["cross0.5"]["severe_in_accepted"], "accepted 99.9% of the": 100 * a4["accept"]["cross0.5"]["accepted"], "disagreement, accepts 32%": 100 * e28["accept"]["learned0.5"]["accepted"], "simple guard 23%, at": 100 * e28["accept"]["simple0.5"]["accepted"], "guard finds 59% of severe": 100 * a5["recall"]["cross1"]["0.1"], "it finds 49%, less": 100 * a4["recall"]["cross1"]["0.1"], "and 8.9% at 80": 100 * c["by_bin"]["4"][0] / c["by_bin"]["4"][1], "It is 12.5% for accepted": 100 * c["by_flag"]["True"][0] / c["by_flag"]["True"][1], "fell from 0.60 to": e26["MAE"]["mp_trained"], "to 0.22 eV/atom. Structures": e26["MAE"]["omat_trained"], "after about 1,650 further": round(e28["n_cal"] / c["accepted"], -1)}
flat = re.sub(r"\s+", " ", body)
for s, v in S.items():
    if s not in flat: bad.append("sentence not found: " + s); continue
    eq("text: " + s, re.search(r"\d[\d,]*\.?\d*(?=%? ?)", s)[0] if not s.startswith("against 25") else "25", [v])
M = {k: pd.read_csv(R / f"{k}_manifest.csv", keep_default_na=False) for k in ("E014", "E019", "E024", "E025", "E028")}; W = {k: pd.read_parquet(R / f"{k}_rows.parquet") for k in ("E024", "E025", "E028")}
for k, v in {"9,500 (5,000 test)": (len(M["E014"]), (M["E014"].set == "test").sum()), "3,500 (3,000 test)": (len(M["E025"]), (M["E025"].set == "test").sum()), "4,000 (3,000 test)": (len(M["E028"]), (M["E028"].set == "test").sum()), "6,500 (4,000 test)": (len(M["E024"]), (M["E024"].set == "test").sum()), "3,924 test structures were analysed": ((W["E024"].set == "test").sum(),)}.items():
    if k not in flat: bad.append("count not found: " + k)
    else: eq("count " + k, k, list(map(float, v)))
print(n, "numbers compared;", len(bad), "problems"); print("\n".join(bad)); sys.exit(bool(bad))
