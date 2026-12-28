"""Rechenkern: Handrechnung zur Kante bei −100 und Eigenschaften."""

import numpy as np
import pytest

import ndl_kern as K
import rw_logdaten as ld


@pytest.mark.parametrize("q0, ziel, neu", [(0.0, -1.0, -0.1), (-10.0, -10.9, -10.09), (-100.0, -100.0, -100.0)])
def test_die_drei_zeilen_der_handrechnung(q0, ziel, neu):
    """Probierte Richtung in ein Feld, in dem noch alles q0 ist: Schritt −1, γ = 0,99, α = 0,1."""
    z = -1 + 0.99 * q0
    assert z == pytest.approx(ziel)
    assert q0 + K.ALPHA * (z - q0) == pytest.approx(neu)


def test_minus_hundert_ist_der_wert_von_nie_ankommen(inst):
    assert inst.vmin == pytest.approx(-1 / (1 - inst.gamma)) == pytest.approx(-100.0)


@pytest.mark.parametrize("q0", [0.0, -10.0, -100.0])
def test_nie_belegte_paare_beginnen_mit_dem_startwert(inst, log, q0):
    n = ld.zaehlmodell(inst, log)["n"]
    Q = K.startwerte(inst, log, q0)
    nie = (n == 0) & ~inst.welt.endzustand[:, None]
    assert nie.any() and np.all(Q[nie] == q0)


def test_belegte_werte_steigen_mit_dem_startwert(inst, log):
    """Ein höherer Startwert für Unbelegtes kann belegte Werte nur heben (die Werte hängen über das Maximum im Folgefeld daran)."""
    belegt = (ld.zaehlmodell(inst, log)["n"] > 0)
    tief, mitte, hoch = (K.startwerte(inst, log, q)[belegt] for q in (-100.0, -10.0, 0.0))
    assert np.all(tief <= mitte + 1e-9) and np.all(mitte <= hoch + 1e-9) and np.any(tief < mitte - 1.0)


def test_nach_einem_schritt_und_vier_wiederholungen():
    """Zusatz zur Handrechnung in der App: fünfmal derselbe Übergang."""
    for q0, erwartet in ((0.0, -0.41), (-10.0, -10.37), (-100.0, -100.0)):
        q, ziel = q0, -1 + 0.99 * q0
        for _ in range(1 + K.K_SPEICHER):
            q += K.ALPHA * (ziel - q)
        assert round(q, 2) == erwartet


def test_ohne_log_beginnt_alles_bei_null(inst, log):
    assert np.all(K.startwerte(inst, log, None) == 0)


def test_gleicher_startwert_gleiche_kurve(inst, log):
    """Lauf i benutzt für jeden Startwert dieselben Würfe: zweimal q0 = −10 muss zweimal dasselbe ergeben."""
    g, _ = K.laufe(inst, log, (-10.0, -10.0), laeufe=3, schritte=300)
    assert np.array_equal(g[0], g[1])
    assert not np.array_equal(g[0, 0], g[0, 1])


def test_eine_kurve_haengt_nicht_von_den_anderen_startwerten_ab(inst, log):
    allein, _ = K.laufe(inst, log, (-10.0,), laeufe=2, schritte=300)
    zusammen, _ = K.laufe(inst, log, (0.0, -10.0, -100.0), laeufe=2, schritte=300)
    assert np.array_equal(allein[0], zusammen[1])


def test_gap_ist_nie_negativ_und_null_punkte_stimmen(inst, log):
    g, p = K.laufe(inst, log, (None, 0.0), laeufe=2, schritte=200)
    assert p.tolist() == [0, 100, 200]
    assert g.min() > -1e-9


def test_gap_am_start_gleich_dem_datenkern(inst, log):
    """Schritt 0: eigene Bewertung im Kern gegen inst.gap aus dem Datenkern."""
    q0s = (0.0, -10.0, -100.0)
    g, _ = K.laufe(inst, log, q0s, laeufe=1, schritte=100)
    prio = ld.prioritaet(inst, 7 * inst.welt.seed + 1)
    erwartet = [inst.gap(ld.politik_aus_q(K.startwerte(inst, log, q), prio)) for q in q0s]
    assert g[:, 0, 0] == pytest.approx(erwartet, abs=1e-8)
