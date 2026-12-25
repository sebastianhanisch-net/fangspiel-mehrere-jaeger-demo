"""Rückwärtsrechnung des sichtbaren Fangspiels mit k Jägern (klassisches „Cops and Robbers“). Nur numpy und das Netzmodul.

Regel: Die Jäger wählen ihre Stationen, dann der Flüchtige seine; beide sehen sich von Anfang an. Je Runde ziehen erst alle Jäger (jeder höchstens eine Strecke,
Stehenbleiben erlaubt), dann der Flüchtige (höchstens eine Strecke, nie auf einen Jäger). Gefangen ist er, wenn ein Jäger auf seine Station zieht. Mehrere Jäger
dürfen auf derselben Station stehen.

`Loesung.rang(jaeger, r)`: kleinste Zahl Runden, mit der die Jäger von dieser Stellung aus (Jäger am Zug) den Fang erzwingen; 0, wenn schon ein Jäger auf r steht;
None, wenn sie ihn nicht erzwingen können. Berechnet Runde für Runde als kleinster Fixpunkt über ein Feld mit n^(k+1) Einträgen (Jäger unterschieden)."""

from itertools import combinations, combinations_with_replacement, product

import numpy as np

from fmj_netz import abstaende, nachbarn

NIE = 32000                      # Feldwert für „nicht zu erzwingen“
FELDER_MAX = 5_000_000           # größtes erlaubtes Feld n^(k+1); 20 Stationen mit 4 Jägern haben 3,2 Millionen


def rangfeld(netz, k):
    """Das Feld rang[c1, ..., ck, r] als int16 (NIE, wenn nicht zu erzwingen)."""
    if k < 1:
        raise ValueError("Es braucht mindestens einen Jäger")
    n = netz[0]
    if n ** (k + 1) > FELDER_MAX:
        raise ValueError(f"Zu groß: {n} Stationen und {k} Jäger")
    nb = nachbarn(netz)
    grad = max(len(x) for x in nb)
    tafel = np.array([x + [v] * (grad - len(x)) for v, x in enumerate(nb)], dtype=np.int64)     # aufgefüllt: jede Zeile gleich lang
    idx = np.indices((n,) * (k + 1), sparse=True)
    besetzt = np.zeros((n,) * (k + 1), dtype=bool)
    for a in range(k):
        besetzt |= idx[a] == idx[k]
    gewonnen = besetzt.copy()
    rang = np.where(gewonnen, 0, NIE).astype(np.int16)
    runde = 0
    while True:
        runde += 1
        x = besetzt | gewonnen[..., tafel].all(axis=-1)            # Flüchtiger am Zug: jede Antwort schon gewonnen
        for a in range(k):
            x = x.take(tafel, axis=a).any(axis=a + 1)              # Jäger a sucht seinen Zug
        neu = besetzt | x
        if np.array_equal(neu, gewonnen):
            return rang
        rang[neu & ~gewonnen] = runde
        gewonnen = neu


class Loesung:
    """Die vollständige Rechnung für `netz` mit `k` Jägern samt den Zugregeln beider Seiten. `jaeger` ist ein Tupel der Länge k in Jägerreihenfolge (J1, J2, …)."""

    def __init__(self, netz, k=1):
        self.netz, self.k, self.n = netz, k, netz[0]
        self.nb = nachbarn(netz)
        self.abstand = [[self.n if d is None else d for d in zeile] for zeile in abstaende(netz)]     # nicht erreichbar zählt als sehr weit
        self.feld = rangfeld(netz, k)

    def rang(self, jaeger, r):
        wert = int(self.feld[tuple(jaeger) + (r,)])
        return None if wert >= NIE else wert

    def freie(self, jaeger):
        return [r for r in range(self.n) if r not in jaeger]

    def fangzeit(self):
        """Garantierte Fangzeit beim besten Start der Jäger (None: kein Start erzwingt den Fang)."""
        wert = int(self.feld.reshape(-1, self.n).max(axis=1).min())
        return None if wert >= NIE else wert

    def beste_starts(self):
        """Alle Jägerstellungen (ohne Reihenfolge), von denen aus die Fangzeit erreicht wird; ohne sicheren Start alle Stellungen."""
        schlimm = self.feld.reshape(-1, self.n).max(axis=1).reshape((self.n,) * self.k)
        ziel = schlimm.min()
        return [s for s in combinations_with_replacement(range(self.n), self.k) if schlimm[s] == ziel]

    def start(self):
        """Startstellung nach fester Regel: kleinste Fangzeit, dann meiste verschiedene Stationen, dann größter kleinster Abstand, dann kleinste Nummern."""
        def schluessel(s):
            paare = [self.abstand[a][b] for a, b in combinations(s, 2)]
            return -len(set(s)), -min(paare, default=0), s

        return min(self.beste_starts(), key=schluessel)

    # --- Entscheidungen beider Seiten (Gleichstandsregeln) -------------------------------------------------------------------------------

    def _abstaende_zu(self, jaeger, r):
        """Abstände der Jäger zu r, der kleinste zuerst."""
        return tuple(sorted(self.abstand[j][r] for j in jaeger))

    def _wahl_des_fluechtigen(self, jaeger, kandidaten):
        """Nie fangbar zuerst, dann der größte Rang, dann der größte Abstand (nächster Jäger zuerst), dann die kleinste Nummer."""
        def schluessel(q):
            rang = self.rang(jaeger, q)
            return (0, 0) if rang is None else (1, -rang), tuple(-d for d in self._abstaende_zu(jaeger, q)), q

        return min(kandidaten, key=schluessel) if kandidaten else None

    def fluechtiger_start(self, jaeger):
        return self._wahl_des_fluechtigen(jaeger, self.freie(jaeger))

    def fluechtiger_zug(self, jaeger, r):
        """Antwort des Flüchtigen, nachdem die Jäger auf `jaeger` gezogen sind; None, wenn er nirgends hinkann."""
        return self._wahl_des_fluechtigen(jaeger, [q for q in self.nb[r] if q not in jaeger])

    def schlimmster_rang(self, ziel, r):
        """Schlimmster Rang nach dem Jägerzug auf `ziel` (0: Fang sofort; None: der Flüchtige hat eine sichere Antwort)."""
        if r in ziel:
            return 0
        werte = [self.rang(ziel, q) for q in self.nb[r] if q not in ziel]
        return None if None in werte else max(werte, default=0)

    def zuege(self, jaeger):
        """Alle erlaubten gemeinsamen Züge (jeder Jäger höchstens eine Strecke)."""
        return list(product(*(self.nb[j] for j in jaeger)))

    def bester_zug(self, jaeger, r):
        """Kleinster schlimmster Rang, dann wenigste bewegte Jäger, dann kleinste Nummern. Nur sinnvoll, wenn der Fang zu erzwingen ist."""
        def schluessel(ziel):
            rang = self.schlimmster_rang(ziel, r)
            return (1, 0) if rang is None else (0, rang), sum(a != b for a, b in zip(jaeger, ziel)), ziel

        return min(self.zuege(jaeger), key=schluessel)

    def anlaufen(self, jaeger, r):
        """Zug ohne Aussicht auf Fang: die Jäger ziehen der Reihe nach auf den Flüchtigen zu (kleinster Abstand, dann kleinste Nummer), aber nicht auf eine Station,
        die ein früherer Jäger schon gewählt hat. Ohne diese Zusatzregel liefen sie auf dem Dodekaeder-Plan schnell auf derselben Station zusammen."""
        ziele = []
        for j in jaeger:
            wahl = [w for w in self.nb[j] if w not in ziele] or self.nb[j]
            ziele.append(min(wahl, key=lambda w: (self.abstand[w][r], w)))
        return tuple(ziele)


def fangzeit(netz, k):
    """Garantierte Fangzeit beim besten Start mit k Jägern, None, wenn kein Start reicht."""
    return Loesung(netz, k).fangzeit()


def jaegerzahl(netz, k_max=4):
    """(Zahl der Jäger, Runden) der kleinsten Jägerzahl, die den Fang erzwingt; (None, None), wenn auch k_max nicht reicht."""
    for k in range(1, k_max + 1):
        t = fangzeit(netz, k)
        if t is not None:
            return k, t
    return None, None
