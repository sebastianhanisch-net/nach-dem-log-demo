"""Vorgerechnete Daten: Form, Wertebereich, Herkunft (Neurechnung und Prüfsummen)."""

import numpy as np
import pytest

import ndl_constants as C
import ndl_evaluation as E
import ndl_kern as K
import rw_logdaten as ld


def test_form_und_wertebereich():
    d = E.lade()
    assert d["kurven"].shape == (len(C.LABYRINTHE), len(C.LAENGEN), len(C.ARTEN), len(C.STARTWERTE), C.SCHRITTE // C.JEDE + 1)
    assert d["labyrinthe"].tolist() == C.LABYRINTHE and d["laengen"].tolist() == list(C.LAENGEN)
    assert np.isfinite(d["kurven"]).all() and d["kurven"].min() > -1e-6 and d["kurven"].max() < 1.6


def test_ohne_log_haengt_nicht_am_log():
    """Die Vergleichslinie ist je Labyrinth für jede Logart und -länge dieselbe."""
    ohne = E.lade()["kurven"][:, :, :, C.OHNE]
    assert np.abs(ohne - ohne[:, :1, :1]).max() < 1e-6


def test_flaeche_als_trapez():
    assert E.flaeche(np.array([1.0, 0.0, 0.0]), np.array([0, 100, 200])) == pytest.approx(0.25)


@pytest.mark.parametrize("lab", [C.DEFAULT_LAB, 700])
def test_pruefsummen_der_logs(lab):
    d = E.lade()
    i = C.LABYRINTHE.index(lab)
    inst = K.labyrinth(lab)
    for j, n in enumerate(C.LAENGEN):
        for k, art in enumerate(C.ARTEN):
            D = K.log_daten(inst, art, n)
            assert ld.pruefsumme(D, n=D["N"]) == str(d["pruefsummen"][i, j, k]), (art, n)


@pytest.mark.parametrize("lab, art, n", [(C.DEFAULT_LAB, C.DEFAULT_ART, C.DEFAULT_N), (700, "zufall", 500)])
def test_neurechnung_eines_falls_trifft_die_datei(lab, art, n):
    """Ein Fall, alle fünf Startwerte, volle Läufe und Schritte. Band statt Bitgleichheit (Gleichstände auf anderer Plattform)."""
    inst = K.labyrinth(lab)
    gaps, punkte = K.laufe(inst, K.log_daten(inst, art, n), C.STARTWERTE, laeufe=C.LAEUFE, schritte=C.SCHRITTE, jede=C.JEDE)
    neu = gaps.mean(axis=1)
    alt = E.fall(E.Settings(art, n, lab)).kurven
    assert E.flaeche(neu, punkte) == pytest.approx(E.flaeche(alt, punkte), abs=0.01)
    assert neu[:, 0] == pytest.approx(alt[:, 0], abs=1e-5)
