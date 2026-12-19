"""Joins the version 11 sections into v11/MANUSCRIPT_V11.md and checks numbering, citations, figures and leftovers. Stops on any problem."""
import re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent; V = H / "v11"; rd = lambda n: (V / n).read_text().strip()
b, b7 = rd("B_settled.md").split("# 7. Calibration under shift"); cap = "\n\n![](../../figures/v11_calibration.png)\n**Figure 1.** Coverage of nominal 90% intervals over all structures and in the worst subgroup, within a dataset and after transfer (E022, exploratory).\n\n"
b7 = "# 7. Calibration under shift" + b7; i = b7.index("- **Average coverage hides"); b7 = b7[:i].rstrip() + cap + b7[i:]
front = f'---\ntitle: "{rd("TITLE.txt")}"\nauthors: "Anushrut Ghimire"\naffiliation: "Independent researcher"\ndate: "December 2026 · Preprint, version 11 · Code: <a href=\'https://github.com/Anushrutghi/pressure-blind-uq\'>github.com/Anushrutghi/pressure-blind-uq</a>"\nkeywords: "universal machine-learned interatomic potentials · uncertainty quantification · high-pressure materials science · distribution shift · model disagreement · prospective validation"\n---\n\n::: abstract\n{rd("ABSTRACT.md")}\n:::\n'
refs = (H / "REVISED_MANUSCRIPT.md").read_text(); refs = refs[refs.index("# References"):].strip() + "\n31. M. Kellner, T. Hansen, T. Bligaard, K. W. Jacobsen, M. Ceriotti. Errors that matter: Uncertainty-aware universal machine-learning potentials calibrated on experiments. arXiv:2604.24607 (2026).\n32. I. Gibbs, E. Candès. Adaptive conformal inference under distribution shift. arXiv:2106.00170 (2021).\n33. N. M. Chtchelkatchev, M. V. Magnitskaya, R. E. Ryltsev. Adaptive fine-tuning of foundation models for crystal structure prediction: Discovery of high-pressure phases in the CaFeNi system. arXiv:2606.30870 (2026).\n"
t = "\n\n".join([front, rd("A_front.md"), b.strip(), rd("B2_shift.md"), b7.strip(), rd("C_benchmark.md"), rd("D_framework.md"), rd("E_swap.md"), rd("F_discussion.md"), rd("G_end.md"), rd("H_conclusion.md"), "# Supplementary Information\n\nA separate file contains full results and protocols of all experiments, including negative ones, and the supplements of earlier versions.", refs]) + "\n"
err = []
sec = [int(x) for x in re.findall(r"^# (\d+)\. ", t, re.M)]; tb = [int(x) for x in re.findall(r"^\*\*Table (\d+)\.\*\*", t, re.M)]; fg = [int(x) for x in re.findall(r"^\*\*Figure (\d+)\.\*\*", t, re.M)]
for n, s in (("sections", sec), ("tables", tb), ("figures", fg)):
    if s != list(range(1, len(s) + 1)): err.append(f"{n} out of order: {s}")
body, rl = t[:t.index("# References")], t[t.index("# References"):]; nr = [int(x) for x in re.findall(r"^(\d+)\. ", rl, re.M)]; cited = set()
for m in re.findall(r"(?<![\d\w%.])\[(\d{1,2}(?:[,–] ?\d{1,2})*)\](?!\()", body):
    for p in re.split(r", ?", m): a = [int(q) for q in p.split("–")]; cited |= set(range(a[0], a[-1] + 1))
if nr != list(range(1, len(nr) + 1)): err.append(f"reference list: {nr}")
if set(nr) - cited: err.append(f"never cited: {sorted(set(nr) - cited)}")
if cited - set(nr): err.append(f"cited but missing: {sorted(cited - set(nr))}")
for k, s in (("Table", tb), ("Section", sec)):
    for x in re.findall(k + r"s? (\d+)", body):
        if int(x) not in s: err.append(f"{k} {x} does not exist")
for f in re.findall(r"!\[\]\(([^)]+)\)", t):
    if not (V / f).resolve().exists(): err.append("missing figure " + f)
for w in ("see E0", "TODO", "XX", "2603.12183"):
    if w in t: err.append("leftover: " + w)
if err: print("\n".join(err)); sys.exit(1)
(V / "MANUSCRIPT_V11.md").write_text(t); print("ok: sections", len(sec), "tables", len(tb), "figures", len(fg), "references", len(nr), "words", len(body.split()))
