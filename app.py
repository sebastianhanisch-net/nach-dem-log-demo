"""Nach dem Log weiterlernen – Offline-Reinforcement-Learning, danach selbst fahren
Sebastian Hanisch - Operations Research und Machine Learning

Ein Lagerroboter bekommt Werte aus Logdaten und lernt dann mit eigenen Schritten weiter. Gezeigt wird, was es ausmacht,
mit welchem Wert er nie belegte Richtungen beginnt. Alle Kurven sind vorgerechnet (ndl_erzeugen.py).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ndl_constants as C
import ndl_evaluation as E
from ndl_layout import dunkles_design, kopf_css
from ndl_presets import init_session_state_defaults, load_permalink_settings, neues_labyrinth, sidebar_presets, sync_query_params
from ndl_visualization import bild

st.set_page_config(page_title="Nach dem Log weiterlernen – Sebastian Hanisch", layout="wide")

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🛠️ Nach dem Log weiterlernen")
st.markdown(
    """
Ein Lagerroboter hat **Logdaten** gesehen, Fahrten, die jemand anderes gemacht hat, und darf danach **selbst fahren** und weiterlernen.
Manche Richtungen kommen im Log nie vor. **Was soll er von ihnen halten, bevor er sie ausprobiert hat?** Gutes, Mäßiges oder das Schlimmste?

Teil der Reihe „Offline-Reinforcement-Learning“. Unten: **✏️ Rechnen von Hand**, **🔬 Fachteil**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    art = st.radio("Wer hat das Log gefahren?", C.ARTEN, format_func=C.ART_NAME.get, key="art_radio")
    st.caption(C.ART_HILFE[art])
    n = st.radio("Länge des Logs (Übergänge)", C.LAENGEN, format_func=E.tausend, key="n_radio", horizontal=True,
                 help="Ein Übergang ist ein gefahrener Schritt: Zelle, Richtung, Belohnung, neue Zelle.")
    lab = st.selectbox("Labyrinth", C.LABYRINTHE, key="lab_select", help="Die Nummer ist der Zufalls-Seed, aus dem die Regale gezogen werden.")
    st.button("🎲 Neues Labyrinth", width="stretch", on_click=neues_labyrinth)

sync_query_params({"art_radio": art, "n_radio": int(n), "lab_select": int(lab)})

fall = E.fall(E.Settings(art, int(n), int(lab)))

with st.expander("So funktioniert es", expanded=True):
    st.markdown(
        """
Der Roboter fährt in einem Lager mit 8 × 8 Feldern zum Ziel. Jeder Schritt kostet 1, das Ziel bringt 10, und mit 10 % Wahrscheinlichkeit rutscht er zur Seite.
Er führt eine Tabelle: für jede Zelle und jede der vier Richtungen ein Wert, „wie viel ist noch zu holen“.

* Was im Log vorkommt, rechnet er daraus aus.
* Was **nie vorkommt**, bekommt einen **Startwert**: **0** (könnte gut sein), **−10** (eher mäßig) oder **−100** (so schlecht wie nie anzukommen).
* Danach fährt er selbst (meist die beste Richtung der Tabelle, in 10 % der Schritte eine zufällige) und verbessert die Tabelle.

Die graue gestrichelte Linie ist derselbe Roboter **ohne Log**.
"""
    )

st.markdown("## 🎯 Ergebnis")
spalten = st.columns(len(C.GEZEICHNET))
for spalte, i in zip(spalten, C.GEZEICHNET):
    spalte.metric(C.LINIE_NAME[i], E.zahl(fall.flaeche[i]), delta=f"am Start {E.zahl(fall.start[i])}", delta_color="off",
                  help="Groß: gap im Mittel über alle 5.000 Schritte. Klein: gap, bevor der Roboter selbst gefahren ist.")
st.caption(
    "**gap** ist der Abstand zum besten möglichen Fahren, geteilt durch den Abstand zwischen bestem und zufälligem Fahren: "
    "**0 = optimal, 1 = so gut wie zufällig**, über 1 = schlechter als zufällig. Kleiner ist besser."
)
st.plotly_chart(bild(fall), width="stretch", key="kurven")
st.caption(f"Labyrinth {lab}, Log: {C.ART_NAME[art]}, {E.tausend(n)} Übergänge. Jede Linie ist das Mittel über {C.LAEUFE} Läufe mit anderen Würfen beim Weiterfahren; das Log ist in allen Läufen dasselbe.")

meldung, satz = E.urteil(fall)
getattr(st, meldung)(satz)

z = E.zaehlungen(int(n), art)
st.markdown(
    f"**Über alle {z['labyrinthe']} Labyrinthe** (Log: {C.ART_NAME[art]}, {E.tausend(n)} Übergänge): Startwert −10 ist in "
    f"**{z['mittel_nahe_besten']} von {z['labyrinthe']}** höchstens {E.zahl(C.EGAL, 2)} schlechter als der bessere von 0 und −100. "
    f"Er liegt (echt besser, ohne Gleichstände) vor 0 in {z['mittel_vor_null']}, vor −100 in {z['mittel_vor_streng']} und vor „ohne Log“ in {z['mittel_vor_ohne']} Labyrinthen. "
    f"Startwert −100 ist in {z['streng_hinter_ohne']} Labyrinthen schlechter als ohne Log. "
    f"Ein Startwert knapp über −100 (−99,99) ist in {z['fast_vor_mittel']} Labyrinthen um mehr als {E.zahl(C.EGAL, 2)} besser als −10."
)
st.markdown(
    "**Merksatz für dieses Lager:** Nie Belegtes nicht pauschal auf 0 setzen und nicht **genau** auf den Wert von „nie ankommen“ (−100). "
    "Nach Expertenlogs verschenkt 0 am Start das Log; genau −100 bremst das Weiterlernen vor allem nach Zufallsfahrten. −10 war hier meist eine gute Wahl zwischen den beiden. "
    "Nach Zufallsfahrten gilt das nicht durchweg: mit 500 Übergängen war ein Wert nur knapp über −100 im Mittel besser, mit 2.000 Übergängen war 0 im Mittel am besten."
)

with st.expander("✏️ Rechnen von Hand: Warum −100 festhalten kann"):
    fast = E.mittelwerte(int(C.DEFAULT_N), "zufall")
    st.markdown(
        f"""
Der Roboter probiert eine Richtung, die in ein Feld führt (nicht das Ziel), in dem **noch nichts** probiert oder belegt ist. Ein Schritt kostet 1, die Zukunft zählt mit 0,99.
Ziel des Updates: $-1 + 0{{,}}99 \\cdot q_0$. Der neue Wert rückt um ein Zehntel dorthin.

| Startwert $q_0$ | Ziel | neuer Wert nach einem Update | Was er beim nächsten Besuch dieser Zelle tut |
|---|---|---|---|
| 0 | −1 | −0,1 | steht jetzt unter den unprobierten: solange es in dieser Zelle solche gibt, nimmt er eine davon (außer bei einem Zufallsschritt) |
| −10 | −10,9 | −10,09 | ebenso |
| −100 | −100 | −100 | **genauso** viel wie nie probiert: nichts zieht ihn zum Unprobierten |

−100 ist genau der Wert von „nie ankommen“: $-1/(1-0{{,}}99) = -100$. Ein Hauch darüber, $q_0 = -99{{,}}99$, löst den Gleichstand auf.
Im Mittel über die {z['labyrinthe']} Labyrinthe (Zufallslog, {C.DEFAULT_N} Übergänge) sinkt der mittlere gap damit von **{E.zahl(fast[C.STRENG])}** auf **{E.zahl(fast[C.FAST])}**.

Die Rechnung gilt für diesen Fall: im Folgefeld, das nicht das Ziel ist, ist noch keine Richtung probiert oder belegt.
In der Demo folgen auf jeden Schritt noch vier gespeicherte Updates; beim allerersten Schritt wiederholen sie denselben Übergang (dann −0,41 statt −0,1 und −10,37 statt −10,09; −100 bleibt −100).
"""
    )

with st.expander("🔬 Fachteil: Messung, Voraussetzungen, Literatur"):
    zeilen = ["| Log | Übergänge | ohne Log | 0 | −10 | −100 |", "|---|---|---|---|---|---|"]
    for laenge in C.LAENGEN:
        for a in C.ARTEN:
            m = E.mittelwerte(laenge, a)
            zeilen.append(f"| {C.ART_NAME[a]} | {E.tausend(laenge)} | " + " | ".join(E.zahl(m[i]) for i in (C.OHNE, C.NULL, C.MITTEL, C.STRENG)) + " |")
    st.markdown(f"**Mittlerer gap über 5.000 eigene Schritte, Mittel über {z['labyrinthe']} Labyrinthe, je {C.LAEUFE} Läufe:**\n\n" + "\n".join(zeilen))
    zeilen = ["| Log | Übergänge | ohne Log | 0 | −10 | −100 |", "|---|---|---|---|---|---|"]
    for laenge in C.LAENGEN:
        for a in C.ARTEN:
            m = E.mit_logschritten(laenge, a)
            zeilen.append(f"| {C.ART_NAME[a]} | {E.tausend(laenge)} | " + " | ".join(E.zahl(m[i]) for i in (C.OHNE, C.NULL, C.MITTEL, C.STRENG)) + " |")
    st.markdown(
        "**Wenn die Schritte des Logs als Fahrzeit mitzählen** (verglichen werden die Schritte n bis 5.000: ohne Log hat man da schon n eigene Schritte hinter sich, mit Log fängt man gerade erst an). "
        "Dann ist der Vorteil kleiner und kehrt sich in einigen Zeilen um:\n\n" + "\n".join(zeilen)
    )
    st.markdown(
        """
**Aufbau.** 8 × 8 Felder, Rutschen 0,1, Schritt −1, Zielschritt +9, γ = 0,99. Aus dem Log: Zählmodell und Fitted-Q-Iteration; nie belegte Paare behalten $q_0$.
Weiterlernen: Q-Learning, α = 0,1, ε = 0,1, je Schritt ein neues und vier gespeicherte Updates. Gespeichert werden nur eigene Fahrten. Höchstens 64 Schritte je Fahrt.

**Literatur** zum Übergang von offline zu online. Keine dieser Arbeiten misst den Fall dieser Demo (Tabelle, genauer Gleichstand bei −100), sie bestätigen ihn also nicht:

* Nakamoto u. a. (2023), *Cal-QL*, arXiv 2303.05479: mit neuronalen Netzen können zu niedrig gelernte Werte den Start des Weiterlernens stören.
* Zhou u. a. (2024), *Efficient Online Reinforcement Learning Fine-Tuning Need Not Retain Offline Data*, arXiv 2412.07762: mit neuronalen Netzen, Weiterlernen ohne die alten Daten.
* Xie u. a. (2021), *Policy Finetuning*, arXiv 2106.04895: Theorie für den schlechtesten Fall, wenn man eine Referenzpolitik selbst ausrollen darf (kein festes Log).
* Wagenmaker und Pacchiano (2022), *Leveraging Offline Data in Online Reinforcement Learning*, arXiv 2211.04974: Fälle, in denen ein festes Log und wenig **gezielte** Erkundung zusammen beides schlagen (nicht ε-gierig wie hier).

Verwandt: [Aus Logdaten lernen](https://github.com/sebastianhanisch-net/logdaten-lernen-demo) und [Misstrauen gegen Lücken](https://github.com/sebastianhanisch-net/pessimismus-offline-demo)
(dort wird nicht weitergefahren; dort bringt es nach Expertenlogs viel, nie Belegtes mit −100 statt mit 0 zu bewerten).
"""
    )

st.subheader("🚧 Wo die Annahmen enden")
werte_start = E.lade()["vstar"]
st.markdown(
    f"""
| Annahme | Was passiert, wenn sie nicht gilt |
|---|---|
| **Ein Lager-Typ:** 8 × 8, Rutschen 0,1, Schritt −1, Ziel +10, Abzinsung 0,99 | Alle Zahlen gelten nur dafür. Andere Größen und Belohnungen sind nicht gemessen. |
| **−10 passt meist zu diesem Lager** | Der beste erreichbare Wert am Start liegt hier zwischen {E.zahl(werte_start.min(), 1)} und {E.zahl(werte_start.max(), 1)} (einzelne Zellen liegen tiefer). In größeren Lagern liegen die erreichbaren Werte anders; welcher Startwert dort passt, ist nicht gemessen. |
| **Das Log kostet nichts** | Zählen seine Schritte als Fahrzeit mit, ist der Vorteil gegenüber „ohne Log“ kleiner und in einigen Fällen keiner mehr (Tabelle im Fachteil). |
| **Tabelle statt neuronales Netz** | Mit einem Netz verändert ein Update in der Regel auch andere Zellen; diese Demo zeigt davon nichts. |
| **Weiterlernen ε-gierig, α = 0,1, gespeichert werden nur eigene Schritte** | Andere Erkundung, Schrittweite oder mitgespeicherte Logdaten können das Bild ändern. |
| **„Ohne Log“ beginnt bei 0** | Die Vergleichslinie ist damit am Start und in vielen Feldern selbst optimistisch. |
"""
)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe:** Gegeben sind Zustände $s$ (Zellen), vier Aktionen $a$, ein Log von Übergängen $(s, a, r, s')$ und ein Startwert $q_0$. Gesucht ist eine gute Politik nach möglichst wenigen eigenen Schritten.

| Symbol | Bedeutung |
|---|---|
| $n(s,a)$ | wie oft das Paar im Log vorkommt |
| $\hat P, \hat r$ | gezählte Anteile der Folgezustände und mittlere Belohnung |
| $\gamma = 0{,}99$ | Gewicht der Zukunft |
| $\alpha = 0{,}1$ | Schrittweite |

**Aus dem Log** (für $n(s,a) > 0$, bis nichts mehr ändert; sonst $Q(s,a) = q_0$; am Ziel zählt die Zukunft 0):

$$Q(s,a) \leftarrow \hat r(s,a) + \gamma \sum_{s'} \hat P(s' \mid s,a) \max_{a'} Q(s',a')$$

**Weiterlernen** (je eigenem Schritt, dazu vier gespeicherte Schritte):

$$Q(s,a) \leftarrow Q(s,a) + \alpha \left( r + \gamma \max_{a'} Q(s',a') - Q(s,a) \right)$$

**Kennzahl.** $\text{gap}(\pi) = \dfrac{V^*(s_0) - V^\pi(s_0)}{V^*(s_0) - V^{\text{zufall}}(s_0)}$, alle drei Werte exakt mit dem wahren Lagerplan; $\pi$ wählt in jeder Zelle die beste Aktion der Tabelle.

**Gleichstände.** Aktionen mit $Q \ge \max Q - 10^{-9}$ gelten als gleich. Beim Fahren entscheidet dann ein Zufallswurf, bei der Bewertung ein fester Zufallsschlüssel je Labyrinth.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
