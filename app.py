"""Mehrere Jäger - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Wie viele Jäger braucht ein Netz? Mehrere Jäger verfolgen einen Flüchtigen auf einem Stadtplan, alle sehen einander (Cops and Robbers). Auf dem Dodekaeder-Plan
reichen zwei nicht, drei fangen ihn; wird eine Strecke gesperrt, reichen zwei. Die Fangzeiten bis drei Jäger werden live über alle Stellungen gerechnet.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pandas  # noqa: F401  früh geladen, damit kein Lauf beim Kaltstart ein halb geladenes Modul sieht
import streamlit as st

import fmj_constants as C
import fmj_evaluation as ev
from fmj_layout import dunkles_design, kopf_css
from fmj_loeser import Loesung
from fmj_partie import pfeile, verlauf
from fmj_pdf_export import bericht
from fmj_plot import stadtplan
from fmj_presets import (
    RUNDE_PRAEFIX,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    stationen_begrenzen,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Mehrere Jäger – Sebastian Hanisch", layout="wide")


@st.cache_resource(show_spinner=False)
def _loesung(plan, k):
    return Loesung(ev.netz_fuer(plan), k)


@st.cache_resource(show_spinner=False)
def _verlauf(plan, k):
    return verlauf(_loesung(plan, k), C.RUNDEN_OHNE_FANG)


@st.cache_data(show_spinner=False)
def _zeiten(plan):
    return tuple(_loesung(plan, k).fangzeit() for k in range(C.JAEGER_MIN, C.JAEGER_MAX + 1))


@st.cache_data(show_spinner=False)
def _fangbar(plan, k):
    return ev.fangbare_stellungen(_loesung(plan, k))


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in fmj_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🚓 Mehrere Jäger")

werte_dodekaeder = _zeiten(C.DODEKAEDER)
werte_gesperrt = _zeiten(C.GESPERRT)
netz_dodekaeder = ev.netz_fuer(C.DODEKAEDER)

st.markdown(
    f"""
Fahndung in einer erfundenen Stadt: Mehrere **Jäger** suchen einen **Flüchtigen** auf einem **Stadtplan** aus Stationen und Strecken, und alle sehen einander die ganze Zeit (Fachname des Spiels:
*Cops and Robbers*). Auf dem **Dodekaeder-Plan** ({netz_dodekaeder[0]} Stationen mit je drei Strecken) reichen zwei Jäger nicht, drei fangen ihn in höchstens
{ev.runden_text(werte_dodekaeder[2])}; wird **eine** Strecke gesperrt, reichen zwei (in {ev.runden_text(werte_gesperrt[1])}). Weiter unten folgen **Wo die Annahmen enden** und die
**Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Jagd mit mehreren Jägern", expanded=True):
    st.markdown(
        """
1. **Start:** Erst wählen die Jäger ihre Stationen, dann der Flüchtige seine. Mehrere Jäger dürfen auf einer Station stehen.
2. **Runde:** Erst ziehen alle Jäger, dann der Flüchtige, jeder höchstens eine Strecke. Stehenbleiben ist erlaubt. Der Flüchtige geht nie auf eine Station mit einem Jäger.
3. **Fang:** Zieht ein Jäger auf die Station des Flüchtigen, ist die Jagd vorbei.
4. **Der Gegner:** Der Flüchtige dieser Demo spielt bestmöglich, als kennte er jeden Plan der Jäger. Die Jäger sprechen sich ab und sehen alles.
5. **Fangzeit:** die kleinste Zahl von Runden, in der die Jäger den Fang sicher erzwingen können. Gibt es keine, ist der Fang nicht zu erzwingen.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, der aktive Eintrag ist hervorgehoben

plan = st.session_state["netz"]
netz = ev.netz_fuer(plan)
n = netz[0]
stationen_begrenzen(n)
positionen = ev.positionen(plan)
gesperrt = ev.gesperrte(plan)
gesperrt_name = f"Gesperrte Strecke {C.GESPERRTE_STRECKE[0]}–{C.GESPERRTE_STRECKE[1]}"
with st.sidebar:
    st.caption(f"Geladen: {C.NETZ_NAMEN[plan]}, {n} Stationen, {len(netz[1])} Strecken.")

reiter_wie_viele, reiter_warum = st.tabs(["Wie viele?", "Warum zwei auf dem Dodekaeder nicht reichen"])

# --- Reiter 1: Wie viele? -------------------------------------------------------------------------------------------------------------------

with reiter_wie_viele:
    st.markdown(f"**{C.NETZ_NAMEN[plan]}:** {n} Stationen, {len(netz[1])} Strecken.")
    spalte_k, spalte_runde = st.columns(2)
    k = spalte_k.slider("Zahl der Jäger", C.JAEGER_MIN, C.JAEGER_MAX, key="jaeger_zahl", help="So viele Jäger suchen gemeinsam.")
    loesung = _loesung(plan, k)
    staende = _verlauf(plan, k)
    runden_max = len(staende) - 1
    fangzeit = loesung.fangzeit()
    if runden_max > 0:
        runde = spalte_runde.slider("Runde", 0, runden_max, key=f"{RUNDE_PRAEFIX}{plan}_{k}",
                                    help="Runde für Runde abspielen: erst ziehen die Jäger, dann der Flüchtige.")
    else:
        runde = 0
    stand = staende[runde]

    m1, m2, m3 = st.columns(3)
    m1.metric("Jäger", k)
    m2.metric("Fang bei bestem Spiel", ev.fang_kennzahl(fangzeit))
    m3.metric("Stellungen (Jäger am Zug)", ev.de_zahl(ev.stellungen(n, k)),
              delta=None if k == 1 else f"×{ev.de_zahl(ev.stellungen(n, k) / ev.stellungen(n, k - 1), 2)} gegen {ev.jaeger_text(k - 1)}", delta_color="off")
    jagd_art, jagd_text = ev.verdict_jagd(k, fangzeit, runde, stand.gefangen)
    getattr(st, jagd_art)(jagd_text)

    schritte = pfeile(staende[runde - 1], stand) if runde > 0 else []
    legende = "Blaue Quadrate: Jäger. Oranger Kreis: Flüchtiger. Die Zahlen sind die Nummern der Stationen."
    if runde > 0:
        legende += " Die Pfeile zeigen die Züge dieser Runde: blau die Jäger, orange der Flüchtige."
    if gesperrt:
        legende += " Die gepunktete Strecke ist gesperrt."
    st.plotly_chart(
        stadtplan(netz, positionen, jaeger=stand.jaeger, fluechtiger=stand.fluechtiger, pfeile=schritte, markiert=gesperrt, markiert_name=gesperrt_name,
                  markiert_strich="dot", hoehe=ev.plan_hoehe(plan)),
        width="stretch", key=f"stadtplan_{plan}_{k}_{runde}", config={"displayModeBar": False},
    )
    st.caption(legende)

    # PDF unter dem Hauptbild, erzeugt erst auf Klick
    stand_pdf = (plan, k, runde)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        kopf, zeilen = ev.fangzeit_tabelle({p: _zeiten(p) for p in C.NETZ_NAMEN})
        daten = bericht(
            "Mehrere Jäger",
            zeilen=[("Stadtplan", C.NETZ_NAMEN[plan]), ("Zahl der Jäger", k), ("Runde", runde), ("Fang bei bestem Spiel", ev.fang_kennzahl(fangzeit))],
            plan=dict(netz=netz, positionen=positionen, jaeger=stand.jaeger, fluechtiger=stand.fluechtiger, markiert=gesperrt),
            legende=legende,
            verdikte=[jagd_text, ev.verdict_kern(plan, _zeiten(plan), werte_gesperrt, len(netz_dodekaeder[1]))[1]],
            tabellen=[("Fangzeit je Stadtplan und Jägerzahl", kopf, zeilen)],
            fussnote="Demo von Sebastian Hanisch, sebastianhanisch.net. Erfundene Stadtpläne; der Flüchtige spielt bestmöglich.",
        )
        st.session_state["pdf"] = (daten, stand_pdf)
    if st.session_state.get("pdf", (None, None))[1] == stand_pdf:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="mehrere-jaeger.pdf", mime="application/pdf", key="pdf_laden")

# --- Reiter 2: Warum zwei auf dem Dodekaeder nicht reichen -------------------------------------------------------------------------------------

with reiter_warum:
    st.markdown(f"**{C.NETZ_NAMEN[plan]}.** Die Jäger haben gezogen, er ist dran. Der Flüchtige steht auf Station {C.FLUECHTIGER_STATION}.")
    spalte_a, spalte_b = st.columns(2)
    a = spalte_a.selectbox("Station von Jäger J1", options=list(range(n)), key="station_a")
    b = spalte_b.selectbox("Station von Jäger J2", options=list(range(n)), key="station_b")
    gefangen = C.FLUECHTIGER_STATION in (a, b)
    bedroht = ev.bedrohte(netz, (a, b))
    frei = () if gefangen else ev.freie_nachbarn(netz, C.FLUECHTIGER_STATION, (a, b))
    warum_art, warum_text = ev.verdict_warum(frei, gefangen, C.FLUECHTIGER_STATION in bedroht)
    getattr(st, warum_art)(warum_text)
    st.plotly_chart(
        stadtplan(netz, positionen, jaeger=(a, b), fluechtiger=C.FLUECHTIGER_STATION, bedroht=bedroht, frei=frei,
                  beschriftung={w: "frei" for w in frei}, markiert=gesperrt, markiert_name=gesperrt_name, markiert_strich="dot", hoehe=ev.plan_hoehe(plan)),
        width="stretch", key=f"warum_{plan}_{a}_{b}", config={"displayModeBar": False},
    )
    st.caption("Blaue Quadrate: die zwei Jäger. Oranger Kreis: Flüchtiger. Blauer Rahmen: Station, auf der ein Jäger steht oder die er mit einer Strecke erreicht. "
               "Grüner Ring mit „frei“: Nachbarstation, die keiner erreicht.")
    if plan == C.DODEKAEDER:
        fangbar, alle = _fangbar(C.DODEKAEDER, 2)
        hoechstens = 2 * len(ev.bedrohte(netz, (C.FLUECHTIGER_STATION,)))
        st.markdown(
            f"""
**Warum zwei hier nie reichen:** Kein Rundweg auf diesem Plan hat weniger als fünf Strecken. Darum bedroht ein Jäger, der nicht auf der Station des Flüchtigen steht, höchstens **eine** ihrer drei
Nachbarstationen, und zwei Jäger lassen mindestens eine frei. Die freie Station grenzt an keinen Jäger, dort beginnt dasselbe von vorn. Am Anfang findet er eine solche Station, weil zwei Jäger
höchstens {hoechstens} der {n} Stationen bedrohen.

Gerechnet: Von den {ev.de_zahl(alle)} Stellungen ohne Fang (Jäger am Zug, zwei Jäger) sind nur {ev.de_zahl(fangbar)} zu gewinnen (Jäger nicht unterschieden), nämlich die, in denen er schon neben einem Jäger steht.
"""
        )
    else:
        st.info(f"Das Argument gehört zum Dodekaeder-Plan. Hier ({C.NETZ_NAMEN[plan]}) reichen zwei Jäger, siehe den Reiter „Wie viele?“.")

sync_query_params({"netz": plan, "jaeger_zahl": k, "station_a": a, "station_b": b})

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie viele Jäger braucht dieser Stadtplan?")
kern_art, kern_text = ev.verdict_kern(plan, _zeiten(plan), werte_gesperrt, len(netz_dodekaeder[1]))
getattr(st, kern_art)(kern_text)
links, rechts = st.columns(2)
with links:
    st.markdown("**Fangzeit je Stadtplan und Zahl der Jäger**")
    kopf, zeilen = ev.fangzeit_tabelle({p: _zeiten(p) for p in C.NETZ_NAMEN})
    st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
    st.caption(f"„nein“: kein sicherer Fang. Mit vier Jägern sind es auf dem Dodekaeder-Plan {ev.runden_text(C.DODEKAEDER_RUNDEN_VIER_JAEGER)}.")
with rechts:
    st.markdown(f"**Wie die Zahl der Stellungen mit jedem Jäger wächst ({C.MAX_STATIONEN} Stationen)**")
    kopf, zeilen = ev.stellungen_tabelle()
    st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
    st.caption("Stellungen mit den Jägern am Zug, gefangene mitgezählt, die Jäger nicht unterschieden.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| **Alle sehen einander die ganze Zeit.** | Ohne Sicht wissen die Jäger nicht, wo er ist; die Zahlen dieser Seite gelten dann nicht. | „Das Netz räumen“ |
| **Der Flüchtige spielt bestmöglich.** | Ein Mensch macht Fehler und kann dann auch gefangen werden, wo der Fang nicht zu erzwingen ist. | – |
| **Eine gesperrte Strecke genügt.** | Nachgerechnet ist es für den Dodekaeder-Plan, für jede seiner Strecken. Über andere Netze sagt diese Seite nichts. | – |
| **Höchstens 20 Stationen.** | Die Zahl der Stellungen wächst mit jedem Jäger vervielfacht; große Netze rechnet diese Demo nicht. | – |
| **Drei Jäger genügen auf kreuzungsfreien Netzen.** | Das gilt für zusammenhängende Netze und ist ein Satz aus der Literatur (siehe unten), hier nicht nachgerechnet. | – |
| **Rechenweg und der Fall mit einem Jäger.** | Beides kommt hier nur am Rand vor; dafür gibt es eigene Demos. | „Vom Fang aus rückwärts“, „Ein Jäger reicht nicht immer“ |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist der Stadtplan als Graph und die Zahl $k$ der Jäger; gesucht ist, ob der Fang sicher ist und in wie vielen Runden.

| Symbol | Bedeutung |
|---|---|
| $N[v]$ | die Station $v$ und alle Stationen, die eine Strecke mit ihr verbindet |
| $c = (c_1, \dots, c_k)$ | Stationen der Jäger |
| $N[c]$ | $N[c_1] \times \dots \times N[c_k]$, alle gemeinsamen Jägerzüge |
| $r$ | Station des Flüchtigen |
| $T(c, r)$ | Runden bis zum Fang bei bestem Spiel, Jäger am Zug; $\infty$ heißt nicht zu erzwingen |
| $T^\ast$ | garantierte Fangzeit beim besten Start |

**Gleichung.** $T(c, r) = 0$, falls ein Jäger auf $r$ steht, und sonst

$$T(c, r) = \min_{c' \in N[c]} \begin{cases} 1 & \text{falls ein } c'_i = r \\ 1 + \max_{r' \in N[r] \setminus \{c'_1, \dots, c'_k\}} T(c', r') & \text{sonst} \end{cases}$$

Gesucht ist die kleinste Lösung; die Demo baut sie Runde für Runde auf. Die Fangzeit ist $T^\ast = \min_c \max_{r \notin \{c_i\}} T(c, r)$. Die kleinste Zahl $k$ mit $T^\ast < \infty$ heißt
**Cop Number** des Netzes.

**Stellungen.** Unterscheidet man die Jäger nicht, gibt es $\binom{n+k-1}{k} \cdot n$ Stellungen mit den Jägern am Zug ($n$ Stationen). Die Demo rechnet mit unterschiedenen Jägern, also mit $n^{k+1}$ Feldern:
bei 20 Stationen und 3 Jägern sind das 160.000.

**Rechenaufwand.** Petr, Portier und Versteegen geben ein Verfahren an, das in $O(k \cdot n^{k+2})$ Schritten entscheidet, ob $k$ Jäger reichen (arXiv:2112.07449). Ist $k$ Teil der Eingabe, ist die Frage
EXPTIME-vollständig (W. B. Kinnersley, *Cops and Robbers is EXPTIME-complete*, arXiv:1309.5405).

**Kreuzungsfreie Netze.** Nach Aigner und Fromme (1984), so wiedergegeben bei Bosek u. a. (arXiv:1709.05904, S. 3), genügen auf zusammenhängenden planaren Netzen stets drei Jäger. Das ist eine obere
Schranke: nötig sind drei nicht immer.

**Gleichstände.** Start: kleinste Fangzeit, dann möglichst viele verschiedene Stationen, dann größter kleinster Abstand der Jäger, dann kleinste Nummern. Jägerzug: kleinster schlimmster Rang, dann
wenigste bewegte Jäger, dann kleinste Nummern. Flüchtiger: größter Rang, dann größter Abstand zu den Jägern, dann kleinste Nummer.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html)."
)
