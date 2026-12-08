"""Data and toolkit locations without absolute laptop paths (AMENDMENT-1.md).

GERMAN_DATA_DIR names the folder that holds german.data; PRT_TOOLKIT names the toolkit folder.
Without them, both resolve relative to this package: ../../cache/datasets/uci/144-statlog-german
and ../../toolkit, which is the layout on the laptop and in the batch (packages/<slug>/ beside toolkit/).
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
DATA_DIR = os.path.abspath(os.environ.get("GERMAN_DATA_DIR")
                           or os.path.join(ROOT, "cache", "datasets", "uci", "144-statlog-german"))
TOOLKIT = os.path.abspath(os.environ.get("PRT_TOOLKIT") or os.path.join(ROOT, "toolkit"))
GERMAN_DATA = os.path.join(DATA_DIR, "german.data")


def add_toolkit():
    if TOOLKIT not in sys.path:
        sys.path.insert(0, TOOLKIT)


def apply(rashomon):
    """Point the sealed module at DATA_DIR. Only the path changes; the code that reads the file does not."""
    rashomon.CACHE = DATA_DIR
    defaults = list(rashomon.load_german.__defaults__)
    defaults[0] = GERMAN_DATA
    rashomon.load_german.__defaults__ = tuple(defaults)
