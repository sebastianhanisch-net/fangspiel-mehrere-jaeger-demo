"""Gemeinsames: Importpfad, die Netze der Demo und die Mini-Instanz „Gabel“, an der von Hand nachgerechnet wird."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fmj_netz import dodekaeder, netz_aus, nachbarn  # noqa: E402

GABEL = [(0, 1), (1, 2), (2, 3), (1, 4)]


@pytest.fixture
def gabel():
    """Baum mit 5 Stationen: 0-1, 1-2, 2-3, 1-4. Ein Jäger: bester Start 1 oder 2, zwei Runden."""
    return netz_aus(5, GABEL)


@pytest.fixture(scope="session")
def dod():
    return dodekaeder()


@pytest.fixture(scope="session")
def dod_nb(dod):
    return nachbarn(dod)
