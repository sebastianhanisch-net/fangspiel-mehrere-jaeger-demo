# Mehrere Jäger – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fangspiel-mehrere-jaeger-demo.streamlit.app/)**

Demo der Reihe „Fangen und Entkommen“ (Bereich Spieltheorie) auf der Website „Sebastian Hanisch – Operations Research und Machine Learning“. In einer erfundenen Stadt suchen mehrere **Jäger** einen **Flüchtigen** auf
einem **Stadtplan** aus Stationen und Strecken; alle sehen einander die ganze Zeit. Das Spiel heißt in der Literatur *Cops and Robbers*. Man kann eine Partie Runde für Runde abspielen.

## Kernfrage

Wie viele Jäger braucht ein Netz?

Auf dem **Dodekaeder-Plan** (20 Stationen mit je drei Strecken, kreuzungsfrei gezeichnet) reichen zwei Jäger nicht, drei fangen den Flüchtigen in höchstens 3 Runden. Sperrt man **eine** beliebige Strecke dieses Plans
(alle 30 Strecken nachgerechnet), reichen zwei, in höchstens 6 Runden.

## Modell

* Stationen und Strecken (ein Netz). Erst wählen die Jäger ihre Stationen, **dann** der Flüchtige seine; alle sehen sich von Anfang an.
* Je Runde ziehen erst alle Jäger, dann der Flüchtige, jeder höchstens eine Strecke; Stehenbleiben ist erlaubt. Der Flüchtige geht nie auf einen Jäger. Mehrere Jäger dürfen auf einer Station stehen.
* Gefangen ist er, wenn ein Jäger auf seine Station zieht. Die **Fangzeit** ist die kleinste Rundenzahl, in der die Jäger den Fang erzwingen; der Flüchtige spielt dabei bestmöglich, als kennte er jeden Plan.

Die Gleichung steht im 📐-Expander der App.

## Methodik

* **Rückwärtsrechnung** über alle Stellungen (`fmj_loeser.py`, numpy): ein Feld mit n^(k+1) Einträgen (Jäger unterschieden). Am Regler-Maximum (3 Jäger, 20 Stationen) sind es 160 000 Einträge, das Rangfeld belegt 320 kB.
  Auf dem Entwicklungsrechner dauert eine solche Rechnung nur Bruchteile einer Sekunde (grobe Angabe; kein Test).
* **Abspielen:** Ist der Fang zu erzwingen, eine schlimmste Partie bis zum Fang. Sonst die ersten 10 Runden: die Jäger rücken der Reihe nach höchstens eine Strecke so nah wie möglich an den Flüchtigen heran, nie zwei auf dieselbe Station
  (deshalb kommt nicht in jeder Runde jeder näher), und der Flüchtige folgt der Rechnung. Ohne diese Zusatzregel liefen zwei Jäger auf dem Dodekaeder-Plan ab der dritten Runde auf derselben Station.
* **Gleichstandsregeln:** Start: kleinste Fangzeit, dann meiste verschiedene Stationen, dann größter kleinster Abstand, dann kleinste Nummern. Jäger: kleinster schlimmster Rang, dann wenigste bewegte Jäger, dann kleinste Nummern.
  Flüchtiger: größter Rang (nie fangbar zuerst), dann größter Abstand, dann kleinste Nummer.

## Befunde (gemessen, keine Behauptungen)

Fangzeit je Stadtplan („nein“: nicht zu erzwingen), `tests/test_claims.py::test_catch_times_of_the_four_plans`:

| Stadtplan | Stationen | 1 Jäger | 2 Jäger | 3 Jäger |
|---|---|---|---|---|
| Dodekaeder-Plan | 20 | nein | nein | 3 Runden |
| derselbe, Strecke 0–1 gesperrt | 20 | nein | 6 Runden | 3 Runden |
| Beispielplan (Zufalls-Seed 37) | 12 | nein | 3 Runden | 2 Runden |
| Gitter 4×5 | 20 | nein | 3 Runden | 2 Runden |

| Frage | Befund | Test (`tests/test_claims.py`, exakt) |
|---|---|---|
| Dodekaeder-Plan, vier Jäger | 2 Runden | `test_four_hunters_on_the_dodecahedron_need_two_rounds` |
| Eine beliebige Strecke des Dodekaeder-Plans gesperrt | alle 30 Strecken: ein Jäger reicht nicht, zwei fangen in 6 Runden | `test_blocking_any_one_of_the_thirty_streets_lets_two_hunters_catch_in_six_rounds` |
| Stellungen, Jäger nicht unterschieden, Jäger am Zug, bei 20 Stationen und 1 bis 4 Jägern | 400, 4.200, 30.800 und 177.100; Faktor zum vorigen 10,50, 7,33 und 5,75 | `test_positions_table` |
| Stellungen ohne Fang auf dem Dodekaeder-Plan, die zwei Jäger gewinnen (Jäger nicht unterschieden) | 1.080 von 3.800, nämlich genau die, in denen der Flüchtige schon neben einem Jäger steht | `test_fangbar_counts_on_the_dodecahedron` |
| Dasselbe mit einem Jäger | 60 von 380 | `test_fangbar_counts_on_the_dodecahedron` |
| 40 Stadtpläne mit 12 Stationen (Zufalls-Seed 1 bis 40) | alle brauchen genau zwei Jäger, Fangzeit 2 bis 3 Runden | `test_twelve_station_and_city_plans_need_two_hunters_on_forty_plans` |

**Warum zwei auf dem Dodekaeder-Plan nie reichen** (auch ohne Rechnung): Kein Rundweg hat weniger als fünf Strecken. Darum bedroht ein Jäger, der nicht auf der Station des Flüchtigen steht, höchstens eine ihrer drei
Nachbarstationen; zwei Jäger lassen mindestens eine frei. Die freie Station grenzt an keinen Jäger, dort beginnt dasselbe von vorn. Am Anfang findet er eine solche Station, weil zwei Jäger höchstens 8 der 20 Stationen bedrohen.
Alle Teile dieses Arguments prüfen `tests/test_kern.py`.

## Ehrliche Grenzen

* Netze bis 20 Stationen. Die Rechnung wächst mit jedem Jäger vervielfacht.
* „Eine gesperrte Strecke genügt“ gilt für den Dodekaeder-Plan. Über andere Netze sagt die Demo nichts.
* Dass auf zusammenhängenden kreuzungsfreien Netzen drei Jäger immer genügen, ist ein Satz aus der Literatur (Aigner und Fromme 1984, so wiedergegeben bei Bosek u. a., arXiv:1709.05904, S. 3), hier nicht nachgerechnet. Er sagt nicht, dass drei nötig sind.
* Die Jäger dürfen sich absprechen und sehen alles. Der Flüchtige spielt bestmöglich; ein Mensch macht Fehler.
* Die abgespielte Partie folgt festen Gleichstandsregeln; andere gleich gute Züge sind möglich.

## Verifikation

145 Tests (`pytest tests`):

* **Kern:** Handzahlen des Dodekaeder-Plans (30 Strecken, Nachbarn von Station 0, kein Dreieck und kein Viererring, Zeichnung ohne Kreuzung, höchstens 8 bedrohte Stationen), kleine Netze (Pfad, Ring, Baum mit 5 Stationen), Gleichstandsregeln, Partie, Randfälle.
* **Orakel:** `tests/test_oracle_mengen.py` rechnet die Tabelle noch einmal in reinem Python über ungeordnete Jägerstellungen (Zufallsnetze mit 2 bis 8 Stationen, 1 bis 3 Jäger) und prüft, dass in jeder gewinnbaren
  Stellung der gewählte Zug den Rang gegen jede Antwort senkt.
* **Zahlen:** die Befundzahlen dieser Seite und der App rechnet `tests/test_claims.py` neu.
* **Oberfläche:** AppTest (jeder Schnellstart-Knopf, jeder Regler an beiden Grenzen, Permalink, Abspielen, PDF), Layout, Footer, Laufzeit-Importe, Bild und PDF, Neuladen geänderter Module.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `fmj_netz.py` | Netze: Dodekaeder-Plan, gesperrte Strecke, Gitter, Stadtplan-Erzeuger, Nachbarn, Abstände |
| `fmj_rng.py` | SplitMix64 (einzige Zufallsquelle) |
| `fmj_loeser.py` | Rückwärtsrechnung für ein bis mehrere Jäger, Zugregeln beider Seiten |
| `fmj_partie.py` | Die abgespielte Partie |
| `fmj_plot.py` | Stadtplan-Bild (Plotly, Achsen fest) |
| `fmj_pdf_export.py` | PDF-Bericht mit gezeichnetem Stadtplan (fpdf2) |
| `fmj_evaluation.py` | Die vier Pläne, Kennzahlen, Tabellen, Verdikte |
| `fmj_presets.py` | Permalink und Schnellstart |
| `fmj_constants.py` | Pläne, Reglergrenzen, Schnellstart-Werte |
| `fmj_layout.py` | Fester Kopf (Stylesheet) |
| `modul_frisch.py` | Geänderte Hilfsmodule nach einem Update neu laden |
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Lauf |
| `.streamlit/config.toml` | Streamlit-Einstellungen |
| `requirements.txt` / `requirements-dev.txt` | Laufzeit / zusätzlich pytest und networkx |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Keine Klicks ins Diagramm, kein Netz-Editor und kein Ziehen von Hand; abgespielt wird über den Regler.
* Höchstens drei Jäger in der App.
* Wie man rückwärts rechnet (Demo „Vom Fang aus rückwärts“), wann ein Jäger genügt (Demo „Ein Jäger reicht nicht immer“) und unsichtbare Flüchtige (Demo „Das Netz räumen“) sind Themen eigener Demos.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, NumPy, Plotly und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html).
