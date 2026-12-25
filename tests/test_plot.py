"""Stadtplan-Bild und PDF: Formen, Farben, Beschriftungen, feste Achsen, bedrohte und freie Stationen, Pfeile, gesperrte Strecke."""

import fmj_constants as C
import fmj_evaluation as ev
import fmj_pdf_export as P
import fmj_plot as V

DOD = ev.netz_fuer(C.DODEKAEDER)
POS = ev.positionen(C.DODEKAEDER)


def spur(fig, name):
    return next(t for t in fig.data if t.name == name)


def texte(fig):
    return [a.text for a in fig.layout.annotations if a.text]


def test_shapes_and_colours_never_only_colour():
    fig = V.stadtplan(DOD, POS, jaeger=(8, 13), fluechtiger=0)
    assert spur(fig, "Jäger").marker.symbol == "square" and spur(fig, "Jäger").marker.color == V.FARBE_JAEGER
    assert spur(fig, "Flüchtiger").marker.symbol == "circle" and spur(fig, "Flüchtiger").marker.color == V.FARBE_FLUECHTIGER
    assert texte(fig) == ["Flüchtiger", "J1", "J2"]
    assert len(spur(fig, "Station").x) == 20 and list(spur(fig, "Station").text) == [str(i) for i in range(20)]


def test_fixed_axes_equal_scale_no_drag():
    fig = V.stadtplan(DOD, POS)
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
    assert fig.layout.yaxis.scaleanchor == "x" and fig.layout.yaxis.scaleratio == 1 and fig.layout.dragmode is False


def test_threatened_and_free_stations_have_their_own_shapes():
    fig = V.stadtplan(DOD, POS, jaeger=(1, 4), fluechtiger=0, bedroht=ev.bedrohte(DOD, (1, 4)), frei=(5,), beschriftung={5: "frei"})
    bedroht, frei = spur(fig, "Von Jägern bedroht"), spur(fig, "Freie Nachbarstation")
    assert bedroht.marker.symbol == "square-open" and frei.marker.symbol == "circle-open" and len(frei.x) == 1
    assert "frei" in texte(fig)


def test_shared_station_and_caught_fugitive_labels():
    fig = V.stadtplan(DOD, POS, jaeger=(19, 19), fluechtiger=19)
    assert "J1 + J2 fangen ihn" in texte(fig)
    assert spur(fig, "Flüchtiger").marker.size < spur(fig, "Jäger").marker.size
    assert "J1 fängt ihn" in texte(V.stadtplan(DOD, POS, jaeger=(19, 3), fluechtiger=19))


def test_arrows_coloured_by_mover():
    fig = V.stadtplan(DOD, POS, pfeile=[(0, 1, "jaeger"), (2, 3, "fluechtiger")])
    farben = [a.arrowcolor for a in fig.layout.annotations if a.showarrow]
    assert farben == [V.FARBE_JAEGER, V.FARBE_FLUECHTIGER]
    assert V.stadtplan(DOD, POS, pfeile=[(0, 1)]).layout.annotations[0].arrowcolor == V.FARBE_PFEIL


def test_blocked_street_is_drawn_dotted_apart_from_the_others():
    gesperrt = ev.netz_fuer(C.GESPERRT)
    fig = V.stadtplan(gesperrt, POS, markiert=ev.gesperrte(C.GESPERRT), markiert_name="Gesperrte Strecke 0–1", markiert_strich="dot")
    marke = spur(fig, "Gesperrte Strecke 0–1")
    assert marke.line.dash == "dot" and marke.line.color == V.FARBE_MARKIERT
    assert len(spur(fig, "Strecke").x) == 3 * len(gesperrt[1]) == 3 * 29
    assert ev.gesperrte(C.DODEKAEDER) == []


def test_every_plan_draws():
    for plan in C.NETZ_NAMEN:
        V.stadtplan(ev.netz_fuer(plan), ev.positionen(plan), jaeger=(0, 1, 2), fluechtiger=3, hoehe=ev.plan_hoehe(plan))


def test_pdf_report_with_map_and_table():
    daten = P.bericht("Titel – „Ü“ →", zeilen=[("a", 1)], legende="Legende",
                      plan=dict(netz=DOD, positionen=POS, jaeger=(19, 19), fluechtiger=19, markiert=[C.GESPERRTE_STRECKE]),
                      verdikte=["**Ja** ≤ 3"], tabellen=[("T", ["x", "y"], [["1", "2"]])], fussnote="Fuß")
    assert daten[:5] == b"%PDF-" and len(daten) > 2000
    assert P.latin1("**a** – → ∞ ≤ „x“ 漢") == 'a - -> unendlich <= "x" ?'
    assert P._rgb("#1f6fd1") == (31, 111, 209) and P._rgb("rgba(242,142,43,0.30)") == (242, 142, 43)
