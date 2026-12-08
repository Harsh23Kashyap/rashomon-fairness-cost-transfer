"""AMENDMENT-1 entry point for the sealed extension run, for machines other than the office laptop.

Usage: run_extension_a1.py <out_dir>. Sets the data and toolkit paths from src/paths.py, then calls
main() of the sealed scripts/run_extension.py unchanged (same seal check, settings and outputs).
"""
import importlib.util
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import paths  # noqa: E402

paths.add_toolkit()
import prt.integrity  # noqa: E402,F401  (loaded first, so the sealed runner's absolute sys.path entry is never used)
from src import rashomon  # noqa: E402

paths.apply(rashomon)
spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
run_extension = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_extension)

if __name__ == "__main__":
    run_extension.main(sys.argv[1])
