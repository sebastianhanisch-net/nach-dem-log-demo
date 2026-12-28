"""Auswertung der vorgerechneten Kurven (daten/ndl_daten.npz): Fall, Fläche, Urteilssatz, Zählungen über alle Labyrinthe."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

import ndl_constants as C

DATEI = Path(__file__).resolve().parent / "daten" / "ndl_daten.npz"


@dataclass(frozen=True)
class Settings:
    art: str = C.DEFAULT_ART
    n: int = C.DEFAULT_N
    lab: int = C.DEFAULT_LAB


@dataclass(frozen=True)
class Fall:
    punkte: np.ndarray          # Online-Schritte
    kurven: np.ndarray          # (Startwerte, Punkte): Mittel über die Läufe
    start: np.ndarray           # gap bei Schritt 0 je Startwert
    flaeche: np.ndarray         # mittlerer gap über alle Online-Schritte je Startwert
    vstar: float


@lru_cache(maxsize=1)
def lade():
    with np.load(DATEI) as d:
        daten = {k: d[k] for k in d.files}
    daten["kurven"] = daten["kurven"].astype(float)
    return daten


def flaeche(kurven, punkte):
    """Mittlerer Wert der Kurve über die Online-Schritte (Trapezregel), entlang der letzten Achse."""
    y = np.asarray(kurven, dtype=float)
    return ((y[..., 1:] + y[..., :-1]) / 2 * np.diff(punkte)).sum(axis=-1) / (punkte[-1] - punkte[0])


def alle_flaechen():
    """(Labyrinthe, Längen, Logs, Startwerte)."""
    d = lade()
    return flaeche(d["kurven"], d["punkte"])


def fall(s: Settings) -> Fall:
    d = lade()
    i = int(np.flatnonzero(d["labyrinthe"] == s.lab)[0])
    j = int(np.flatnonzero(d["laengen"] == s.n)[0])
    k = C.ARTEN.index(s.art)
    kurven = d["kurven"][i, j, k]
    return Fall(d["punkte"], kurven, kurven[:, 0], flaeche(kurven, d["punkte"]), float(d["vstar"][i]))


def zahl(x, stellen=3):
    return f"{x:.{stellen}f}".replace(".", ",").replace("-", "−")


def tausend(x):
    return f"{int(x):,}".replace(",", ".")


def urteil(f: Fall):
    """(Art der Meldung, Satz) aus den Flächen des gezeigten Falls.

    Reihenfolge der Fälle: (1) die drei Startwerte liegen höchstens EGAL auseinander, (2) −10 ist höchstens EGAL schlechter als
    das Beste, (3) ein anderer Startwert ist um mehr als EGAL besser."""
    werte = {i: float(f.flaeche[i]) for i in (C.NULL, C.MITTEL, C.STRENG)}
    ohne = float(f.flaeche[C.OHNE])
    bester = min(werte, key=werte.get)
    if max(werte.values()) - werte[bester] <= C.EGAL:
        art, satz = "info", (f"**Hier ist die Wahl fast egal:** Die drei Startwerte liegen im Mittel über alle Schritte höchstens {zahl(C.EGAL, 2)} auseinander "
                             f"(gap im Mittel {zahl(min(werte.values()))} bis {zahl(max(werte.values()))}).")
    elif werte[C.MITTEL] <= werte[bester] + C.EGAL:
        schlechter = [C.LINIE_NAME[i] + f" ({zahl(v)})" for i, v in werte.items() if i != C.MITTEL and v > werte[C.MITTEL] + C.EGAL]
        lage = "Von den drei Startwerten ist −10 hier am besten" if bester == C.MITTEL else f"Startwert −10 liegt hier höchstens {zahl(C.EGAL, 2)} hinter dem besten der drei"
        art, satz = "success", f"**{lage}** (gap im Mittel {zahl(werte[C.MITTEL])})."
        if schlechter:
            satz += f" Deutlich schlechter: {' und '.join(schlechter)}."
    else:
        art, satz = "warning", (f"**Hier ist −10 nicht die beste Wahl:** {C.LINIE_NAME[bester]} kommt im Mittel auf einen gap von {zahl(werte[bester])}, "
                                f"Startwert −10 auf {zahl(werte[C.MITTEL])}.")
    schadet = [C.LINIE_NAME[i] for i, v in werte.items() if v > ohne + C.EGAL]
    if schadet:
        satz += f" Mit {' und mit '.join(schadet)} fährt der Roboter hier im Mittel schlechter als ohne jedes Log ({zahl(ohne)})."
    fast = float(f.flaeche[C.FAST])
    if abs(fast - werte[C.STRENG]) > C.EGAL:
        richtung = "besser" if fast < werte[C.STRENG] else "schlechter"
        satz += (f" Mit −99,99 statt −100 wäre es hier {richtung}: gap {zahl(fast)} statt {zahl(werte[C.STRENG])}"
                 + (", und damit auch besser als mit −10." if fast < werte[C.MITTEL] - C.EGAL else "."))
    return art, satz


def zaehlungen(n, art):
    """Zählungen über alle Labyrinthe für eine Loglänge und eine Logart."""
    d = lade()
    j, k = int(np.flatnonzero(d["laengen"] == n)[0]), C.ARTEN.index(art)
    F = alle_flaechen()[:, j, k]
    ohne, null, mittel, streng, fast = (F[:, i] for i in (C.OHNE, C.NULL, C.MITTEL, C.STRENG, C.FAST))
    return dict(
        labyrinthe=len(F),
        mittel_nahe_besten=int((mittel <= np.minimum(null, streng) + C.EGAL).sum()),
        mittel_vor_null=int((mittel < null).sum()),
        mittel_vor_streng=int((mittel < streng).sum()),
        fast_vor_mittel=int((fast < mittel - C.EGAL).sum()),
        mittel_vor_ohne=int((mittel < ohne).sum()),
        streng_hinter_ohne=int((streng > ohne).sum()),
        fast_hinter_ohne=int((fast > ohne).sum()),
    )


def mittelwerte(n, art):
    """Mittel der Flächen über alle Labyrinthe, je Startwert."""
    d = lade()
    j, k = int(np.flatnonzero(d["laengen"] == n)[0]), C.ARTEN.index(art)
    return alle_flaechen()[:, j, k].mean(axis=0)


def typisches_labyrinth():
    """Das Labyrinth, dessen Flächen (alle Längen, Logs und Startwerte) in Summe am nächsten am Median aller Labyrinthe liegen."""
    F = alle_flaechen()
    abstand = np.abs(F - np.median(F, axis=0)).sum(axis=(1, 2, 3))
    return int(lade()["labyrinthe"][int(abstand.argmin())])


def mit_logschritten(n, art):
    """Vergleich, wenn die n Schritte des Logs als Fahrzeit mitzählen: mittlerer gap je Startwert über denselben Zeitraum.

    „Ohne Log“ fährt in den Schritten n bis Ende selbst; wer das Log hat, hat in dieser Zeit erst die Schritte 0 bis Ende − n."""
    d = lade()
    j, k = int(np.flatnonzero(d["laengen"] == n)[0]), C.ARTEN.index(art)
    punkte = d["punkte"]
    kurven = d["kurven"][:, j, k].mean(axis=0)          # (Startwerte, Punkte)
    spaet, frueh = punkte >= n, punkte <= punkte[-1] - n
    werte = flaeche(kurven[:, frueh], punkte[frueh])
    werte[C.OHNE] = flaeche(kurven[C.OHNE, spaet], punkte[spaet])
    return werte


def startmittel(n, art):
    """Mittel des gap bei Schritt 0 über alle Labyrinthe, je Startwert."""
    d = lade()
    j, k = int(np.flatnonzero(d["laengen"] == n)[0]), C.ARTEN.index(art)
    return d["kurven"][:, j, k, :, 0].mean(axis=0)
