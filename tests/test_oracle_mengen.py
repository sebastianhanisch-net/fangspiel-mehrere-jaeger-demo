"""Orakel: ein zweiter Löser in reinem Python über ungeordnete Jägerstellungen (Multimengen) als Vorwärtsrechnung mit Gewinnmengen, verglichen mit dem numpy-Feld.

Der Orakel-Löser kennt keine Bitmasken und kein numpy: Er sammelt Runde für Runde die Stellungen (Jägermultimenge, Flüchtiger), aus denen ein Jägerzug entweder sofort
fängt oder zu einer Lage führt, in der jede Antwort des Flüchtigen schon gewonnen ist. Zusätzlich ein Zertifikat: In jeder fangbaren Stellung sinkt der Rang mit dem
gewählten Zug gegen jede Antwort.

Zahl der Zufallsnetze: 40 im normalen Lauf, mit der Umgebungsvariablen FMJ_ORAKEL_FAELLE mehr."""

import os
from itertools import combinations, combinations_with_replacement, product

import pytest

from fmj_loeser import Loesung
from fmj_netz import nachbarn
from fmj_rng import SplitMix64

FAELLE = int(os.environ.get("FMJ_ORAKEL_FAELLE", "40"))


def zufallsnetz(zufall, n):
    """Zusammenhängendes Netz: zufälliger Baum plus zusätzliche Strecken."""
    paare = {(zufall.below(v), v) for v in range(1, n)}
    for u, v in combinations(range(n), 2):
        if zufall.uniform() < 0.25:
            paare.add((u, v))
    return n, sorted((u, v, 0) for u, v in paare)


def orakel(netz, k):
    """{(jaeger-Multimenge, r): Runden} für alle Stellungen mit erzwingbarem Fang (Jäger am Zug, r nicht besetzt: ab 1, besetzt: 0)."""
    n = netz[0]
    nb = nachbarn(netz)
    stellungen = list(combinations_with_replacement(range(n), k))
    ziele = {c: {tuple(sorted(p)) for p in product(*(nb[j] for j in c))} for c in stellungen}
    wert = {(c, r): 0 for c in stellungen for r in c}
    runde = 0
    while True:
        runde += 1
        neu = {}
        for c in stellungen:
            for r in range(n):
                if (c, r) in wert:
                    continue
                for ziel in ziele[c]:
                    if r in ziel or all((ziel, q) in wert for q in nb[r] if q not in ziel):
                        neu[c, r] = runde
                        break
        if not neu:
            return wert
        wert.update(neu)


def vergleiche(netz, k):
    lo = Loesung(netz, k)
    erwartet = orakel(netz, k)
    n = netz[0]
    for jaeger in product(range(n), repeat=k):
        for r in range(n):
            assert lo.rang(jaeger, r) == erwartet.get((tuple(sorted(jaeger)), r)), (netz, jaeger, r)
    zeiten = []
    for c in combinations_with_replacement(range(n), k):
        werte = [erwartet.get((c, r)) for r in range(n) if r not in c]
        if None not in werte:
            zeiten.append(max(werte, default=0))
    assert lo.fangzeit() == min(zeiten, default=None)


def zertifikat(netz, k):
    lo = Loesung(netz, k)
    for jaeger in product(range(netz[0]), repeat=k):
        for r in range(netz[0]):
            rang = lo.rang(jaeger, r)
            if rang in (None, 0):
                continue
            ziel = lo.bester_zug(jaeger, r)
            if r in ziel:
                assert rang == 1
                continue
            antworten = [q for q in lo.nb[r] if q not in ziel]
            assert all(lo.rang(ziel, q) is not None and lo.rang(ziel, q) < rang for q in antworten), (netz, jaeger, r, ziel)


def faelle():
    zufall = SplitMix64(20261225)
    for i in range(FAELLE):
        n = 2 + zufall.below(7)                                    # 2 bis 8 Stationen
        yield i, zufallsnetz(zufall, n), 1 + zufall.below(3)


def test_field_solver_matches_the_multiset_solver_on_random_networks():
    for _, netz, k in faelle():
        vergleiche(netz, k)


def test_every_winning_position_has_a_move_that_lowers_the_rank():
    for _, netz, k in faelle():
        zertifikat(netz, k)


@pytest.mark.parametrize("k", [1, 2])
def test_oracle_itself_on_the_ring_of_four(k):
    netz = (4, [(0, 1, 0), (0, 3, 0), (1, 2, 0), (2, 3, 0)])
    wert = orakel(netz, k)
    if k == 1:
        assert all(r == c[0] or r != (c[0] + 2) % 4 for c, r in wert)           # gegenüber ist nie fangbar
    else:
        # zwei Jäger auf derselben Station brauchen zwei Runden, von gegenüber aufgestellt eine
        assert max(wert.values()) == 2
        assert all(wert.get(((0, 2), r)) == (0 if r in (0, 2) else 1) for r in range(4))
