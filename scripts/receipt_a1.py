"""AMENDMENT-1 copy of scripts/receipt.py with the toolkit found through src/paths.py.

Usage: receipt_a1.py <receipt path> -- <command...>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import paths  # noqa: E402

paths.add_toolkit()
from prt.integrity import run_with_receipt  # noqa: E402

path, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
rec = run_with_receipt(cmd, path, timeout=3000)
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
