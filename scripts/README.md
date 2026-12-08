# scripts

- `baseline_dev.py`: the development-slice baseline. Writes results/baseline-dev/summary.json, or results/baseline-dev-sexfeature/summary.json with `--sex-feature` (the variant carried forward), so rerunning it replaces the saved record.
- `run_extension.py <out_dir>`: the sealed extension run (17 evaluation seeds, epsilon 0.004). Writes summary.json and progress.jsonl.
- `receipt.py <receipt.json.gz> -- <command ...>`: runs a command and saves a gzip receipt with its command, return code, timing and output. Sealed; it imports the toolkit from this laptop's absolute path.
- `run_extension_a1.py <out_dir>` and `receipt_a1.py`: AMENDMENT-1 entry points that take the data and toolkit folders from src/paths.py (`GERMAN_DATA_DIR`, `PRT_TOOLKIT`, or package-relative defaults), then run the sealed code unchanged. Use these on any machine.

Run from the package folder with `environment/.venv/bin/python`. Use a new output folder each time; never write over results/extension-1.
