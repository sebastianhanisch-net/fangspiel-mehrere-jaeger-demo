"""Kern: Handzahlen des Dodekaeder-Plans, Löser und Gleichstandsregeln an kleinen Netzen, Partie."""

from itertools import combinations, product
from math import comb

import networkx as nx
import numpy as np
import pytest

import fmj_constants as C
import fmj_evaluation as ev
from fmj_loeser import NIE, Loesung, fangzeit, jaegerzahl, rangfeld
from fmj_netz import abstaende, dodekaeder_positionen, gitter, nachbarn, netz_aus, ohne_strecke, pfad, ring, stadt
from fmj_partie import pfeile, verlauf


def nx_graph(netz):
    g = nx.Graph()
    g.add_nodes_from(range(netz[0]))
    g.add_edges_from((u, v) for u, v, _ in netz[1])
    return g


# --- Der Dodekaeder-Plan von Hand -----------------------------------------------------------------------------------------------------------

def test_dodecahedron_has_20_stations_30_streets_three_per_station(dod, dod_nb):
    assert dod[0] == 20 and len(dod[1]) == 30
    assert all(len(x) == 4 for x in dod_nb)                        # die Station selbst und drei Nachbarn
    assert dod_nb[0] == [0, 1, 4, 5]


def test_no_triangle_no_square_shortest_round_trip_has_five_streets(dod, dod_nb):
    assert not [t for t in combinations(range(20), 3) if all(b in dod_nb[a] for a, b in combinations(t, 2))]
    for a, b in combinations(range(20), 2):
        gemeinsam = (set(dod_nb[a]) - {a, b}) & (set(dod_nb[b]) - {a, b})
        assert len(gemeinsam) <= (0 if b in dod_nb[a] else 1)
    assert nx.girth(nx_graph(dod)) == 5


def test_one_hunter_not_on_the_station_blocks_at_most_one_neighbour(dod_nb):
    for v, j in product(range(20), repeat=2):
        if v != j:
            assert sum(w != v and w in dod_nb[j] for w in dod_nb[v]) <= 1


def test_two_hunters_always_leave_a_free_neighbour(dod_nb):
    for v, a, b in product(range(20), repeat=3):
        if v not in (a, b):
            assert [w for w in dod_nb[v] if w != v and w not in dod_nb[a] and w not in dod_nb[b]]


def test_two_hunters_threaten_at_most_eight_of_twenty_stations(dod):
    assert max(len(ev.bedrohte(dod, (a, b))) for a, b in product(range(20), repeat=2)) == 8


def test_drawing_has_no_crossings_and_stations_far_enough_apart(dod):
    lage = dodekaeder_positionen()
    assert nx.check_planarity(nx_graph(dod))[0]

    def seite(p, q, s):
        return (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0])

    kreuzungen = 0
    for (a, b, _), (c, d, _) in combinations(dod[1], 2):
        if {a, b} & {c, d}:
            continue
        p, q, s, t = lage[a], lage[b], lage[c], lage[d]
        kreuzungen += seite(p, q, s) * seite(p, q, t) < 0 and seite(s, t, p) * seite(s, t, q) < 0
    assert kreuzungen == 0
    assert min(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5 for p, q in combinations(lage, 2)) > 0.7


def test_positions_counts_for_one_to_four_hunters():
    assert [ev.stellungen(20, k) for k in (1, 2, 3, 4)] == [400, 4200, 30800, 177100]
    assert [comb(19 + k, k) * 20 for k in (1, 2, 3, 4)] == [400, 4200, 30800, 177100]


def test_two_hunters_on_the_dodecahedron_win_only_next_to_the_fugitive(dod, dod_nb):
    feld = rangfeld(dod, 2)
    nebeneinander = 0
    for a in range(20):
        for b in range(a, 20):
            for v in range(20):
                if v in (a, b):
                    assert feld[a, b, v] == 0
                    continue
                an = v in dod_nb[a] or v in dod_nb[b]
                nebeneinander += an
                assert feld[a, b, v] == (1 if an else NIE)
    assert nebeneinander == 1080 == (comb(20, 2) - comb(17, 2)) * 20


# --- Löser an kleinen Netzen ----------------------------------------------------------------------------------------------------------------

def test_path_one_hunter_catches_from_the_middle():
    assert fangzeit(pfad(5), 1) == 2
    assert Loesung(pfad(5), 1).start() == (2,)


def test_ring_of_four_one_hunter_never_two_hunters_in_one_round():
    assert fangzeit(ring(4), 1) is None
    assert fangzeit(ring(4), 2) == 1
    assert jaegerzahl(ring(4)) == (2, 1)


def test_gabel_one_hunter_by_hand(gabel):
    lo = Loesung(gabel, 1)
    assert lo.fangzeit() == 2
    assert [s for s in lo.beste_starts()] == [(1,), (2,)]
    assert lo.rang((1,), 1) == 0 and lo.rang((1,), 0) == 1 and lo.rang((1,), 3) == 2


def test_rank_field_does_not_depend_on_the_order_of_the_hunters(dod):
    feld = rangfeld(dod, 2)
    assert np.array_equal(feld, feld.transpose(1, 0, 2))


def test_solver_rejects_no_hunter_and_huge_fields(dod):
    with pytest.raises(ValueError):
        rangfeld(dod, 0)
    with pytest.raises(ValueError):
        rangfeld(dod, 5)


def test_removing_a_missing_street_is_an_error(dod):
    assert len(ohne_strecke(dod, (1, 0))[1]) == 29
    with pytest.raises(ValueError):
        ohne_strecke(dod, (0, 2))


# --- Gleichstandsregeln ----------------------------------------------------------------------------------------------------------------------

def test_start_rule_prefers_distinct_stations_then_distance_then_numbers(dod):
    lo = Loesung(dod, 3)
    beste = lo.beste_starts()
    assert len(beste) == 420 and lo.start() == (0, 8, 11)
    d = abstaende(dod)

    def schluessel(s):
        return -len(set(s)), -min(d[a][b] for a, b in combinations(s, 2)), s

    assert all(schluessel(lo.start()) <= schluessel(s) for s in beste)


def test_hunter_move_rule_smallest_worst_rank_fewest_moved_smallest_numbers(gabel):
    lo = Loesung(gabel, 1)
    assert lo.bester_zug((1,), 3) == (2,)                          # der einzige Zug mit dem kleinsten schlimmsten Rang
    zwei = Loesung(ring(6), 2)
    for jaeger, r in (((0, 3), 1), ((0, 1), 3), ((2, 2), 5)):
        ziel = zwei.bester_zug(jaeger, r)

        def schluessel(z):
            rang = zwei.schlimmster_rang(z, r)
            return (1, 0) if rang is None else (0, rang), sum(a != b for a, b in zip(jaeger, z)), z

        assert ziel == min(zwei.zuege(jaeger), key=schluessel)


def test_fugitive_prefers_never_then_high_rank_then_distance_then_number(dod):
    zwei = Loesung(dod, 2)
    q = zwei.fluechtiger_start((0, 17))
    d = abstaende(dod)
    nie = [v for v in range(20) if v not in (0, 17) and zwei.rang((0, 17), v) is None]
    assert q == min(nie, key=lambda v: (tuple(-x for x in sorted((d[0][v], d[17][v]))), v))


def test_approaching_hunters_never_pick_the_same_station(dod):
    lo = Loesung(dod, 2)
    staende = verlauf(lo, 10)
    assert len(staende) == 11 and not any(s.gefangen for s in staende)
    assert all(s.jaeger[0] != s.jaeger[1] for s in staende)


def test_approach_moves_one_street_towards_the_fugitive(dod, dod_nb):
    lo = Loesung(dod, 2)
    d = abstaende(dod)
    for a, b, r in ((0, 17, 2), (3, 3, 0), (5, 12, 19)):
        ziel = lo.anlaufen((a, b), r)
        assert ziel[0] in dod_nb[a] and ziel[1] in dod_nb[b]
        assert d[ziel[0]][r] < d[a][r]                             # der erste Jäger geht immer näher heran


# --- Partie ----------------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("plan", list(C.NETZ_NAMEN))
@pytest.mark.parametrize("k", [1, 2, 3])
def test_played_game_matches_the_catch_time(plan, k):
    lo = Loesung(ev.netz_fuer(plan), k)
    t = lo.fangzeit()
    staende = verlauf(lo, C.RUNDEN_OHNE_FANG)
    if t is None:
        assert len(staende) == C.RUNDEN_OHNE_FANG + 1 and not any(s.gefangen for s in staende)
    else:
        assert len(staende) == t + 1 and staende[-1].gefangen and not any(s.gefangen for s in staende[:-1])
        for i, s in enumerate(staende[:-1]):
            assert lo.rang(s.jaeger, s.fluechtiger) == t - i         # jede Runde genau eine weniger
    for vorher, nachher in zip(staende, staende[1:]):
        assert all(b in lo.nb[a] for a, b in zip(vorher.jaeger, nachher.jaeger))
        assert nachher.fluechtiger in lo.nb[vorher.fluechtiger]
        assert nachher.gefangen or nachher.fluechtiger not in nachher.jaeger


def test_arrows_only_for_figures_that_moved():
    from fmj_partie import Stand
    vorher, nachher = Stand((1, 2), 5, False), Stand((1, 3), 6, False)
    assert pfeile(vorher, nachher) == [(2, 3, "jaeger"), (5, 6, "fluechtiger")]
    assert pfeile(vorher, vorher) == []


def test_grid_and_city_plan_basics():
    assert gitter(4, 5)[0] == 20 and len(gitter(4, 5)[1]) == 31
    assert stadt(3, 4, 37)[0] == 12
    assert nachbarn(netz_aus(3, [(0, 1)])) == [[0, 1], [0, 1], [2]]
