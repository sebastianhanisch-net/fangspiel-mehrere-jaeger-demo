"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktiver Eintrag hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jede Einstellung aus SETTING_SPECS mit dem Eintrag). Die Regler stehen hier in den Reitern, nicht in der
Seitenleiste; der Test unten stellt sicher, dass jeder Regler ausser dem Abspielregler in SETTING_SPECS steht, sonst bliebe ein Eintrag trotz Änderung markiert."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import fmj_constants as C
import fmj_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
STELLBARE = [k for k in P.SETTING_SPECS if k != "netz"]          # „netz“ hat keinen Regler, nur Schnellstart und Adresszeile


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der App")


def _anders(at, key):
    spec = P.SETTING_SPECS[key]
    regler = _regler(at, key)
    ziel = spec.hi if regler.value != spec.hi else spec.lo
    if key.startswith("station_"):
        ziel = min(ziel, len(regler.options) - 1)
        if ziel == regler.value:
            ziel = 0
    return regler.set_value(ziel)


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_beim_start_ist_genau_der_erste_eintrag_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklickter_eintrag_ist_hervorgehoben_und_bleibt_es(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jeder_regler_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at, art) if w.key}
    fehlt = {k for k in schluessel if not k.startswith(P.RUNDE_PRAEFIX)} - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS"


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_ein_eintrag_setzt_jede_einstellung(name):
    at = _app()
    for key in STELLBARE:
        _anders(at, key)
    at.run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    preset_key_of = {state_key: key for key, state_key in P.PRESET_KEYS.items()}
    for state_key, spec in P.SETTING_SPECS.items():
        erwartet = C.PRESETS[name].get(preset_key_of.get(state_key), spec.default)
        assert at.session_state[state_key] == erwartet, (name, state_key)
    assert _typen(at)[name] == "primary"


@pytest.mark.parametrize("state_key", STELLBARE)
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(state_key):
    at = _app()
    _anders(at, state_key).run()
    assert not at.exception
    assert "primary" not in _typen(at).values()
    name = next(iter(C.PRESETS))
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"
