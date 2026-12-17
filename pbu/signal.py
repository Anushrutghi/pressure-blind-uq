"""Compression-novelty signal δ (definitions.md §6, frozen primary settings)."""
import numpy as np

PRIMARY = {"q_percentile": 1.0, "radius_A": 6.0, "min_pair_samples": 50, "fallback_factor": 0.9}


def _covalent_radius(z):
    from ase.data import covalent_radii
    return float(covalent_radii[z])


def pair_key(z1, z2):
    return (int(min(z1, z2)), int(max(z1, z2)))


def q_reference(pair_distances, settings=PRIMARY):
    """pair_distances: dict pair_key -> 1D array of distances (< radius) from a training set.
    Returns dict pair_key -> (q_ab, n_samples)."""
    out = {}
    for k, d in pair_distances.items():
        d = np.asarray(d)
        d = d[d < settings["radius_A"]]
        if len(d) >= settings["min_pair_samples"]:
            out[k] = (float(np.percentile(d, settings["q_percentile"])), len(d))
    return out


def q_lookup(q_ref, z1, z2, settings=PRIMARY):
    k = pair_key(z1, z2)
    if k in q_ref:
        return q_ref[k][0], False
    return settings["fallback_factor"] * (_covalent_radius(z1) + _covalent_radius(z2)), True


def delta(atoms, q_ref, settings=PRIMARY):
    """Per-atom shortfall δ_i = max_j max(0, 1 - d_ij / q_ab) over neighbours within radius.
    Returns (delta_per_atom, delta_max, delta_mean, used_fallback_any)."""
    from ase.neighborlist import neighbor_list
    i, j, d = neighbor_list("ijd", atoms, settings["radius_A"])
    Z = atoms.numbers
    di = np.zeros(len(atoms))
    fb_any = False
    cache = {}
    for a, b, dist in zip(i, j, d):
        k = pair_key(Z[a], Z[b])
        if k not in cache:
            cache[k] = q_lookup(q_ref, Z[a], Z[b], settings)
        q, fb = cache[k]
        fb_any |= fb
        s = max(0.0, 1.0 - dist / q)
        if s > di[a]:
            di[a] = s
    return di, float(di.max() if len(di) else 0.0), float(di.mean() if len(di) else 0.0), fb_any
