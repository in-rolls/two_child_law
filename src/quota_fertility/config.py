"""Shared paths, estimands, and exhibit settings."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABS = ROOT / "tabs"
FIGS = ROOT / "figs"
DERIVED = ROOT / "data/derived"
OUTCOMES = {
    "age": ("Candidate age", "Years"),
    "pre": ("Children before cutoff", "Children"),
    "post": ("Children after cutoff", "Children"),
    "total": ("Total recorded children", "Children"),
}
COLORS = {0: "#62676d", 1: "#156b87"}
SEED = 20261013
BOOTSTRAPS = 9999
