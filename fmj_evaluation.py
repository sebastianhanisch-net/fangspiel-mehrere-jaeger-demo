"""Die vier Stadtpläne, ihre Kennzahlen, die Tabellen und die Verdikte (reine Funktionen, die App ruft st.<Art>(Text))."""

from itertools import combinations_with_replacement
from math import comb

import fmj_constants as C
from fmj_loeser import Loesung, fangzeit
from fmj_netz import dodekaeder, dodekaeder_positionen, gitter, gitter_positionen, nachbarn, ohne_strecke, stadt


def netz_fuer(plan: str):
    if plan == C.DODEKAEDER:
        return dodekaeder()
    if plan == C.GESPERRT:
        return ohne_strecke(dodekaeder(), C.GESPERRTE_STRECKE)
    if plan == C.BEISPIEL:
        return stadt(C.BEISPIEL_ZEILEN, C.BEISPIEL_SPALTEN, C.BEISPIEL_SEED)
    if plan == C.GITTER:
        return gitter(C.GITTER_ZEILEN, C.GITTER_SPALTEN)
    raise ValueError(f"Unbekannter Stadtplan: {plan!r}")


def positionen(plan: str):
    if plan in (C.DODEKAEDER, C.GESPERRT):
        return dodekaeder_positionen()
    if plan == C.BEISPIEL:
        return gitter_positionen(C.BEISPIEL_ZEILEN, C.BEISPIEL_SPALTEN)
    return gitter_positionen(C.GITTER_ZEILEN, C.GITTER_SPALTEN)


def gesperrte(plan: str) -> list:
    """Die gesperrte Strecke dieses Plans (für Bild und PDF)."""
    return [C.GESPERRTE_STRECKE] if plan == C.GESPERRT else []


def plan_hoehe(plan: str) -> int:
    return 540 if plan in (C.DODEKAEDER, C.GESPERRT) else 440


def zeiten(plan: str) -> tuple:
    """Garantierte Fangzeit für 1, 2, 3 Jäger (None: nicht zu erzwingen)."""
    netz = netz_fuer(plan)
    return tuple(fangzeit(netz, k) for k in range(C.JAEGER_MIN, C.JAEGER_MAX + 1))


def jaegerzahl_aus(werte: tuple):
    """(kleinste Jägerzahl, Runden) aus den Fangzeiten je Jägerzahl; (None, None), wenn keine reicht."""
    for k, t in enumerate(werte, start=1):
        if t is not None:
            return k, t
    return None, None


def stellungen(n: int, k: int) -> int:
    """Stellungen mit Jäger am Zug (gefangene mitgezählt), die Jäger nicht unterschieden: C(n+k-1, k) · n."""
    return comb(n + k - 1, k) * n


def fangbare_stellungen(loesung: Loesung) -> tuple:
    """(fangbare, alle) Stellungen ohne Fang (Flüchtiger auf keiner Jägerstation), die Jäger nicht unterschieden."""
    alle = fangbar = 0
    for c in combinations_with_replacement(range(loesung.n), loesung.k):
        for r in loesung.freie(c):
            alle += 1
            fangbar += loesung.rang(c, r) is not None
    return fangbar, alle


# --- Zweiter Reiter ------------------------------------------------------------------------------------------------------------------------

def bedrohte(netz, jaeger) -> tuple:
    """Stationen, auf denen ein Jäger steht oder die er mit einer Strecke erreicht (aufsteigend)."""
    nb = nachbarn(netz)
    return tuple(sorted({w for j in jaeger for w in nb[j]}))


def freie_nachbarn(netz, station: int, jaeger) -> tuple:
    """Nachbarstationen (ohne die Station selbst), auf denen kein Jäger steht und die keiner mit einer Strecke erreicht."""
    bedroht = set(bedrohte(netz, jaeger))
    return tuple(w for w in nachbarn(netz)[station] if w != station and w not in bedroht)


# --- Zahlen und Texte ----------------------------------------------------------------------------------------------------------------------

def de_zahl(x: float, stellen: int = 0) -> str:
    """Deutsche Schreibweise: Tausenderpunkt, Dezimalkomma."""
    return f"{x:,.{stellen}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def runden_text(t: int) -> str:
    return "1 Runde" if t == 1 else f"{t} Runden"


def jaeger_text(k: int) -> str:
    return f"{k} Jäger"


def aufzaehlung(stationen) -> str:
    teile = [str(s) for s in stationen]
    return teile[0] if len(teile) == 1 else ", ".join(teile[:-1]) + " und " + teile[-1]


def fang_kennzahl(t) -> str:
    return "nicht sicher" if t is None else f"in {runden_text(t)}"


def verdict_jagd(k: int, t, runde: int, gefangen: bool) -> tuple[str, str]:
    """Stand der abgespielten Partie: nicht zu erzwingen, gefangen oder noch unterwegs."""
    if t is None:
        verb = "reicht" if k == 1 else "reichen"
        return "warning", (f"**{jaeger_text(k)} {verb} hier nicht.** Der Flüchtige kann für immer entkommen, wie auch immer gejagt wird. "
                           f"Gezeigt sind die ersten {C.RUNDEN_OHNE_FANG} Runden: Die Jäger rücken so nah wie möglich heran (nie zwei auf dieselbe Station, "
                           "deshalb kommt nicht in jeder Runde jeder näher), und er weicht aus.")
    if gefangen:
        return "success", (f"**Gefangen nach {runden_text(t)}.** Länger als {runden_text(t)} kann er sich nicht halten, wie immer er läuft; "
                           "gegen den besten Flüchtigen geht es von keinem Start schneller.")
    verb = "fängt" if k == 1 else "fangen"
    return "info", (f"**{jaeger_text(k)} {verb} ihn** spätestens nach {runden_text(t)}. Gezeigt ist eine Partie, in der beide Seiten bestmöglich spielen; "
                    f"noch {runden_text(t - runde)} bis zum Fang.")


def verdict_warum(frei: tuple, gefangen: bool, station_bedroht: bool, station: int = C.FLUECHTIGER_STATION) -> tuple[str, str]:
    """Wohin kann der Flüchtige, nachdem die Jäger gezogen haben und er auf `station` steht?"""
    if gefangen:
        return "info", f"**Er ist schon gefangen:** Ein Jäger steht auf Station {station}."
    if frei:
        satz = f"**Station {frei[0]} ist frei.**" if len(frei) == 1 else f"**Die Stationen {aufzaehlung(frei)} sind frei.**"
        dort = "dort" if len(frei) == 1 else "dort jeweils"
        return "warning", (f"{satz} Kein Jäger steht {dort}, und keiner kommt mit einer Strecke hin. Er geht auf eine freie Station, "
                           "und im nächsten Jägerzug erreicht ihn keiner.")
    if not station_bedroht:
        return "warning", f"**Keine Nachbarstation ist frei,** aber Station {station} selbst ist nicht bedroht: Er bleibt stehen."
    return "success", (f"**Kein sicherer Platz:** Station {station} und jede ihrer Nachbarstationen ist besetzt oder bedroht. "
                       "Im nächsten Jägerzug ist er gefangen.")


def verdict_kern(plan: str, werte: tuple, werte_gesperrt: tuple, strecken_dodekaeder: int) -> tuple[str, str]:
    """Verdikt der Kernfrage für den gewählten Stadtplan; `werte_gesperrt` sind die Fangzeiten des Dodekaeder-Plans mit gesperrter Strecke."""
    k, t = jaegerzahl_aus(werte)
    if k is None:
        return "warning", f"**Auch {jaeger_text(len(werte))} reichen hier nicht.**"
    if plan == C.DODEKAEDER:
        return "warning", (f"**Dieser Stadtplan braucht {jaeger_text(k)}.** Einer und zwei reichen nicht, drei fangen ihn in höchstens {runden_text(t)}. "
                           f"Sperrt man eine der {strecken_dodekaeder} Strecken, reichen zwei (in {runden_text(werte_gesperrt[1])}).")
    if plan == C.GESPERRT:
        return "success", (f"**Hier reichen {jaeger_text(k)}**, in höchstens {runden_text(t)}. Ein Jäger reicht nicht. "
                           "Mit allen Strecken (Dodekaeder-Plan) reichen zwei nicht.")
    text = f"**Hier reichen {jaeger_text(k)}**, in höchstens {runden_text(t)}. Ein Jäger reicht nicht."
    if len(werte) > k and werte[k] is not None:
        text += f" Mit {jaeger_text(k + 1)}n sind es {runden_text(werte[k])}."
    return "success", text


def fangzeit_tabelle(werte_je_plan: dict) -> tuple[list, list]:
    """(Kopf, Zeilen): je Stadtplan die Fangzeit für 1, 2, 3 Jäger."""
    kopf = ["Stadtplan", "Stationen", *[f"{k} Jäger" for k in range(C.JAEGER_MIN, C.JAEGER_MAX + 1)]]
    zeilen = []
    for plan, werte in werte_je_plan.items():
        zeilen.append([C.NETZ_NAMEN[plan], str(netz_fuer(plan)[0]), *["nein" if t is None else runden_text(t) for t in werte]])
    return kopf, zeilen


def stellungen_tabelle(n: int = C.MAX_STATIONEN) -> tuple[list, list]:
    """(Kopf, Zeilen): Stellungen und Wachstum je Jäger bei n Stationen."""
    kopf = ["Jäger", f"Stellungen bei {n} Stationen", "Faktor zum vorigen"]
    zeilen = []
    for k in range(1, C.JAEGER_TABELLE_MAX + 1):
        faktor = "–" if k == 1 else de_zahl(stellungen(n, k) / stellungen(n, k - 1), 2)
        zeilen.append([str(k), de_zahl(stellungen(n, k)), faktor])
    return kopf, zeilen
