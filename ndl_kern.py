"""Rechenkern: Ein Lagerroboter startet mit Werten aus Logdaten und lernt dann selbst weiter (Q-Learning).

Ablauf je Labyrinth und Log:
  1. Zählmodell aus dem Log, darauf Fitted-Q-Iteration. Nie belegte Paare (Zustand, Aktion) behalten den Startwert q0.
  2. Q-Learning ab diesem Stand: ε-gierig, je Schritt ein neues und K gespeicherte Updates. Gespeichert werden nur eigene Fahrten,
     die Logdaten kommen nicht in den Speicher.
  3. An festen Punkten wird die gierige Politik exakt bewertet (lineares Gleichungssystem mit dem wahren Lagerplan).

q0 = None heißt: ohne Log, alle Paare beginnen bei 0.
Der Lauf i benutzt für jeden Startwert dieselben Würfe (SplitMix64, zählerbasiert); Unterschiede kommen nur aus dem Startwert.
Datenkern: rw_logdaten, rw_welt, rw_loeser, rw_rng (Kopien aus der Linie, unverändert).
"""

import numpy as np

import rw_logdaten as ld
import rw_rng as rng
from rw_welt import rutsch_richtung

ZEILEN, RUTSCHEN = 8, 0.1
EPS, ALPHA, K_SPEICHER, SCHRITTE_EPISODE = 0.1, 0.1, 4, 64
TOL = 1e-9
SEED_ONLINE = 991


def labyrinth(nummer):
    return ld.Inst(ZEILEN, nummer, RUTSCHEN)


def log_daten(inst, art, N):
    return ld.daten(inst, art, N, 7 * inst.welt.seed + 1)


def startwerte(inst, D, q0):
    """Q-Tabelle (Zustände × 4), mit der das Weiterlernen beginnt."""
    if q0 is None:
        return np.zeros((inst.S, 4))
    return ld.fitted_q(inst, ld.zaehlmodell(inst, D), q0=float(q0))["Q"]


def laufe(inst, D, q0s, laeufe=40, schritte=5000, seed=SEED_ONLINE, jede=100):
    """Rückstand-Kurven (len(q0s), laeufe, Punkte) und die Punkte selbst. Alle Läufe rechnen gleichzeitig."""
    S, w = inst.S, inst.welt
    V = len(q0s)
    R = V * laeufe
    lauf_von = np.tile(np.arange(laeufe), V)
    Q = np.repeat(np.stack([startwerte(inst, D, q) for q in q0s]), laeufe, axis=0)
    prio = ld.prioritaet(inst, 7 * w.seed + 1)

    lauf = np.arange(laeufe, dtype=np.uint64)[:, None]
    zz = np.arange(schritte, dtype=np.uint64)[None, :]
    vier = np.arange(4, dtype=np.uint64)
    alte = np.arange(K_SPEICHER, dtype=np.uint64)
    u_eps = rng.uniform(seed, rng.STROM_ERKUNDEN, lauf, zz)[lauf_von]
    a_rnd = rng.ganzzahl(seed, rng.STROM_ZUFALLSAKTION, lauf, zz, 4)[lauf_von]
    u_rut = rng.uniform(seed, rng.STROM_RUTSCHEN, lauf, zz)[lauf_von]
    u_tie = rng.uniform(seed, rng.STROM_TIEBREAK, lauf[..., None], zz[..., None] * np.uint64(4) + vier)[lauf_von]
    u_rep = rng.uniform(seed, rng.STROM_DATEN, lauf[..., None], zz[..., None] * np.uint64(K_SPEICHER) + alte)[lauf_von]

    Bs, Ba, Bs2 = (np.zeros((R, schritte), dtype=np.int16) for _ in range(3))
    Br = np.zeros((R, schritte))
    ar = np.arange(R)
    s = np.full(R, w.start)
    t_ep = np.zeros(R, dtype=np.int64)
    punkte = np.arange(0, schritte + 1, jede)
    gaps = np.zeros((V, laeufe, len(punkte)))
    ende = w.endzustand

    def messen(k):
        pi = np.where(Q >= Q.max(axis=-1, keepdims=True) - TOL, prio[None], -1.0).argmax(axis=-1)    # (R, S)
        P = w.P[np.arange(S)[None, :], pi].copy()                                                    # (R, S, S)
        Rw = inst.bel.erwartet(w)[np.arange(S)[None, :], pi].copy()
        P[:, ende] = 0.0
        Rw[:, ende] = 0.0
        W = np.linalg.solve(np.eye(S)[None] - inst.gamma * P, Rw[..., None])[..., 0]
        gaps[:, :, k] = ((inst.vstar - W[:, w.start]) / inst.spanne).reshape(V, laeufe)

    def update(st, ac, rw, s2):
        ziel = rw + inst.gamma * np.where(ende[s2], 0.0, Q[ar, s2].max(axis=1))
        Q[ar, st, ac] += ALPHA * (ziel - Q[ar, st, ac])

    messen(0)
    k = 1
    for t in range(schritte):
        q = Q[ar, s]
        gier = np.where(q >= q.max(axis=1, keepdims=True) - TOL, u_tie[:, t], -1.0).argmax(axis=1)
        ac = np.where(u_eps[:, t] < EPS, a_rnd[:, t], gier)
        d = rutsch_richtung(ac, u_rut[:, t], w.p, w.rutschen)
        s2 = w.bewegung[s, d]
        rw = inst.Rtab[s, d]
        Bs[:, t], Ba[:, t], Bs2[:, t], Br[:, t] = s, ac, s2, rw
        update(s, ac, rw, s2)
        for i in range(K_SPEICHER):
            j = (u_rep[:, t, i] * (t + 1)).astype(np.int64)
            update(Bs[ar, j], Ba[ar, j], Br[ar, j], Bs2[ar, j])
        t_ep += 1
        neu = ende[s2] | (t_ep >= SCHRITTE_EPISODE)
        s = np.where(neu, w.start, s2)
        t_ep = np.where(neu, 0, t_ep)
        if k < len(punkte) and t + 1 == punkte[k]:
            messen(k)
            k += 1
    return gaps, punkte
