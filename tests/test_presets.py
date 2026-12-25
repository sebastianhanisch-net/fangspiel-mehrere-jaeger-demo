"""Schnellstart: vollständig, gültige Werte, der erste gleich den Standardwerten; Schlüssel stimmen mit den Einstellungen überein."""

import fmj_constants as C
import fmj_presets as P


def test_every_preset_has_help_and_valid_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_allowed():
    for preset in C.PRESETS.values():
        assert preset["netz"] in C.NETZ_NAMEN and C.JAEGER_MIN <= preset["jaeger"] <= C.JAEGER_MAX


def test_first_preset_equals_the_default_settings():
    erster = C.PRESETS[next(iter(C.PRESETS))]
    assert erster == {"netz": C.DEFAULT_NETZ, "jaeger": C.DEFAULT_JAEGER}


def test_setting_specs_and_preset_keys_cover_each_other():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_every_plan_has_a_preset():
    assert [p["netz"] for p in C.PRESETS.values()] == list(C.NETZ_NAMEN)


def test_default_stations_fit_every_plan():
    import fmj_evaluation as ev

    for plan in C.NETZ_NAMEN:
        n = ev.netz_fuer(plan)[0]
        assert 0 <= C.DEFAULT_A < n and 0 <= C.DEFAULT_B < n
