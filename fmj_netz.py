"""Netze: Stadtpläne aus Stationen und Strecken. Nur Standardbibliothek und der eigene Zufallsgenerator.

Ein Netz ist (n, strecken) mit strecken = sortierte Liste von (u, v, art), u < v; die Stationen heißen 0 bis n-1, `art` ist die Nummer des Verkehrsmittels
(in dieser Demo ohne Bedeutung). Alle Ergebnisse sind Listen oder Tupel in fester Reihenfolge (nie Reihenfolgen aus set oder dict)."""

from math import cos, pi, sin

from fmj_rng import SplitMix64


def netz_aus(n, paare, art=0):
    """Netz aus Stationenpaaren; die Paare werden geordnet und sortiert, alle mit derselben Art."""
    return n, sorted((min(u, v), max(u, v), art) for u, v in paare)


def pfad(n):
    return netz_aus(n, [(i, i + 1) for i in range(n - 1)])


def ring(n):
    return netz_aus(n, [(i, (i + 1) % n) for i in range(n)])


def gitter(zeilen, spalten):
    paare = []
    for z in range(zeilen):
        for s in range(spalten):
            v = z * spalten + s
            if s + 1 < spalten:
                paare.append((v, v + 1))
            if z + 1 < zeilen:
                paare.append((v, v + spalten))
    return netz_aus(zeilen * spalten, paare)


def stadt(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Zufälliger Stadtplan auf dem Gitter.

    Die Gitterstrecken werden gemischt (Fisher-Yates); eine Strecke, die zwei noch getrennte Teile verbindet, gehört zum Netz, jede andere kommt mit
    Wahrscheinlichkeit p_extra hinzu. Jede Strecke bekommt eine von `arten` Verkehrsmittel-Arten."""
    zufall = SplitMix64(seed)
    n, alle = gitter(zeilen, spalten)
    rest = list(alle)
    for i in range(len(rest) - 1, 0, -1):
        j = zufall.below(i + 1)
        rest[i], rest[j] = rest[j], rest[i]
    wurzel = list(range(n))

    def finde(x):
        while wurzel[x] != x:
            wurzel[x] = wurzel[wurzel[x]]
            x = wurzel[x]
        return x

    strecken = []
    for u, v, _ in rest:
        a, b = finde(u), finde(v)
        if a != b:
            wurzel[a] = b
            strecken.append((u, v, zufall.below(arten)))
        elif zufall.uniform() < p_extra:
            strecken.append((u, v, zufall.below(arten)))
    return n, sorted(strecken)


def dodekaeder():
    """Der Dodekaeder-Plan: 20 Stationen mit je 3 Strecken. Außen 0-4, Mittelring 5-14, innen 15-19; kreuzungsfrei zeichenbar."""
    paare = []
    for j in range(5):
        paare += [(j, (j + 1) % 5), (j, 5 + 2 * j), (5 + 2 * j + 1, 15 + j), (15 + j, 15 + (j + 1) % 5)]
    paare += [(5 + i, 5 + (i + 1) % 10) for i in range(10)]
    return netz_aus(20, paare)


def ohne_strecke(netz, strecke):
    """Dasselbe Netz, eine Strecke (u, v) gesperrt. ValueError, wenn es die Strecke nicht gibt."""
    n, strecken = netz
    u, v = min(strecke), max(strecke)
    rest = [e for e in strecken if (e[0], e[1]) != (u, v)]
    if len(rest) == len(strecken):
        raise ValueError(f"Diese Strecke gibt es nicht: {strecke}")
    return n, rest


def gitter_positionen(zeilen, spalten):
    """Koordinaten fürs Bild, Zeile 0 oben. Nur zum Zeichnen: nichts rechnet damit."""
    return [(s, -z) for z in range(zeilen) for s in range(spalten)]


# Ringradien der Dodekaeder-Zeichnung: außen, Mittelring (abwechselnd), innen
_RADIUS_AUSSEN, _RADIUS_MITTE_A, _RADIUS_MITTE_B, _RADIUS_INNEN = 2.6, 1.75, 1.45, 0.68


def dodekaeder_positionen():
    """Koordinaten der Dodekaeder-Zeichnung (Station 0 oben, 1 links davon). Nur zum Zeichnen."""
    lage = {}
    for j in range(5):
        w = pi / 2 + 2 * pi * j / 5
        lage[j] = (_RADIUS_AUSSEN * cos(w), _RADIUS_AUSSEN * sin(w))
        lage[5 + 2 * j] = (_RADIUS_MITTE_A * cos(w), _RADIUS_MITTE_A * sin(w))
        w2 = w + pi / 5
        lage[5 + 2 * j + 1] = (_RADIUS_MITTE_B * cos(w2), _RADIUS_MITTE_B * sin(w2))
        lage[15 + j] = (_RADIUS_INNEN * cos(w2), _RADIUS_INNEN * sin(w2))
    return [lage[v] for v in range(20)]


def nachbarn(netz):
    """Abgeschlossene Nachbarschaft je Station (mit der Station selbst: Stehenbleiben ist erlaubt), aufsteigend."""
    n, strecken = netz
    listen = [[v] for v in range(n)]
    for u, v, _ in strecken:
        listen[u].append(v)
        listen[v].append(u)
    return [sorted(set(x)) for x in listen]


def abstaende(netz):
    """Matrix der kürzesten Wege in Strecken (Breitensuche); None, wenn nicht erreichbar."""
    n = netz[0]
    nb = nachbarn(netz)
    d = [[None] * n for _ in range(n)]
    for s in range(n):
        d[s][s] = 0
        rand = [s]
        while rand:
            neu = []
            for u in rand:
                for v in nb[u]:
                    if d[s][v] is None:
                        d[s][v] = d[s][u] + 1
                        neu.append(v)
            rand = neu
    return d
