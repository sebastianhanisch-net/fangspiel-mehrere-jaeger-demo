"""Die Partie zum Abspielen: Stand nach jeder Runde. Ist der Fang zu erzwingen, eine schlimmste Partie bis zum Fang (beide spielen bestmöglich);
sonst die ersten Runden, in denen die Jäger auf den Flüchtigen zugehen (nie zwei auf dieselbe Station) und dieser der Rechnung folgt."""

from dataclasses import dataclass

from fmj_loeser import Loesung


@dataclass(frozen=True)
class Stand:
    jaeger: tuple                 # Stationen der Jäger J1, J2, …
    fluechtiger: int
    gefangen: bool


def verlauf(loesung: Loesung, runden_ohne_fang: int) -> tuple:
    """Die Stände 0 (Start), 1, 2, …; bei erzwingbarem Fang endet der letzte Stand mit dem Fang."""
    jaeger = loesung.start()
    r = loesung.fluechtiger_start(jaeger)
    if r is None:                                   # die Jäger besetzen alle Stationen: der Flüchtige kann gar nicht anfangen
        return (Stand(jaeger, jaeger[0], True),)
    staende = [Stand(jaeger, r, False)]
    zu_erzwingen = loesung.fangzeit() is not None
    zahl = loesung.fangzeit() if zu_erzwingen else runden_ohne_fang
    for _ in range(zahl):
        jetzt = staende[-1]
        ziel = loesung.bester_zug(jetzt.jaeger, jetzt.fluechtiger) if zu_erzwingen else loesung.anlaufen(jetzt.jaeger, jetzt.fluechtiger)
        antwort = None if jetzt.fluechtiger in ziel else loesung.fluechtiger_zug(ziel, jetzt.fluechtiger)
        if antwort is None:
            staende.append(Stand(ziel, jetzt.fluechtiger, True))
            break
        staende.append(Stand(ziel, antwort, False))
    return tuple(staende)


def pfeile(vorher: Stand, nachher: Stand) -> list:
    """(von, nach, wer) für jede Figur, die sich in dieser Runde bewegt hat; wer ist „jaeger“ oder „fluechtiger“."""
    zuege = [(a, b, "jaeger") for a, b in zip(vorher.jaeger, nachher.jaeger) if a != b]
    if vorher.fluechtiger != nachher.fluechtiger:
        zuege.append((vorher.fluechtiger, nachher.fluechtiger, "fluechtiger"))
    return zuege
