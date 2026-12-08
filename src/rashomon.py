"""Largest-Rashomon-set PPR experiments on UCI German Credit.

Fresh implementation of Algorithm 1 (fairest PPR model) and Algorithm 3 (Gibbs
sampler) from arXiv 2501.15634v1. No code was released with the paper.
"""
import os

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold

CACHE = "../../cache/datasets/uci/144-statlog-german"
GERMAN_SHA256 = "b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871"


def _one_hot(col):
    levels = sorted(set(col))
    return np.array([[v == lv for lv in levels] for v in col], dtype=float)


def _qbins(values, k=5):
    edges = np.quantile(values, np.linspace(0, 1, k + 1)[1:-1])
    return np.searchsorted(edges, values, side="right")


def load_german(path=os.path.join(CACHE, "german.data"), sex_feature=False):
    """Return features X, outcome y (1 = high risk) and group g (1 = female)."""
    rows = [line.split() for line in open(path) if line.strip()]
    a = list(zip(*rows))
    checking, duration, purpose, amount, savings = a[0], np.array(a[1], float), a[3], np.array(a[4], float), a[5]
    status, age, housing, job = a[8], np.array(a[12], float), a[14], a[16]
    y = np.array([int(r[20]) == 2 for r in rows], dtype=int)
    g = np.array([s == "A92" for s in status], dtype=int)
    job3 = ["A172" if j == "A171" else j for j in job]
    blocks = [
        (age >= 25).astype(float)[:, None],
        _one_hot(job3), _one_hot(housing), _one_hot(savings), _one_hot(checking), _one_hot(purpose),
        _one_hot(_qbins(amount)), _one_hot(_qbins(duration)),
    ]
    if sex_feature:
        blocks.append(g.astype(float)[:, None])
    return np.hstack(blocks), y, g


def estimate_p(X, y, seed, folds=5):
    """Held-out-fold probabilities from L2 logistic regression."""
    p = np.empty(len(y))
    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
    for tr, te in skf.split(X, y):
        m = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000).fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
    return p


def ppr_disparity(yhat, g):
    return abs(yhat[g == 1].mean() - yhat[g == 0].mean())


def loss(yhat, f_ref, w):
    """Weighted accuracy loss of yhat relative to f_ref, (theta . W) / N."""
    return float(np.sum(w * (yhat != f_ref)) / len(w))


def fairest_ppr(p, g, eps):
    """Algorithm 1: flip vector theta of minimum PPR disparity with (theta . W) / N <= eps."""
    n = len(p)
    f = (p > 0.5).astype(int)
    w = np.abs(2 * p - 1)
    rate = {k: f[g == k].mean() for k in (0, 1)}
    hi = 1 if rate[1] >= rate[0] else 0
    lo = 1 - hi
    size_hi, size_lo = int(np.sum(g == hi)), int(np.sum(g == lo))
    d0 = rate[hi] - rate[lo]
    idx_a = np.where((g == hi) & (f == 1))[0]
    idx_b = np.where((g == lo) & (f == 0))[0]
    idx_a = idx_a[np.argsort(w[idx_a], kind="stable")]
    idx_b = idx_b[np.argsort(w[idx_b], kind="stable")]
    cum_a = np.concatenate([[0.0], np.cumsum(w[idx_a])])
    cum_b = np.concatenate([[0.0], np.cumsum(w[idx_b])])
    budget = n * eps + 1e-12
    # ties in disparity (to 1e-12) go to the cheaper flip set
    best = (round(abs(d0), 12), 0.0, 0, 0)
    for ka in range(len(cum_a)):
        if cum_a[ka] > budget:
            break
        kb_max = int(np.searchsorted(cum_b, budget - cum_a[ka], side="right")) - 1
        target = (d0 - ka / size_hi) * size_lo
        for kb in {max(0, min(kb_max, int(np.floor(target)))), max(0, min(kb_max, int(np.ceil(target))))}:
            cand = (round(abs(d0 - ka / size_hi - kb / size_lo), 12), cum_a[ka] + cum_b[kb], ka, kb)
            if cand[:2] < best[:2]:
                best = cand
    theta = np.zeros(n, dtype=int)
    theta[idx_a[:best[2]]] = 1
    theta[idx_b[:best[3]]] = 1
    return theta


def gibbs_uniform(p, eps, sweeps, burn_in, thin, seed):
    """Algorithm 3: approximately uniform samples of theta from the largest Rashomon set."""
    rng = np.random.default_rng(seed)
    n = len(p)
    w = np.abs(2 * p - 1).tolist()
    budget = n * eps + 1e-12
    theta = [0] * n
    used = 0.0
    out = []
    for s in range(sweeps):
        order = rng.permutation(n).tolist()
        coins = rng.random(n).tolist()
        for i, c in zip(order, coins):
            room = used - theta[i] * w[i] + w[i] <= budget
            new = 1 if (room and c < 0.5) else 0
            used += (new - theta[i]) * w[i]
            theta[i] = new
        if s >= burn_in and (s - burn_in) % thin == 0:
            out.append(np.array(theta, dtype=np.int8))
    return np.array(out)


def transfer_ratio(theta, p0, p_s):
    """Excess loss of f0 XOR theta against a re-estimated reference, over its nominal loss.

    1.0 means the nominal cost carries over; above 1 means the cost was understated.
    """
    f0, fs = (p0 > 0.5).astype(int), (p_s > 0.5).astype(int)
    w0, ws = np.abs(2 * p0 - 1), np.abs(2 * p_s - 1)
    nominal = loss(f0 ^ theta, f0, w0)
    if nominal == 0:
        return float("nan")
    return (loss(f0 ^ theta, fs, ws) - loss(f0, fs, ws)) / nominal
