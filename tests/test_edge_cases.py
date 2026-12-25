"""Randfälle: eine und zwei Stationen, mehr Jäger als Stationen, getrenntes Netz, Start im Fang, ungültige Stationswahl."""

import pytest

import fmj_constants as C
import fmj_evaluation as ev
from fmj_loeser import Loesung, fangzeit, jaegerzahl
from fmj_netz import netz_aus, pfad
from fmj_partie import verlauf


def test_one_station_hunter_covers_it():
    lo = Loesung((1, []), 1)
    assert lo.fangzeit() == 0 and lo.start() == (0,)
    staende = verlauf(lo, 5)
    assert len(staende) == 1 and staende[0].gefangen


def test_two_stations_caught_in_one_round():
    assert fangzeit(pfad(2), 1) == 1
    assert fangzeit(pfad(2), 2) == 0


def test_more_hunters_than_stations():
    lo = Loesung(pfad(2), 3)
    assert lo.fangzeit() == 0 and len(set(lo.start())) == 2
    assert verlauf(lo, 5)[0].gefangen


def test_disconnected_network_needs_one_hunter_per_part():
    netz = netz_aus(4, [(0, 1), (2, 3)])
    assert fangzeit(netz, 1) is None
    assert jaegerzahl(netz) == (2, 1)


def test_jaegerzahl_gives_up():
    assert jaegerzahl(netz_aus(6, [(0, 1)]), k_max=2) == (None, None)


def test_station_without_street_blocks_the_hunter():
    netz = netz_aus(3, [(0, 1)])
    assert fangzeit(netz, 1) is None
    assert verlauf(Loesung(netz, 1), 3)[-1].gefangen is False


def test_free_neighbours_of_an_isolated_station_are_none():
    netz = netz_aus(3, [(0, 1)])
    assert ev.freie_nachbarn(netz, 2, (0, 1)) == ()
    assert ev.verdict_warum((), False, False)[0] == "warning"


@pytest.mark.parametrize("plan", list(C.NETZ_NAMEN))
def test_every_plan_is_connected_and_at_most_twenty_stations(plan):
    netz = ev.netz_fuer(plan)
    assert netz[0] <= C.MAX_STATIONEN
    lo = Loesung(netz, 1)
    assert all(d is not None for zeile in lo.abstand for d in zeile)
    assert len(ev.positionen(plan)) == netz[0]


def test_unknown_plan_is_an_error():
    with pytest.raises(ValueError):
        ev.netz_fuer("unsinn")


def test_slider_maximum_stays_fast():
    """Teuerster Regler-Rand (3 Jäger, 20 Stationen): weit unter einer Sekunde; die Schranke ist grosszügig gegen Last."""
    import time

    start = time.perf_counter()
    lo = Loesung(ev.netz_fuer(C.DODEKAEDER), C.JAEGER_MAX)
    lo.start()
    assert lo.fangzeit() == 3
    assert time.perf_counter() - start < 30
    assert lo.feld.nbytes == 20 ** 4 * 2                                    # 320 kB Rangfeld


def test_same_result_in_a_fresh_process_with_another_hash_seed():
    import os
    import subprocess
    import sys
    from pathlib import Path

    code = ("import fmj_evaluation as ev; from fmj_loeser import Loesung; from fmj_partie import verlauf;"
            "print([verlauf(Loesung(ev.netz_fuer(p), k), 10) for p in ('dodekaeder', 'gesperrt', 'beispiel', 'gitter') for k in (1, 2, 3)])")
    wurzel = str(Path(__file__).resolve().parent.parent)
    ausgaben = [subprocess.run([sys.executable, "-c", code], cwd=wurzel, env={**os.environ, "PYTHONHASHSEED": seed}, capture_output=True,
                               text=True, check=True, stdin=subprocess.DEVNULL, timeout=120).stdout for seed in ("1", "2")]
    assert ausgaben[0] == ausgaben[1] and ausgaben[0].startswith("[(")
