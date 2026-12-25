"""Konstanten: die vier Stadtpläne, Regler-Grenzen, Schnellstart und die festen Zahlen, die die App nennt (tests/test_claims.py rechnet jede nach)."""

# Die vier Stadtpläne
DODEKAEDER, GESPERRT, BEISPIEL, GITTER = "dodekaeder", "gesperrt", "beispiel", "gitter"
NETZ_NAMEN = {
    DODEKAEDER: "Dodekaeder-Plan",
    GESPERRT: "Dodekaeder-Plan mit gesperrter Strecke",
    BEISPIEL: "Beispielplan (Zufalls-Seed 37)",
    GITTER: "Gitter 4×5",
}
GESPERRTE_STRECKE = (0, 1)
BEISPIEL_ZEILEN, BEISPIEL_SPALTEN, BEISPIEL_SEED = 3, 4, 37
GITTER_ZEILEN, GITTER_SPALTEN = 4, 5

JAEGER_MIN, JAEGER_MAX = 1, 3
JAEGER_TABELLE_MAX = 4                  # so viele Jäger zeigt die Stellungen-Tabelle
RUNDEN_OHNE_FANG = 10                   # so viele Runden zeigt die App, wenn der Fang nicht zu erzwingen ist
MAX_STATIONEN = 20                      # größtes Netz
FLUECHTIGER_STATION = 0                 # im zweiten Reiter steht der Flüchtige hier

DEFAULT_NETZ, DEFAULT_JAEGER = DODEKAEDER, 2
DEFAULT_A, DEFAULT_B = 1, 4

PRESETS = {
    "Dodekaeder-Plan": {"netz": DODEKAEDER, "jaeger": DEFAULT_JAEGER},
    "Eine Strecke gesperrt": {"netz": GESPERRT, "jaeger": DEFAULT_JAEGER},
    "Beispielplan, 12 Stationen": {"netz": BEISPIEL, "jaeger": DEFAULT_JAEGER},
    "Gitter 4×5": {"netz": GITTER, "jaeger": DEFAULT_JAEGER},
}
PRESET_HELP = {
    "Dodekaeder-Plan": "20 Stationen mit je 3 Strecken, kreuzungsfrei gezeichnet. Hier reichen zwei Jäger nicht.",
    "Eine Strecke gesperrt": "Derselbe Plan ohne die Strecke 0–1. Jetzt reichen zwei Jäger.",
    "Beispielplan, 12 Stationen": "Ein erfundener Stadtplan auf einem Raster von 3 mal 4 Stationen.",
    "Gitter 4×5": "Alle Stationen eines Rasters mit 4 Zeilen und 5 Spalten sind mit ihren Nachbarn verbunden.",
}

# Mit vier Jägern auf dem Dodekaeder-Plan (die App regelt nur bis drei; test_claims rechnet nach)
DODEKAEDER_RUNDEN_VIER_JAEGER = 2
