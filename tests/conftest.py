"""AMENDMENT-1: point the sealed src/rashomon.py at the data folder from src/paths.py before the tests import it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import paths, rashomon  # noqa: E402

paths.add_toolkit()
paths.apply(rashomon)
