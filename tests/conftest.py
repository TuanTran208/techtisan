"""Shared pytest fixtures/path setup for the techtisan test suite.

Ensures the repo root is importable so ``import src...`` works regardless of the
directory pytest is invoked from.
"""
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
