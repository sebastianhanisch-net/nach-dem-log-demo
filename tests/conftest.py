"""Gemeinsame Fixtures: Projektordner auf den Pfad, ein Labyrinth mit einem kleinen Zufallslog."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ndl_kern as K  # noqa: E402


@pytest.fixture(scope="session")
def inst():
    return K.labyrinth(521)


@pytest.fixture(scope="session")
def log(inst):
    return K.log_daten(inst, "zufall", 500)
