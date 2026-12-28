"""Vorrechnung aller Kurven der App → daten/ndl_daten.npz.

Aufruf:  python ndl_erzeugen.py [--prozesse 4]
Je Labyrinth und Loglänge: 4 Logs × 5 Startwerte × 40 Läufe × 5000 Schritte. Gespeichert wird je Fall nur die Mittelkurve über die Läufe.
"""

import argparse
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import ndl_constants as C
import ndl_kern as K
import rw_logdaten as ld

ZIEL = Path(__file__).resolve().parent / "daten" / "ndl_daten.npz"


def ein_fall(auftrag):
    """(Labyrinth, N) → Mittelkurven (Logs, Startwerte, Punkte), V* am Start, Prüfsummen der vier Logs."""
    nummer, N = auftrag
    inst = K.labyrinth(nummer)
    kurven, summen = [], []
    for art in C.ARTEN:
        D = K.log_daten(inst, art, N)
        gaps, _ = K.laufe(inst, D, C.STARTWERTE, laeufe=C.LAEUFE, schritte=C.SCHRITTE, jede=C.JEDE)
        kurven.append(gaps.mean(axis=1))
        summen.append(ld.pruefsumme(D, n=D["N"]))
    return nummer, N, np.array(kurven), float(inst.vstar), summen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prozesse", type=int, default=4)
    args = ap.parse_args()
    auftraege = [(nr, N) for nr in C.LABYRINTHE for N in C.LAENGEN]
    punkte = np.arange(0, C.SCHRITTE + 1, C.JEDE)
    kurven = np.zeros((len(C.LABYRINTHE), len(C.LAENGEN), len(C.ARTEN), len(C.STARTWERTE), len(punkte)))
    vstar = np.zeros(len(C.LABYRINTHE))
    summen = np.full((len(C.LABYRINTHE), len(C.LAENGEN), len(C.ARTEN)), "", dtype="U64")
    t0 = time.time()
    with Pool(args.prozesse) as pool:
        for fertig, (nr, N, kurve, v, s) in enumerate(pool.imap_unordered(ein_fall, auftraege), 1):
            i, j = C.LABYRINTHE.index(nr), C.LAENGEN.index(N)
            kurven[i, j], vstar[i], summen[i, j] = kurve, v, [str(x) for x in s]
            print(f"{fertig}/{len(auftraege)} Labyrinth {nr}, N={N}, {time.time() - t0:.0f} s", flush=True)
    ZIEL.parent.mkdir(exist_ok=True)
    np.savez_compressed(ZIEL, kurven=kurven.astype(np.float32), vstar=vstar, pruefsummen=summen, punkte=punkte, labyrinthe=np.array(C.LABYRINTHE), laengen=np.array(C.LAENGEN))
    print("geschrieben:", ZIEL, f"{ZIEL.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
