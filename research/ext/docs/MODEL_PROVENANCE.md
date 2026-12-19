# Model provenance

| Model | Checkpoint | SHA256 (first 16) | Package | Training data | Precision |
|---|---|---|---|---|---|
| MACE-MP-0 medium | `20231203mace128L1_epoch199model` | 01bfe22100139f42 | mace-torch 0.3.12 | MPtrj | float64 (v9); float32 (E013, E014, E018) |
| MACE-MP-0 small | `2023-12-10-mace-128-L0_energy_epoch-249.model` | 2ddb079cee0e131e | mace-torch 0.3.12 | MPtrj | float32 |
| MACE-MP-0 large | `MACE_MPtrj_2022.9.model` | f80e992b65ab8f88 | mace-torch 0.3.12 | MPtrj | float32 |
| CHGNet | 0.3.0 | packaged with chgnet 0.3.8 | chgnet 0.3.8 | MPtrj | float32 |
| ORB-v3 conservative-inf-omat | `orb_v3_conservative_inf_omat` | not recorded | orb-models 0.7.0 | OMat24 | float32-highest |
| MatterSim v1 5M | `MatterSim-v1.0.0-5M.pth` | not recorded | mattersim 1.2.5 / 1.2.3 | MPtrj, Alexandria, proprietary | accuracy reference only |

- **Check of the new scorer:** on 10 calibration structures, float32 medium predictions match the stored float64 values to about 1e-6 eV/atom.
- **Latent reference:** each model has its own descriptors for the same 5,000 MPtrj frames (seed 20261216), k = 5, same element.
- **Ensemble:** small, medium and large differ in size and training run, not only in random seed. It is not a matched deep ensemble.
- **Shared training data:** every model added in the extension was trained on MPtrj. ORB-v3 is the only scored model trained on other data. It was not run on OpenCSP, because that needs a GPU session.
