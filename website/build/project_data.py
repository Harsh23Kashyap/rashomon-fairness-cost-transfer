"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


SUMMARY_KEYS = ("eps", "fairest_flips", "fairest_disparity", "fairest_nominal_loss", "mean_ratio_opt", "mean_ratio_unif",
                "mean_delta", "delta_ci95", "mech_seeds_opt_gt_unif", "opt_within_eps_seeds")
ROW_KEYS = ("seed", "ratio_opt", "ratio_unif", "delta", "mech_opt_dw", "mech_unif_dw", "opt_excess_within_eps", "f_disagree")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    summary = json.load(open(os.path.join(PKG, "results", "extension-1", "summary.json")))
    data["summary"] = {k: summary[k] for k in SUMMARY_KEYS}
    data["seeds"] = [{k: r[k] for k in ROW_KEYS} for r in summary["rows"]]
    data["summary_sha256"] = sha256(os.path.join(PKG, "results", "extension-1", "summary.json"))
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
