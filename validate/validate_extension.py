"""Independent validator for the sealed extension run (results/extension-1).

Reads only raw outputs (summary.json, progress.jsonl, the gzip receipt), PROTOCOL.md values and
the dataset file. Standard library only; it does not import the producer code.

Usage: validate_extension.py <run_dir> <out_json>
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# AMENDMENT-1: GERMAN_DATA_DIR, else ../../cache/datasets/uci/144-statlog-german relative to the package.
DATA = os.path.join(os.path.abspath(os.environ.get("GERMAN_DATA_DIR") or os.path.join(
    os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "uci", "144-statlog-german")), "german.data")
# Values fixed by PROTOCOL.md.
DATA_SHA = "b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871"
EPS = 0.004
EVAL_SEEDS = list(range(1, 18))
DEV_SEEDS = set(range(1001, 1011))
BASE_SEED = 0
GIBBS = {"sweeps": 10000, "burn_in": 500, "thin": 10, "seed": 2}
T_CRIT = 2.12
PRECISION_FLOOR = 0.10
MECH_THRESHOLD = 13
NONZERO = 1e-9
TOL = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(run_dir):
    with open(os.path.join(run_dir, "summary.json")) as fh:
        summary = json.load(fh)
    with open(os.path.join(run_dir, "progress.jsonl")) as fh:
        progress = [json.loads(line) for line in fh if line.strip()]
    return summary, progress


def recompute(rows):
    d = [r["ratio_opt"] - r["ratio_unif"] for r in rows]
    n = len(d)
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
    half = T_CRIT * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if half > PRECISION_FLOOR:
        verdict = "INCONCLUSIVE"
    elif lo > 0:
        verdict = "USEFUL"
    elif -PRECISION_FLOOR <= lo and hi <= PRECISION_FLOOR:
        verdict = "TIE"
    elif hi < 0:
        verdict = "REVERSE"
    else:
        verdict = "INCONCLUSIVE"
    nonzero = sum(abs(x) > NONZERO for x in d)
    return {
        "n_seeds": n,
        "primary_endpoint": mean,
        "delta_sd": sd,
        "half_width": half,
        "delta_ci95": [lo, hi],
        "verdict": verdict,
        "mean_ratio_opt": sum(r["ratio_opt"] for r in rows) / n,
        "mean_ratio_unif": sum(r["ratio_unif"] for r in rows) / n,
        "mech_seeds_opt_gt_unif": sum(r["mech_opt_dw"] > r["mech_unif_dw"] for r in rows),
        "mechanism_supported": sum(r["mech_opt_dw"] > r["mech_unif_dw"] for r in rows) >= MECH_THRESHOLD,
        "opt_within_eps_seeds": sum(bool(r["opt_excess_within_eps"]) for r in rows),
        "seeds_nonzero": nonzero,
        "seeds_positive": sum(x > NONZERO for x in d),
        "seeds_negative": sum(x < -NONZERO for x in d),
        "sign_reading_allowed": nonzero >= 10,
    }


def close(a, b, tol=TOL):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def run_checks(summary, progress):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = summary.get("rows", [])
    prog_rows = [r for r in progress if "seed" in r]
    gibbs_lines = [r for r in progress if r.get("step") == "gibbs"]

    add("settings match protocol", summary.get("eps") == EPS and summary.get("base_seed") == BASE_SEED
        and summary.get("gibbs") == GIBBS and summary.get("eval_seeds") == EVAL_SEEDS,
        f"eps {summary.get('eps')}, base {summary.get('base_seed')}, gibbs {summary.get('gibbs')}")
    seeds = [r["seed"] for r in rows]
    add("row seeds are 1..17 in order, no duplicates", seeds == EVAL_SEEDS, f"seeds {seeds}")
    add("evaluation seeds disjoint from dev slice and base seed",
        not (set(seeds) & (DEV_SEEDS | {BASE_SEED})), "")
    add("progress.jsonl seed rows equal summary rows exactly", prog_rows == rows,
        f"{len(prog_rows)} progress rows against {len(rows)} summary rows")
    expected_samples = (GIBBS["sweeps"] - GIBBS["burn_in"]) // GIBBS["thin"]
    add("Gibbs sample count", len(gibbs_lines) == 1 and gibbs_lines[0].get("samples") == expected_samples,
        f"expected {expected_samples}, got {[g.get('samples') for g in gibbs_lines]}")
    bad = [r["seed"] for r in rows if not close(r["delta"], r["ratio_opt"] - r["ratio_unif"])]
    add("delta = ratio_opt - ratio_unif per seed", not bad, f"mismatched seeds {bad}")
    finite = all(math.isfinite(r[k]) for r in rows for k in ("ratio_opt", "ratio_unif", "delta", "mech_opt_dw", "mech_unif_dw"))
    add("all per-seed values finite", finite, "")
    add("f_disagree within 0..1000", all(0 <= r["f_disagree"] <= 1000 for r in rows), "")
    add("bayes_opt_s_disparity within [0, 1]", all(0 <= r["bayes_opt_s_disparity"] <= 1 for r in rows), "")

    if not rows:
        add("rows present", False, "no rows")
        return checks, {}
    rc = recompute(rows)
    for key in ("mean_ratio_opt", "mean_ratio_unif"):
        add(f"{key} recomputed", close(rc[key], summary.get(key, float("nan"))),
            f"recomputed {rc[key]!r}, reported {summary.get(key)!r}")
    add("mean_delta recomputed", close(rc["primary_endpoint"], summary.get("mean_delta", float("nan"))),
        f"recomputed {rc['primary_endpoint']!r}, reported {summary.get('mean_delta')!r}")
    ci = summary.get("delta_ci95", [float("nan")] * 2)
    add("delta_ci95 recomputed (t 2.12, 16 df)", close(rc["delta_ci95"][0], ci[0]) and close(rc["delta_ci95"][1], ci[1]),
        f"recomputed {rc['delta_ci95']}, reported {ci}")
    add("mech_seeds_opt_gt_unif recomputed", rc["mech_seeds_opt_gt_unif"] == summary.get("mech_seeds_opt_gt_unif"),
        f"recomputed {rc['mech_seeds_opt_gt_unif']}, reported {summary.get('mech_seeds_opt_gt_unif')}")
    add("opt_within_eps_seeds recomputed", rc["opt_within_eps_seeds"] == summary.get("opt_within_eps_seeds"),
        f"recomputed {rc['opt_within_eps_seeds']}, reported {summary.get('opt_within_eps_seeds')}")
    add("fairest nominal loss within eps", 0 <= summary.get("fairest_nominal_loss", 1) <= EPS,
        f"{summary.get('fairest_nominal_loss')} against {EPS}")
    add("fairest disparity not above Bayes-optimal disparity",
        summary.get("fairest_disparity", 1) <= summary.get("bayes_opt_disparity", 0), "")
    add("fairest_flips is a positive count within N", 0 < summary.get("fairest_flips", 0) <= 1000,
        f"{summary.get('fairest_flips')}")
    return checks, rc


def main(run_dir, out_json):
    summary, progress = load(run_dir)
    checks, rc = run_checks(summary, progress)

    extra = []
    extra.append({"name": "german.data sha256 matches PROTOCOL.md", "ok": sha(DATA) == DATA_SHA, "detail": DATA})
    with open(os.path.join(PKG, "results", "freeze.json")) as fh:
        frozen = json.load(fh)["files"]
    changed = [f for f, h in frozen.items() if sha(os.path.join(PKG, f)) != h]
    extra.append({"name": "sealed files unchanged since freeze", "ok": not changed, "detail": f"changed {changed}"})
    receipt_path = run_dir.rstrip("/") + ".receipt.json.gz"
    if os.path.exists(receipt_path):
        rec = json.load(gzip.open(receipt_path))
        printed = json.loads(rec["stdout"])
        same = printed == {k: v for k, v in summary.items() if k != "rows"}
        extra.append({"name": "receipt exit 0 and printed summary equals summary.json", "ok": rec["returncode"] == 0 and same,
                      "detail": f"returncode {rec['returncode']}"})
    else:
        extra.append({"name": "receipt present", "ok": False, "detail": receipt_path})
    checks = checks + extra

    def corrupt(fn):
        s, p = copy.deepcopy(summary), copy.deepcopy(progress)
        fn(s, p)
        c, _ = run_checks(s, p)
        return not all(x["ok"] for x in c)

    def reorder(s, p):
        s["rows"][0], s["rows"][1] = s["rows"][1], s["rows"][0]

    def score_change(s, p):
        s["rows"][4]["ratio_opt"] += 0.01
        s["rows"][4]["delta"] += 0.01

    def membership(s, p):
        s["rows"][-1]["seed"] = 18

    def drop_row(s, p):
        s["rows"].pop(3)

    def label_flip(s, p):
        s["rows"][0]["opt_excess_within_eps"] = not s["rows"][0]["opt_excess_within_eps"]

    def mech_flip(s, p):
        r = s["rows"][2]
        r["mech_opt_dw"], r["mech_unif_dw"] = r["mech_unif_dw"], r["mech_opt_dw"]

    def progress_edit(s, p):
        p[2]["ratio_unif"] += 1e-6

    tests = [("swap two seed rows (reorder)", reorder), ("change one ratio_opt and its delta (score change)", score_change),
             ("replace seed 17 with 18 (membership change)", membership), ("drop one seed row (membership change)", drop_row),
             ("flip one opt_excess_within_eps (label flip)", label_flip), ("swap mech_opt and mech_unif in one row (label flip)", mech_flip),
             ("edit one progress.jsonl value", progress_edit)]
    corruption = [{"name": n, "rejected": corrupt(f)} for n, f in tests]

    inputs = {os.path.relpath(os.path.join(run_dir, f), PKG): sha(os.path.join(run_dir, f)) for f in ("summary.json", "progress.jsonl")}
    if os.path.exists(receipt_path):
        inputs[os.path.relpath(receipt_path, PKG)] = sha(receipt_path)
    inputs["PROTOCOL.md"] = sha(os.path.join(PKG, "PROTOCOL.md"))
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption)
    record = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed, "checks": checks,
              "corruption_tests": corruption, "recomputed": rc,
              "not_checked": ["p0, p_s, theta* and the 950 Gibbs samples are not saved by the runner, so per-seed ratios are "
                              "checked for internal identities only, not recomputed from the data."]}
    with open(out_json, "x") as fh:
        json.dump(record, fh, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "unrejected": [t["name"] for t in corruption if not t["rejected"]],
                      "primary_endpoint": rc.get("primary_endpoint"), "verdict": rc.get("verdict")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
