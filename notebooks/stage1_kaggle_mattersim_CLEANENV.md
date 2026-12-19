# MatterSim on Kaggle in a clean, separate Python environment

Why: Kaggle's own environment (Python 3.13, PyTorch 2.11) gets a broken mixed numpy when mattersim is
pip-installed into it (`_blas_supports_fpe` AttributeError, persists across restarts). This runs MatterSim
in an isolated Python 3.11 env under /tmp, so Kaggle's packages are never touched.

Before you start: **Session options → Factory reset** (clean slate), keep GPU T4 + Internet ON.

## Cell 1: build the clean environment (≈ 3–5 min, run once)
```
!pip install -q uv
!uv venv /tmp/msenv --python 3.11 -q
!uv pip install --python /tmp/msenv/bin/python -q --index-strategy unsafe-best-match \
    --extra-index-url https://download.pytorch.org/whl/cu121 \
    "torch==2.4.1" "mattersim==1.1.2" "numpy<2" "setuptools<81" pandas "pyarrow>=15"
!/tmp/msenv/bin/python -c "import torch, numpy, mattersim; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), 'numpy', numpy.__version__)"
```
The last line must print `cuda True`.

## Cell 2: save the script to a file
First line of the cell: `%%writefile /kaggle/working/run_mattersim.py`
Then paste the whole of `notebooks/stage1_kaggle_mattersim_FIXED.py` below it.

## Cell 3: run it with the clean Python
```
!/tmp/msenv/bin/python /kaggle/working/run_mattersim.py
```
Outputs land in /kaggle/working as before: `mattersim_v1_5m__calibration.parquet` and `mattersim_v1_5m_run_meta.json`.
If the session stops, run Cells 1 and 3 again: it resumes from the saved parquet.
