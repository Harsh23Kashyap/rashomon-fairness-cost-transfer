# Environment

Fresh machine setup, from the package root:

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

Data: download https://archive.ics.uci.edu/static/public/144/statlog+german+credit+data.zip, unzip it into `../../cache/datasets/uci/144-statlog-german` relative to the package (or any folder named by `GERMAN_DATA_DIR`; AMENDMENT-1.md), and check `shasum -a 256 german.data` gives b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871.

Pinned versions are in pyproject.toml and uv.lock. No GPU, network access or credentials are needed after the download.
