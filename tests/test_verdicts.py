"""Verdikte als reine Funktionen: Art und jede Zahl im Text, an handgesetzten Werten."""

import fmj_constants as C
import fmj_evaluation as ev


def test_hunt_not_forcible():
    art, text = ev.verdict_jagd(2, None, 4, False)
    assert art == "warning" and "**2 Jäger reichen hier nicht.**" in text and f"ersten {C.RUNDEN_OHNE_FANG} Runden" in text
    assert "**1 Jäger reicht hier nicht.**" in ev.verdict_jagd(1, None, 0, False)[1]


def test_hunt_running():
    art, text = ev.verdict_jagd(3, 3, 1, False)
    assert art == "info" and "**3 Jäger fangen ihn** spätestens nach 3 Runden" in text and "noch 2 Runden bis zum Fang" in text
    assert "noch 1 Runde bis" in ev.verdict_jagd(2, 6, 5, False)[1]
    assert "**1 Jäger fängt ihn**" in ev.verdict_jagd(1, 4, 0, False)[1]


def test_hunt_caught():
    art, text = ev.verdict_jagd(2, 6, 6, True)
    assert art == "success" and "Gefangen nach 6 Runden" in text and "Länger als 6 Runden" in text


def test_why_two_is_not_enough_variants():
    assert ev.verdict_warum((), True, False) == ("info", f"**Er ist schon gefangen:** Ein Jäger steht auf Station {C.FLUECHTIGER_STATION}.")
    art, text = ev.verdict_warum((5,), False, True)
    assert art == "warning" and "**Station 5 ist frei.**" in text
    art, text = ev.verdict_warum((1, 5), False, False)
    assert art == "warning" and "**Die Stationen 1 und 5 sind frei.**" in text
    art, text = ev.verdict_warum((), False, False)
    assert art == "warning" and "bleibt stehen" in text
    art, text = ev.verdict_warum((), False, True)
    assert art == "success" and "Im nächsten Jägerzug ist er gefangen" in text


def test_core_question_dodecahedron_names_blocked_street_result():
    art, text = ev.verdict_kern(C.DODEKAEDER, (None, None, 3), (None, 6, 3), 30)
    assert art == "warning" and "**Dieser Stadtplan braucht 3 Jäger.**" in text
    assert "höchstens 3 Runden" in text and "eine der 30 Strecken" in text and "in 6 Runden" in text


def test_core_question_other_plans():
    art, text = ev.verdict_kern(C.GESPERRT, (None, 6, 3), (None, 6, 3), 30)
    assert art == "success" and "**Hier reichen 2 Jäger**, in höchstens 6 Runden" in text and "reichen zwei nicht" in text
    art, text = ev.verdict_kern(C.GITTER, (None, 3, 2), (None, 6, 3), 30)
    assert art == "success" and "höchstens 3 Runden" in text and "Mit 3 Jägern sind es 2 Runden" in text
    assert ev.verdict_kern(C.BEISPIEL, (None, None, None), (None, 6, 3), 30) == ("warning", "**Auch 3 Jäger reichen hier nicht.**")


def test_counts_and_formats():
    assert ev.de_zahl(177100) == "177.100" and ev.de_zahl(10.5, 2) == "10,50" and ev.de_zahl(400) == "400"
    assert ev.runden_text(1) == "1 Runde" and ev.runden_text(2) == "2 Runden"
    assert ev.fang_kennzahl(None) == "nicht sicher" and ev.fang_kennzahl(3) == "in 3 Runden"
    assert ev.aufzaehlung((1, 4, 5)) == "1, 4 und 5"
    assert ev.jaegerzahl_aus((None, 3, 2)) == (2, 3) and ev.jaegerzahl_aus((None, None)) == (None, None)


def test_threatened_and_free_stations_by_hand(dod):
    assert ev.bedrohte(dod, (1,)) == (0, 1, 2, 7)
    assert ev.freie_nachbarn(dod, 0, (1, 4)) == (5,)
    assert ev.freie_nachbarn(dod, 0, (9, 12)) == (1, 4, 5)
