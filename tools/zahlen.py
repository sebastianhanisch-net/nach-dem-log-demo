"""Gibt alle Zahlen aus, die README, App-Texte und Tests nennen (aus daten/ndl_daten.npz).

Aufruf: python tools/zahlen.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import ndl_constants as C  # noqa: E402
import ndl_evaluation as E  # noqa: E402

SPALTEN = (C.OHNE, C.NULL, C.MITTEL, C.STRENG, C.FAST)


def zeile(werte):
    return " ".join(f"{werte[i]:7.3f}" for i in SPALTEN)


def main():
    sys.stdout.reconfigure(encoding="utf-8")          # Minuszeichen auch bei umgeleiteter Ausgabe unter Windows
    d = E.lade()
    print(f"V* am Start: {d['vstar'].min():.2f} bis {d['vstar'].max():.2f}; typisches Labyrinth: {E.typisches_labyrinth()}")
    print("\nMittlere Fläche (ohne Log, 0, −10, −100, −99,99)")
    for n in C.LAENGEN:
        for art in C.ARTEN:
            print(f"  {n:5d} {art:9s} {zeile(E.mittelwerte(n, art))}")
    print("\nStart-gap im Mittel")
    for n in C.LAENGEN:
        for art in C.ARTEN:
            print(f"  {n:5d} {art:9s} {zeile(E.startmittel(n, art))}")
    print("\nSchritte des Logs mitgezählt")
    for n in C.LAENGEN:
        for art in C.ARTEN:
            print(f"  {n:5d} {art:9s} {zeile(E.mit_logschritten(n, art))}")
    print("\nZählungen")
    for n in C.LAENGEN:
        for art in C.ARTEN:
            print(f"  {n:5d} {art:9s} {E.zaehlungen(n, art)}")
    F = E.alle_flaechen()
    print("\nBeste Linie je Labyrinth: Anteil Fälle, in denen −10 mehr als EGAL hinter 0 oder −100 liegt")
    print("  ", int((F[..., C.MITTEL] > np.minimum(F[..., C.NULL], F[..., C.STRENG]) + C.EGAL).sum()), "von", F[..., 0].size)
    print("\nVoreinstellungen")
    for name, preset in C.PRESETS.items():
        f = E.fall(E.Settings(**preset))
        print(f"  {name}: Fläche {zeile(f.flaeche)} | Start {zeile(f.start)}\n     {E.urteil(f)}")


if __name__ == "__main__":
    main()
