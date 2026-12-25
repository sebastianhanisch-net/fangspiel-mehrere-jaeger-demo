"""AppTest: Standard, jeder Schnellstart-Knopf, jeder Regler an beiden Grenzen, Permalink, Abspielen und der PDF-Knopf."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import fmj_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _ok(at):
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def _runde(at):
    return next(s for s in at.slider if (s.key or "").startswith("runde_"))


def _texte(at):
    return " ".join(x.value for x in [*at.success, *at.warning, *at.info])


def test_app_loads_with_two_hunters_on_the_dodecahedron():
    at = _fresh_app()
    assert at.session_state["netz"] == C.DODEKAEDER and at.slider(key="jaeger_zahl").value == 2
    assert _metrics(at) == {"Jäger": "2", "Fang bei bestem Spiel": "nicht sicher", "Stellungen (Jäger am Zug)": "4.200"}
    assert "**2 Jäger reichen hier nicht.**" in _texte(at) and "**Dieser Stadtplan braucht 3 Jäger.**" in _texte(at)
    assert [t.label for t in at.tabs] == ["Wie viele?", "Warum zwei auf dem Dodekaeder nicht reichen"]
    assert at.title[0].value == "🚓 Mehrere Jäger"


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert len(labels) >= 5
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


@pytest.mark.parametrize("name", list(C.PRESETS))
@pytest.mark.parametrize("k", [C.JAEGER_MIN, C.JAEGER_MAX])
def test_hunter_slider_at_both_ends_on_every_plan(name, k):
    at = _fresh_app()
    _ok(at.button(key=f"preset_{name}").click().run())
    _ok(at.slider(key="jaeger_zahl").set_value(k).run())
    erzwingbar = k == C.JAEGER_MAX
    assert _metrics(at)["Fang bei bestem Spiel"].startswith("in " if erzwingbar else "nicht")
    regler = _runde(at)
    assert regler.value == 0 and regler.min == 0 and regler.max == (C.RUNDEN_OHNE_FANG if not erzwingbar else regler.max)
    _ok(regler.set_value(regler.max).run())
    if erzwingbar:
        assert "Gefangen nach" in _texte(at)
    else:
        assert "reicht hier nicht" in _texte(at)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_station_choosers_at_both_ends_on_every_plan(name):
    at = _fresh_app()
    _ok(at.button(key=f"preset_{name}").click().run())
    n = len(at.selectbox(key="station_a").options)
    for key in ("station_a", "station_b"):
        for wert in (0, n - 1):
            _ok(at.selectbox(key=key).set_value(wert).run())
    _ok(at.selectbox(key="station_a").set_value(0).run())
    assert "Er ist schon gefangen" in _texte(at)


def test_blocked_street_preset_lets_two_hunters_catch_in_six_rounds():
    at = _fresh_app()
    _ok(at.button(key="preset_Eine Strecke gesperrt").click().run())
    assert _metrics(at)["Fang bei bestem Spiel"] == "in 6 Runden"
    regler = _runde(at)
    assert regler.max == 6
    _ok(regler.set_value(6).run())
    assert "Gefangen nach 6 Runden" in _texte(at)
    assert "Das Argument gehört zum Dodekaeder-Plan" in _texte(at)


def test_why_tab_argues_only_on_the_dodecahedron():
    at = _fresh_app()
    markdown = " ".join(m.value for m in at.markdown)
    assert "Warum zwei hier nie reichen" in markdown and "1.080" in markdown and "3.800" in markdown
    assert "Station 5 ist frei" in _texte(at)
    _ok(at.button(key="preset_Gitter 4×5").click().run())
    assert "Warum zwei hier nie reichen" not in " ".join(m.value for m in at.markdown)


def test_permalink_is_read_and_clamped():
    at = _fresh_app(netz="gitter", jaeger="3", a="7", b="19")
    assert at.session_state["netz"] == C.GITTER and at.session_state["jaeger_zahl"] == 3 and at.session_state["station_a"] == 7
    at = _fresh_app(netz="beispiel", a="19", b="-4", jaeger="9")
    assert at.session_state["station_a"] == 11 and at.session_state["station_b"] == 0 and at.session_state["jaeger_zahl"] == C.JAEGER_MAX
    at = _fresh_app(netz="unsinn", jaeger="abc")
    assert at.session_state["netz"] == C.DEFAULT_NETZ and at.session_state["jaeger_zahl"] == C.DEFAULT_JAEGER


def test_address_line_mirrors_the_settings():
    at = _fresh_app()
    _ok(at.slider(key="jaeger_zahl").set_value(3).run())
    werte = {k: (v[0] if isinstance(v, list) else v) for k, v in at.query_params.items()}
    assert werte["jaeger"] == "3" and werte["netz"] == C.DODEKAEDER


def test_changing_the_plan_clamps_the_station_choice():
    at = _fresh_app(a="15", b="18")
    _ok(at.button(key="preset_Beispielplan, 12 Stationen").click().run())
    assert at.session_state["station_a"] == C.DEFAULT_A and at.session_state["station_b"] == C.DEFAULT_B
    _ok(at.selectbox(key="station_a").set_value(11).run())
    _ok(at.button(key="preset_Gitter 4×5").click().run())
    assert at.session_state["station_a"] == C.DEFAULT_A


def test_preset_puts_the_playback_back_to_the_start():
    at = _fresh_app()
    _ok(_runde(at).set_value(7).run())
    assert _runde(at).value == 7
    _ok(at.button(key="preset_Dodekaeder-Plan").click().run())
    assert _runde(at).value == 0


def test_pdf_is_built_only_on_click_and_dropped_when_the_state_changes():
    at = _fresh_app()
    assert not at.get("download_button")
    _ok(at.button(key="pdf_knopf").click().run())
    assert at.get("download_button")
    assert at.session_state["pdf"][0][:5] == b"%PDF-"
    _ok(_runde(at).set_value(1).run())
    assert not at.get("download_button")


def test_tables_show_the_four_plans_and_positions():
    at = _fresh_app()
    erste, zweite = [t.value for t in at.table]
    assert list(erste["3 Jäger"]) == ["3 Runden", "3 Runden", "2 Runden", "2 Runden"]
    assert list(erste["2 Jäger"]) == ["nein", "6 Runden", "3 Runden", "3 Runden"]
    assert list(erste["1 Jäger"]) == ["nein"] * 4
    assert list(zweite["Stellungen bei 20 Stationen"]) == ["400", "4.200", "30.800", "177.100"]
