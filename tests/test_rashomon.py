import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import rashomon as r  # noqa: E402


def _toy(seed=0, n=200):
    rng = np.random.default_rng(seed)
    g = (rng.random(n) < 0.4).astype(int)
    p = np.clip(rng.random(n) * 0.8 + 0.1 + 0.15 * g, 0.01, 0.99)
    return p, g


def _brute_force(p, g, eps):
    """Exhaustive search over prefix counts, independent of the incremental search."""
    f = (p > 0.5).astype(int)
    w = np.abs(2 * p - 1)
    best = abs(f[g == 1].mean() - f[g == 0].mean())
    hi = 1 if f[g == 1].mean() >= f[g == 0].mean() else 0
    a = np.where((g == hi) & (f == 1))[0]
    b = np.where((g != hi) & (f == 0))[0]
    a, b = a[np.argsort(w[a])], b[np.argsort(w[b])]
    for ka in range(len(a) + 1):
        for kb in range(len(b) + 1):
            if w[a[:ka]].sum() + w[b[:kb]].sum() <= len(p) * eps + 1e-12:
                th = np.zeros(len(p), dtype=int)
                th[a[:ka]] = 1
                th[b[:kb]] = 1
                best = min(best, r.ppr_disparity(f ^ th, g))
    return best


@pytest.mark.parametrize("eps", [0.0, 0.002, 0.01, 0.05])
def test_fairest_matches_brute_force_and_budget(eps):
    p, g = _toy()
    th = r.fairest_ppr(p, g, eps)
    f = (p > 0.5).astype(int)
    assert th @ np.abs(2 * p - 1) / len(p) <= eps + 1e-12
    assert r.ppr_disparity(f ^ th, g) == pytest.approx(_brute_force(p, g, eps), abs=1e-12)


def test_gibbs_stays_in_set_and_moves():
    p, _ = _toy(1)
    eps = 0.01
    s = r.gibbs_uniform(p, eps, sweeps=60, burn_in=10, thin=5, seed=0)
    w = np.abs(2 * p - 1)
    assert len(s) == 10
    assert np.all(s @ w / len(p) <= eps + 1e-9)
    assert len({x.tobytes() for x in s}) > 1


def test_transfer_ratio_is_one_without_reestimation_noise():
    p, g = _toy(2)
    th = r.fairest_ppr(p, g, 0.02)
    assert r.transfer_ratio(th, p, p) == pytest.approx(1.0)


def test_german_counts_match_paper():
    X, y, g = r.load_german(sex_feature=True)
    assert (len(y), int(g.sum())) == (1000, 310)
    assert y[g == 1].mean() == pytest.approx(0.352, abs=5e-4)
    assert y[g == 0].mean() == pytest.approx(0.277, abs=5e-4)


def test_runner_refuses_existing_out_dir(tmp_path):
    import subprocess
    out = tmp_path / "exists"
    out.mkdir()
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), str(out)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
