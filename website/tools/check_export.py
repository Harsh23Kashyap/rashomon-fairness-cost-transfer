"""Accept an exported seed comparison only if it matches the published data.json exactly. Exit 1 otherwise."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
ROW_KEYS = ("seed", "ratio_opt", "ratio_unif", "delta", "mech_opt_dw", "mech_unif_dw", "opt_excess_within_eps", "f_disagree")


def main(path):
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    exp = json.load(open(path))
    problems = []
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    rows = {r["seed"]: r for r in data["seeds"]}
    for side in ("inspected", "compared"):
        r = exp.get(side) or {}
        src = rows.get(r.get("seed"))
        if src is None:
            problems.append(f"{side}: seed not in data")
            continue
        for k in ROW_KEYS:
            if r.get(k) != src[k]:
                problems.append(f"{side}: field {k} differs from data")
    if not problems:
        expected = rows[exp["inspected"]["seed"]]["delta"] - rows[exp["compared"]["seed"]]["delta"]
        if abs(exp.get("difference_of_deltas", float("nan")) - expected) > 1e-12:
            problems.append("difference_of_deltas does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
