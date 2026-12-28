"""Orakel: dasselbe Verfahren noch einmal, langsam und ohne die Vektorrechnung des Kerns.

Unabhängig vom Kern: Zählmodell und Wertiteration in Python-Schleifen, Q-Learning Schritt für Schritt mit einem eigenen Speicher,
Bewertung der gierigen Politik durch iteratives Einsetzen statt durch ein Gleichungssystem. Gemeinsam sind nur Lagerplan und Zufallsquelle."""

import numpy as np
import pytest

import ndl_kern as K
import rw_logdaten as ld
import rw_rng as rng
from rw_welt import rutsch_richtung


def startwerte_langsam(inst, D, q0):
    S, ende = inst.S, inst.welt.endzustand
    Q = np.zeros((S, 4))
    if q0 is None:
        return Q
    belege = {}
    for s, a, r, s2 in zip(*ld.flach(D)):
        belege.setdefault((int(s), int(a)), []).append((float(r), int(s2)))
    for s in range(S):
        for a in range(4):
            Q[s, a] = 0.0 if (s, a) in belege else q0
    for _ in range(5000):
        V = np.where(ende, 0.0, Q.max(axis=1))
        neu = Q.copy()
        for (s, a), liste in belege.items():
            neu[s, a] = sum(r + inst.gamma * V[s2] for r, s2 in liste) / len(liste)
        fertig = np.max(np.abs(neu - Q)) < 1e-12
        Q = neu
        if fertig:
            return Q
    raise AssertionError("Wertiteration nicht fertig")


def gap_langsam(inst, Q, prio):
    S, w = inst.S, inst.welt
    pi = [max((a for a in range(4) if Q[s, a] >= Q[s].max() - 1e-9), key=lambda a: prio[s, a]) for s in range(S)]
    Rw = inst.bel.erwartet(w)
    V = np.zeros(S)
    for _ in range(4000):
        V = np.array([0.0 if w.endzustand[s] else Rw[s, pi[s]] + inst.gamma * float(w.P[s, pi[s]] @ V) for s in range(S)])
    return float(np.squeeze((np.ravel(inst.vstar)[w.start if np.size(inst.vstar) > 1 else 0] - V[w.start]) / inst.spanne))


def lerne_langsam(inst, Q, lauf, schritte, seed=K.SEED_ONLINE):
    w = inst.welt
    speicher = []
    s, t_ep = w.start, 0

    def zufall(strom, zaehler):
        return float(rng.uniform(seed, strom, np.uint64(lauf), np.uint64(zaehler)))

    def update(st, ac, rw, s2):
        ziel = rw + inst.gamma * (0.0 if w.endzustand[s2] else Q[s2].max())
        Q[st, ac] += 0.1 * (ziel - Q[st, ac])

    for t in range(schritte):
        beste = [a for a in range(4) if Q[s, a] >= Q[s].max() - 1e-9]
        gier = max(beste, key=lambda a: zufall(rng.STROM_TIEBREAK, t * 4 + a))
        ac = int(rng.ganzzahl(seed, rng.STROM_ZUFALLSAKTION, np.uint64(lauf), np.uint64(t), 4)) if zufall(rng.STROM_ERKUNDEN, t) < 0.1 else gier
        d = int(rutsch_richtung(np.array(ac), np.array(zufall(rng.STROM_RUTSCHEN, t)), w.p, w.rutschen))
        s2, rw = int(w.bewegung[s, d]), float(inst.Rtab[s, d])
        speicher.append((s, ac, rw, s2))
        update(s, ac, rw, s2)
        for i in range(4):
            update(*speicher[int(zufall(rng.STROM_DATEN, t * 4 + i) * (t + 1))])
        t_ep += 1
        s, t_ep = (w.start, 0) if (w.endzustand[s2] or t_ep >= 64) else (s2, t_ep)
    return Q


@pytest.mark.parametrize("q0", [0.0, -10.0, -100.0, None])
def test_startwerte_wie_in_der_langsamen_wertiteration(inst, log, q0):
    weiter = ~inst.welt.endzustand          # die Zeile des Zielfelds wird nie gelesen (am Ziel zählt die Zukunft 0)
    assert K.startwerte(inst, log, q0)[weiter] == pytest.approx(startwerte_langsam(inst, log, q0)[weiter], abs=1e-8)


@pytest.mark.parametrize("q0, lauf", [(0.0, 0), (-10.0, 2), (-100.0, 1), (None, 0)])
def test_weiterlernen_wie_schritt_fuer_schritt(inst, log, q0, lauf):
    schritte = 400
    g, punkte = K.laufe(inst, log, (q0,), laeufe=lauf + 1, schritte=schritte, jede=200)
    prio = ld.prioritaet(inst, 7 * inst.welt.seed + 1)
    for k, t in enumerate(punkte):
        Q = lerne_langsam(inst, startwerte_langsam(inst, log, q0), lauf, int(t))
        assert g[0, lauf, k] == pytest.approx(gap_langsam(inst, Q, prio), abs=1e-6), (q0, lauf, t)
