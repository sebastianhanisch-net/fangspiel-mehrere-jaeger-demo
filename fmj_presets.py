"""Permalink (Begrenzen), Schnellstart und der Zustand der Regler. Der Stadtplan hat keinen eigenen Regler: er wird mit dem Schnellstart oder der Adresszeile gewählt."""

from dataclasses import dataclass

import streamlit as st

import fmj_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: int | None = None
    hi: int | None = None
    options: tuple = ()           # erlaubte Werte, wenn es keine Zahlenspanne ist


SETTING_SPECS = {
    "netz": SettingSpec("netz", str, C.DEFAULT_NETZ, options=tuple(C.NETZ_NAMEN)),
    "jaeger_zahl": SettingSpec("jaeger", int, C.DEFAULT_JAEGER, C.JAEGER_MIN, C.JAEGER_MAX),
    "station_a": SettingSpec("a", int, C.DEFAULT_A, 0, C.MAX_STATIONEN - 1),
    "station_b": SettingSpec("b", int, C.DEFAULT_B, 0, C.MAX_STATIONEN - 1),
}
PRESET_KEYS = {"netz": "netz", "jaeger": "jaeger_zahl", "a": "station_a", "b": "station_b"}
RUNDE_PRAEFIX = "runde_"          # Abspielregler, je Stadtplan und Jägerzahl ein eigener Schlüssel


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen; Unbekanntes wird ignoriert, Zahlen auf die Grenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            if spec.options and value not in spec.options:
                continue
            if spec.lo is not None:
                value = max(spec.lo, value)
            if spec.hi is not None:
                value = min(spec.hi, value)
            st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def stationen_begrenzen(n: int):
    """Die Stationswahl auf die Stationen des Stadtplans begrenzen (vor dem Zeichnen der Regler aufrufen)."""
    for state_key in ("station_a", "station_b"):
        st.session_state[state_key] = max(0, min(n - 1, int(st.session_state[state_key])))


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def abspielen_zuruecksetzen():
    for key in [k for k in st.session_state if str(k).startswith(RUNDE_PRAEFIX)]:
        del st.session_state[key]


def apply_preset(name):
    """Setzt jeden Regler (ein Eintrag ohne Wert meint den Standardwert) und stellt das Abspielen an den Anfang."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)
    abspielen_zuruecksetzen()


def aktives_preset():
    """Name des Schnellstart-Eintrags, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
               for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; der aktive Eintrag ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Einen Stadtplan laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
