"""offs, apply and ocsp_offsets taken verbatim from v11_analyse.py, which cannot be imported without running an analysis."""
import ast, pickle, numpy as np, pandas as pd
from research.ext.common import *
from research.ext.features import comp
from research.ext.e014_analyse import fit_offsets
_t = ast.parse((EXT / "v11_analyse.py").read_text()); _k = {"rd", "pk", "offs", "apply", "ocsp_offsets"}
exec(compile(ast.Module([n for n in _t.body if (isinstance(n, ast.FunctionDef) and n.name in _k) or (isinstance(n, ast.Assign) and any(getattr(x, "id", "") in _k for x in n.targets))], []), "v11_analyse", "exec"))
