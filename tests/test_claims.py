"""Jede Zahl der README und der App, neu gerechnet (exakt, ganze Zahlen)."""

from itertools import combinations_with_replacement, product

import pytest

import fmj_constants as C
import fmj_evaluation as ev
from fmj_loeser import Loesung, fangzeit, jaegerzahl
from fmj_netz import dodekaeder, ohne_strecke, stadt
from fmj_partie import verlauf

# Fangzeit für 1, 2, 3 Jäger je Stadtplan (None: nicht zu erzwingen)
ERWARTET = {
    C.DODEKAEDER: (None, None, 3),
    C.GESPERRT: (None, 6, 3),
    C.BEISPIEL: (None, 3, 2),
    C.GITTER: (None, 3, 2),
}


@pytest.mark.parametrize("plan", list(ERWARTET))
def test_catch_times_of_the_four_plans(plan):
    assert ev.zeiten(plan) == ERWARTET[plan]


def test_plan_sizes():
    assert [(ev.netz_fuer(p)[0], len(ev.netz_fuer(p)[1])) for p in (C.DODEKAEDER, C.GESPERRT)] == [(20, 30), (20, 29)]
    assert ev.netz_fuer(C.BEISPIEL)[0] == 12 and ev.netz_fuer(C.GITTER)[0] == 20 == C.MAX_STATIONEN


def test_four_hunters_on_the_dodecahedron_need_two_rounds():
    assert fangzeit(dodekaeder(), 4) == C.DODEKAEDER_RUNDEN_VIER_JAEGER == 2


def test_blocking_any_one_of_the_thirty_streets_lets_two_hunters_catch_in_six_rounds():
    netz = dodekaeder()
    ergebnisse = [(fangzeit(ohne_strecke(netz, e[:2]), 1), fangzeit(ohne_strecke(netz, e[:2]), 2)) for e in netz[1]]
    assert len(ergebnisse) == 30 and ergebnisse == [(None, 6)] * 30


def test_positions_table():
    kopf, zeilen = ev.stellungen_tabelle()
    assert kopf == ["Jäger", "Stellungen bei 20 Stationen", "Faktor zum vorigen"]
    assert zeilen == [["1", "400", "–"], ["2", "4.200", "10,50"], ["3", "30.800", "7,33"], ["4", "177.100", "5,75"]]


def test_fangbar_counts_on_the_dodecahedron():
    assert ev.fangbare_stellungen(Loesung(dodekaeder(), 1)) == (60, 380)
    assert ev.fangbare_stellungen(Loesung(dodekaeder(), 2)) == (1080, 3800)
    # mit zwei Jägern gewinnbar genau dann, wenn er schon neben einem Jäger steht
    lo = Loesung(dodekaeder(), 2)
    for c in combinations_with_replacement(range(20), 2):
        for r in lo.freie(c):
            assert (lo.rang(c, r) is not None) == any(r in lo.nb[j] for j in c)


def test_start_positions_of_the_plan_rule():
    assert Loesung(ev.netz_fuer(C.DODEKAEDER), 3).start() == (0, 8, 11)
    assert Loesung(ev.netz_fuer(C.GESPERRT), 2).start() == (8, 13)
    assert Loesung(ev.netz_fuer(C.BEISPIEL), 2).start() == (3, 9)
    assert Loesung(ev.netz_fuer(C.GITTER), 2).start() == (2, 17)


def test_twelve_station_and_city_plans_need_two_hunters_on_forty_plans():
    """Zahl der README-Befunde: Stadtpläne mit den Zufalls-Seeds 1 bis 40 brauchen alle zwei Jäger, in 2 bis 3 Runden."""
    ergebnisse = [jaegerzahl(stadt(3, 4, s)) for s in range(1, 41)]
    assert [k for k, _ in ergebnisse] == [2] * 40
    assert (min(t for _, t in ergebnisse), max(t for _, t in ergebnisse)) == (2, 3)


def test_naive_hunters_never_catch_in_the_shown_ten_rounds_when_the_catch_is_not_forcible():
    for plan, k in product(C.NETZ_NAMEN, (1, 2)):
        if ERWARTET[plan][k - 1] is None:
            staende = verlauf(Loesung(ev.netz_fuer(plan), k), C.RUNDEN_OHNE_FANG)
            assert len(staende) == 11 and not any(s.gefangen for s in staende)
            assert all(len(set(s.jaeger)) == len(s.jaeger) for s in staende)         # nie zwei Jäger auf derselben Station


def test_without_the_extra_rule_two_hunters_share_a_station_from_round_three_on():
    """README: ohne die Zusatzregel liefen zwei Jäger auf dem Dodekaeder-Plan ab der dritten Runde auf derselben Station."""
    lo = Loesung(dodekaeder(), 2)
    jaeger = lo.start()
    r = lo.fluechtiger_start(jaeger)
    gleich = []
    for _ in range(C.RUNDEN_OHNE_FANG):
        jaeger = tuple(min(lo.nb[j], key=lambda w: (lo.abstand[w][r], w)) for j in jaeger)
        r = lo.fluechtiger_zug(jaeger, r)
        gleich.append(jaeger[0] == jaeger[1])
    assert gleich == [False, False] + [True] * (C.RUNDEN_OHNE_FANG - 2)


def test_default_presets_settings():
    assert C.PRESETS["Dodekaeder-Plan"] == {"netz": "dodekaeder", "jaeger": 2}
    assert list(p["netz"] for p in C.PRESETS.values()) == [C.DODEKAEDER, C.GESPERRT, C.BEISPIEL, C.GITTER]


def test_free_station_of_the_default_position():
    assert ev.freie_nachbarn(dodekaeder(), C.FLUECHTIGER_STATION, (C.DEFAULT_A, C.DEFAULT_B)) == (5,)


def test_app_and_readme_name_the_same_numbers():
    from pathlib import Path

    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    for teil in ("400, 4.200, 30.800 und 177.100", "10,50", "7,33", "5,75", "1.080 von 3.800", "60 von 380", "alle 30 Strecken"):
        assert teil in readme, teil
