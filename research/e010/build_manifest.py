"""E010 (user name: E007 confirmation) — dataset selection manifest. Reads identifiers and composition ONLY;
never reads or stores DFT energies. Output: research/e010/manifest.csv and overlap stats JSON."""
import bz2, json, hashlib, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pbu.splits import load_assignment
ROOT = Path(__file__).resolve().parents[2]; W = ROOT / "data/raw/wbm_matpes"
LAN = {"La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu"}
asg = load_assignment(); rows = []
for f in sorted(W.glob("matpes_P*_test_00000.json.bz2")):
    for e in json.load(bz2.open(f, "rt"))["entries"]:
        d = e["data"]; cs = "-".join(sorted(d["elements"]))
        rows.append(dict(key=f"{d['mat_id']}@{int(float(d['pressure_GPa']))}", mat_id=d["mat_id"], chemsys=cs,
                         p=float(d["pressure_GPa"]), nsites=int(d["nsites"]), split=asg.get(cs, "absent"),
                         lanthanide=bool(LAN & set(d["elements"]))))
m = pd.DataFrame(rows)
sel = m[m.split == "calibration"].sort_values(["p", "mat_id"]).reset_index(drop=True)
e005 = pd.read_parquet(ROOT / "research/results/wbm/wbm_test_mace.parquet", columns=["key", "mat_id", "chemsys"])
alex = pd.read_pickle(ROOT / "data/processed/alex_pressure_records.pkl")
alex_cal_mat = {r.mat_id for r in alex if asg[r.chemsys] == "calibration"}
alex_all_mat = {r.mat_id for r in alex}
stats = dict(
    wbm_total=len(m), by_split=m.split.value_counts().to_dict(), selected=len(sel),
    selected_by_pressure=sel.p.value_counts().sort_index().to_dict(),
    selected_materials=int(sel.mat_id.nunique()), selected_chemsys=int(sel.chemsys.nunique()),
    lanthanide_fraction=float(sel.lanthanide.mean()), lanthanide_n=int(sel.lanthanide.sum()),
    overlap_with_E005={"keys": int(len(set(sel.key) & set(e005.key))), "mat_ids": int(len(set(sel.mat_id) & set(e005.mat_id))),
                       "chemsys": int(len(set(sel.chemsys) & set(e005.chemsys)))},
    duplicate_keys=int(sel.key.duplicated().sum()),
    materials_in_alexandria_calibration=int(sel.mat_id.isin(alex_cal_mat).sum()),
    materials_in_alexandria_any_split=int(sel.mat_id.isin(alex_all_mat).sum()),
    materials_in_alexandria_noncal_split=int((sel.mat_id.isin(alex_all_mat) & ~sel.mat_id.isin(alex_cal_mat)).sum()))
sel.to_csv(ROOT / "research/e010/manifest.csv", index=False)
stats["manifest_sha256"] = hashlib.sha256((ROOT / "research/e010/manifest.csv").read_bytes()).hexdigest()
json.dump(stats, open(ROOT / "research/e010/manifest_stats.json", "w"), indent=1, default=str)
print(json.dumps(stats, indent=1, default=str))
