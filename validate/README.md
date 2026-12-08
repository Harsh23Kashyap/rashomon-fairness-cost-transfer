# validate

`validate_extension.py <run_dir> <out_json>`: an independent check of a finished extension run. Standard library only; it does not import src/ or scripts/. It recomputes the primary endpoint and verdict from progress.jsonl and summary.json, checks the seed set, the data sha256, the seal hashes and the receipt, and rejects planted corruptions. It reads german.data from `GERMAN_DATA_DIR`, else from `../../cache/datasets/uci/144-statlog-german` relative to the package (AMENDMENT-1.md).

Run: `python3 validate/validate_extension.py results/extension-1 "$(mktemp -d)/validation.json"`. The saved record is results/extension-validation.json (21 of 21 checks, 7 of 7 corruptions rejected).
