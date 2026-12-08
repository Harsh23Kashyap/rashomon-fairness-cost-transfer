"""Run one command under a gzip receipt: receipt.py <receipt path> -- <command...>."""
import sys

sys.path.insert(0, "../../toolkit")
from prt.integrity import run_with_receipt  # noqa: E402

path, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
rec = run_with_receipt(cmd, path, timeout=3000)
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
