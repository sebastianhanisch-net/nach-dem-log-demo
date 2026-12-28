# Nach dem Log weiterlernen – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-nach-dem-log-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/nach-dem-log-demo)

Ein Lagerroboter bekommt Werte aus **Logdaten** (Fahrten, die jemand anderes gemacht hat) und lernt dann mit **eigenen Schritten** weiter.
Manche Richtungen kommen im Log nie vor. Die Demo zeigt, was es ausmacht, mit welchem Wert er sie beginnt.

Teil der Reihe „Offline-Reinforcement-Learning“, Anschluss an [Misstrauen gegen Lücken](https://github.com/sebastianhanisch-net/pessimismus-offline-demo).

## Merksatz

> **Für dieses Lager:** Nie Belegtes nicht pauschal auf 0 setzen und nicht **genau** auf den Wert von „nie ankommen“ (−100). Nach Expertenlogs
> verschenkt 0 am Start das Log; genau −100 bremst das Weiterlernen vor allem nach Zufallsfahrten. −10 war meist eine gute Wahl zwischen den beiden.
> Nach Zufallsfahrten gilt das nicht durchweg: mit 500 Übergängen war ein Wert nur knapp über −100 im Mittel besser, mit 2.000 Übergängen war 0
> im Mittel am besten.

## Modell

* Lager 8 × 8, Regale mit Wahrscheinlichkeit 22 %, Rutschen 0,1, Schritt −1, Zielschritt netto +9, γ = 0,99, höchstens 64 Schritte je Fahrt.
* **Aus dem Log:** Zählmodell und Fitted-Q-Iteration. Nie belegte Paare (Zelle, Richtung) behalten den Startwert q₀ (0, −10 oder −100; dazu −99,99 als Gegenprobe).
* **Weiterlernen:** Q-Learning, α = 0,1, ε = 0,1, je Schritt ein neues und vier gespeicherte Updates, 5.000 Schritte. Gespeichert werden nur eigene Fahrten.
* **Ohne Log:** dasselbe, alles beginnt bei 0.
* **Kennzahl gap:** Abstand zum besten Fahren, geteilt durch den Abstand zwischen bestem und zufälligem Fahren, exakt berechnet (0 = optimal, 1 = wie zufällig).
* **Datenarten:** Zufall; Experte mit Rauschen (ein Fünftel der Schritte zufällig); Mischung (je Fahrt eine Münze zwischen beiden); Experte mit Fehlern
  (in etwa einem Viertel der Zellen eine fest gezogene Zufallsrichtung, dazu wie beim Experten in einem Fünftel der Schritte Zufall).

## Befunde

Alle Zahlen: 60 Labyrinthe (500–529 und 700–729), je 40 Läufe, Zufallsquelle SplitMix64. Die Tests rechnen die Tabellen aus `daten/ndl_daten.npz` nach.

### Mittlerer gap über die 5.000 eigenen Schritte

| Log | Übergänge | ohne Log | 0 | −10 | −100 | −99,99 |
|---|---|---|---|---|---|---|
| Zufall | 500 | 0,437 | 0,298 | 0,275 | 0,658 | 0,223 |
| Experte mit Rauschen | 500 | 0,437 | 0,079 | 0,007 | 0,024 | 0,023 |
| Mischung | 500 | 0,437 | 0,046 | 0,024 | 0,113 | 0,101 |
| Experte mit Fehlern | 500 | 0,437 | 0,108 | 0,034 | 0,109 | 0,082 |
| Zufall | 2.000 | 0,437 | 0,107 | 0,132 | 0,480 | 0,175 |
| Experte mit Rauschen | 2.000 | 0,437 | 0,062 | 0,004 | 0,007 | 0,007 |
| Mischung | 2.000 | 0,437 | 0,006 | 0,005 | 0,009 | 0,009 |
| Experte mit Fehlern | 2.000 | 0,437 | 0,067 | 0,009 | 0,024 | 0,024 |

### gap am Start (bevor der Roboter selbst gefahren ist)

| Log | Übergänge | ohne Log | 0 | −10 | −100 | −99,99 |
|---|---|---|---|---|---|---|
| Zufall | 500 | 1,115 | 0,998 | 0,928 | 0,934 | 0,928 |
| Experte mit Rauschen | 500 | 1,115 | 1,063 | 0,102 | 0,102 | 0,102 |
| Mischung | 500 | 1,115 | 0,534 | 0,104 | 0,107 | 0,104 |
| Experte mit Fehlern | 500 | 1,115 | 1,066 | 0,150 | 0,150 | 0,150 |
| Zufall | 2.000 | 1,115 | 0,544 | 0,525 | 0,585 | 0,525 |
| Experte mit Rauschen | 2.000 | 1,115 | 0,975 | 0,055 | 0,055 | 0,055 |
| Mischung | 2.000 | 1,115 | 0,047 | 0,041 | 0,042 | 0,041 |
| Experte mit Fehlern | 2.000 | 1,115 | 0,964 | 0,057 | 0,052 | 0,052 |

Mit Startwert 0 beginnt der Roboter nach einem Expertenlog fast so schlecht wie ohne Log (500 Übergänge: 1,063 gegen 1,115),
mit −10 bei 0,102.

### Zählungen je Labyrinth (von 60)

Gezählt wird im mittleren gap. Die erste Zählung heißt: −10 ist höchstens 0,02 **schlechter** als der Bessere von 0 und −100 (er darf beliebig viel besser sein).
„Deutlich vor“ heißt: um mehr als 0,02 besser. „Vor“ heißt echt kleiner; exakte Gleichstände kommen vor.

| Log | Übergänge | −10 höchstens 0,02 schlechter als der Bessere von 0 und −100 | −10 vor 0 | −10 vor −100 | −10 vor „ohne Log“ | −100 hinter „ohne Log“ | −99,99 deutlich vor −10 |
|---|---|---|---|---|---|---|---|
| Zufall | 500 | 50 | 49 | 60 | 58 | 55 | 48 |
| Experte mit Rauschen | 500 | 60 | 60 | 57 | 60 | 0 | 0 |
| Mischung | 500 | 58 | 49 | 56 | 60 | 3 | 1 |
| Experte mit Fehlern | 500 | 60 | 60 | 60 | 60 | 3 | 3 |
| Zufall | 2.000 | 48 | 35 | 52 | 54 | 36 | 22 |
| Experte mit Rauschen | 2.000 | 60 | 60 | 54 | 60 | 0 | 0 |
| Mischung | 2.000 | 60 | 38 | 28 | 60 | 0 | 0 |
| Experte mit Fehlern | 2.000 | 60 | 60 | 54 | 60 | 0 | 0 |

### Die Kante bei −100

Der Roboter probiert eine Richtung, die in ein Feld führt (nicht das Ziel), in dem noch nichts probiert oder belegt ist. Ein Update mit α = 0,1:

| q₀ | Ziel −1 + 0,99 · q₀ | neuer Wert | Folge beim nächsten Besuch dieser Zelle |
|---|---|---|---|
| 0 | −1 | −0,1 | steht jetzt unter den unprobierten: solange es in dieser Zelle solche gibt, nimmt er eine davon (außer bei einem Zufallsschritt) |
| −10 | −10,9 | −10,09 | ebenso |
| −100 | −100 | −100 | genauso viel wie nie probiert: nichts zieht ihn zum Unprobierten |

−100 = −1/(1 − 0,99) ist der Wert von „nie ankommen“. Beim Zufallslog mit 500 Übergängen sinkt der mittlere gap von 0,658 auf
0,223, wenn q₀ = −99,99 statt −100 ist.

## Ehrliche Grenzen

**Das Log ist hier umsonst.** Zählen seine Schritte als Fahrzeit mit (verglichen werden die Schritte n bis 5.000: ohne Log hat man da schon n eigene Schritte hinter sich, mit Log fängt man gerade erst an), ist der Vorteil
in jeder Zeile kleiner und in einigen Zeilen keiner mehr:

| Log | Übergänge | ohne Log | 0 | −10 | −100 | −99,99 |
|---|---|---|---|---|---|---|
| Zufall | 500 | 0,362 | 0,331 | 0,305 | 0,695 | 0,241 |
| Experte mit Rauschen | 500 | 0,362 | 0,088 | 0,007 | 0,026 | 0,025 |
| Mischung | 500 | 0,362 | 0,051 | 0,026 | 0,124 | 0,110 |
| Experte mit Fehlern | 500 | 0,362 | 0,120 | 0,037 | 0,118 | 0,090 |
| Zufall | 2.000 | 0,093 | 0,175 | 0,201 | 0,588 | 0,226 |
| Experte mit Rauschen | 2.000 | 0,093 | 0,101 | 0,006 | 0,010 | 0,009 |
| Mischung | 2.000 | 0,093 | 0,009 | 0,006 | 0,013 | 0,013 |
| Experte mit Fehlern | 2.000 | 0,093 | 0,110 | 0,013 | 0,034 | 0,034 |

Weitere Grenzen:

* Alle Zahlen gelten für dieses Lager, diese Belohnung und diese Lerneinstellung. −10 ist kein allgemeiner Wert: Der beste erreichbare Wert am Start liegt hier zwischen −8,5 und −5,6.
* Tabelle statt neuronales Netz. Mit einem Netz verändert ein Update in der Regel auch andere Zellen; diese Demo zeigt davon nichts.
* Die Vergleichslinie „ohne Log“ beginnt bei 0, ist also am Start und in vielen Feldern selbst optimistisch.
* Ursachen über die Rechnung zur Kante hinaus (etwa für die vorübergehende Verschlechterung einzelner Kurven beim Start) werden nicht behauptet.

## Literatur

Keine dieser Arbeiten misst den Fall dieser Demo (Tabelle, genauer Gleichstand bei −100); sie bestätigen ihn also nicht.

* Nakamoto u. a. (2023), *Cal-QL: Calibrated Offline RL Pre-Training for Efficient Online Fine-Tuning*, arXiv 2303.05479: mit neuronalen Netzen können zu niedrig gelernte Werte den Start des Weiterlernens stören.
* Zhou u. a. (2024), *Efficient Online Reinforcement Learning Fine-Tuning Need Not Retain Offline Data*, arXiv 2412.07762: mit neuronalen Netzen, Weiterlernen ohne die alten Daten.
* Xie u. a. (2021), *Policy Finetuning: Bridging Sample-Efficient Offline and Online Reinforcement Learning*, arXiv 2106.04895: Theorie für den schlechtesten Fall, wenn man eine Referenzpolitik selbst ausrollen darf (kein festes Log).
* Wagenmaker und Pacchiano (2022), *Leveraging Offline Data in Online Reinforcement Learning*, arXiv 2211.04974: Fälle, in denen ein festes Log und wenig gezielte Erkundung zusammen beides schlagen (nicht ε-gierig wie hier).

## Verifikation

* **Handrechnung:** die drei Zeilen zur Kante und das Update mit vier Wiederholungen (`tests/test_algorithm.py`).
* **Zweiter Rechenweg:** Wertiteration und Q-Learning Schritt für Schritt ohne Vektorrechnung, Bewertung durch Einsetzen statt Gleichungssystem (`tests/test_oracle_nach_dem_log.py`).
* **Daten:** Prüfsummen der Logs zweier Labyrinthe und Neurechnung zweier Fälle gegen die Datei (`tests/test_edge_cases.py`).
* **Aussagen:** die Tabellen und Befundsätze dieser README (`tests/test_claims.py`); der Urteilssatz über alle Fälle (`tests/test_verdicts.py`).
* **Oberfläche:** AppTest (jeder Knopf, jedes Log, Permalink), Layout, Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `ndl_kern.py` | Rechenkern: Startwerte aus dem Log, Weiterlernen, exakte Bewertung |
| `ndl_erzeugen.py` | Vorrechnung aller Kurven → `daten/ndl_daten.npz` |
| `ndl_evaluation.py` | Flächen, Urteilssatz, Zählungen |
| `ndl_constants.py`, `ndl_presets.py`, `ndl_layout.py`, `ndl_visualization.py` | Messaufbau und Oberfläche |
| `rw_logdaten.py`, `rw_welt.py`, `rw_loeser.py`, `rw_rng.py` | Datenkern der Reihe (Kopien, unverändert) |
| `tools/zahlen.py` | gibt die Messzahlen aus |
| `tests/` | siehe Verifikation |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die Kurven neu rechnen (mit 6 Prozessen knapp 30 Minuten): `python ndl_erzeugen.py --prozesse 6`.

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
