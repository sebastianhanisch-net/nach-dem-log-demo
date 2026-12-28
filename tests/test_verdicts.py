"""Urteilssatz: jeder Zweig an handgesetzten Flächen, dann über alle vorgerechneten Fälle."""

import re

import numpy as np
import pytest

import ndl_constants as C
import ndl_evaluation as E


def _fall(ohne, null, mittel, streng, fast=None):
    f = np.array([ohne, null, mittel, streng, streng if fast is None else fast])
    return E.Fall(punkte=np.array([0, 100]), kurven=np.zeros((5, 2)), start=np.zeros(5), flaeche=f, vstar=-6.0)


def test_fast_egal():
    art, satz = E.urteil(_fall(0.4, 0.010, 0.020, 0.028))
    assert art == "info" and "fast egal" in satz


def test_minus_zehn_vorn_nennt_die_schlechteren():
    art, satz = E.urteil(_fall(0.4, 0.300, 0.050, 0.200))
    assert art == "success" and "Von den drei Startwerten ist −10 hier am besten" in satz and "Startwert 0 (0,300)" in satz and "Startwert −100 (0,200)" in satz


def test_minus_zehn_knapp_hinter_dem_besten():
    art, satz = E.urteil(_fall(0.4, 0.040, 0.050, 0.200))
    assert art == "success" and "höchstens 0,02 hinter dem besten" in satz


def test_minus_zehn_knapp_hinten_ohne_deutlich_schlechtere_laesst_keine_leere_liste():
    art, satz = E.urteil(_fall(0.4, 0.001, 0.020, 0.035))
    assert "Deutlich schlechter: ." not in satz


def test_anderer_wert_deutlich_besser():
    art, satz = E.urteil(_fall(0.4, 0.010, 0.100, 0.200))
    assert art == "warning" and "Startwert 0" in satz and "0,100" in satz


def test_schlechter_als_ohne_log_wird_gesagt():
    _, satz = E.urteil(_fall(0.4, 0.300, 0.250, 0.700))
    assert "Startwert −100 fährt der Roboter hier im Mittel schlechter als ohne jedes Log" in satz


def test_minus_99_99_wird_genannt_wenn_er_abweicht():
    _, satz = E.urteil(_fall(0.4, 0.300, 0.250, 0.700, fast=0.100))
    assert "wäre es hier besser: gap 0,100 statt 0,700" in satz and "auch besser als mit −10" in satz
    _, satz = E.urteil(_fall(0.4, 0.300, 0.250, 0.700, fast=0.400))
    assert "wäre es hier besser: gap 0,400 statt 0,700" in satz and "besser als mit −10" not in satz
    _, satz = E.urteil(_fall(0.4, 0.300, 0.250, 0.480, fast=0.510))
    assert "wäre es hier schlechter: gap 0,510 statt 0,480" in satz
    _, satz = E.urteil(_fall(0.4, 0.300, 0.050, 0.200, fast=0.205))
    assert "−99,99" not in satz


@pytest.mark.parametrize("art", C.ARTEN)
@pytest.mark.parametrize("n", C.LAENGEN)
def test_jeder_vorgerechnete_fall_hat_einen_vollstaendigen_satz(art, n):
    for lab in C.LABYRINTHE:
        f = E.fall(E.Settings(art, n, lab))
        meldung, satz = E.urteil(f)
        assert meldung in ("info", "success", "warning")
        assert "schlechter: ." not in satz and not re.search(r"\bnan\b", satz)
        werte = [f.flaeche[i] for i in (C.NULL, C.MITTEL, C.STRENG)]
        assert (meldung == "info") == (max(werte) - min(werte) <= C.EGAL), (lab, satz)
        fast, streng = f.flaeche[C.FAST], f.flaeche[C.STRENG]
        assert ("wäre es hier besser" in satz) == (streng - fast > C.EGAL), (lab, satz)          # die Richtung stimmt
        assert ("wäre es hier schlechter" in satz) == (fast - streng > C.EGAL), (lab, satz)
        assert (meldung == "warning") == (meldung != "info" and f.flaeche[C.MITTEL] > min(werte) + C.EGAL), (lab, satz)
