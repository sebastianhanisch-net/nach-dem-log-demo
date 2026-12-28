"""Jede Zahl und jeder Befundsatz aus README und App gegen daten/ndl_daten.npz."""

import os
from pathlib import Path

import numpy as np
import pytest

import ndl_constants as C
import ndl_evaluation as E

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
FAELLE = [(n, a) for n in C.LAENGEN for a in C.ARTEN]
z = E.zahl


def _zeile(n, art, werte):
    return f"| {C.ART_NAME[art]} | {E.tausend(n)} | " + " | ".join(z(werte[i]) for i in (C.OHNE, C.NULL, C.MITTEL, C.STRENG, C.FAST)) + " |"


def _abschnitt(titel):
    return README.split(titel, 1)[1].split("\n###", 1)[0].split("\n## ", 1)[0]


@pytest.mark.parametrize("n, art", FAELLE)
def test_tabelle_mittlerer_gap(n, art):
    assert _zeile(n, art, E.mittelwerte(n, art)) in _abschnitt("### Mittlerer gap über die 5.000 eigenen Schritte")


@pytest.mark.parametrize("n, art", FAELLE)
def test_tabelle_start(n, art):
    assert _zeile(n, art, E.startmittel(n, art)) in _abschnitt("### gap am Start")


@pytest.mark.parametrize("n, art", FAELLE)
def test_tabelle_logschritte(n, art):
    assert _zeile(n, art, E.mit_logschritten(n, art)) in _abschnitt("## Ehrliche Grenzen")


@pytest.mark.parametrize("n, art", FAELLE)
def test_tabelle_zaehlungen(n, art):
    c = E.zaehlungen(n, art)
    zeile = (f"| {C.ART_NAME[art]} | {E.tausend(n)} | {c['mittel_nahe_besten']} | {c['mittel_vor_null']} | {c['mittel_vor_streng']} | "
             f"{c['mittel_vor_ohne']} | {c['streng_hinter_ohne']} | {c['fast_vor_mittel']} |")
    assert zeile in _abschnitt("### Zählungen je Labyrinth")


# ---------------------------------------------------------------- Merksatz

def test_null_verschenkt_am_start_ein_gutes_log():
    for n in C.LAENGEN:
        s = E.startmittel(n, "experte")
        assert s[C.NULL] > 0.85 * s[C.OHNE] and s[C.MITTEL] < 0.15
    s = E.startmittel(500, "experte")
    assert f"500 Übergänge: {z(s[C.NULL])} gegen {z(s[C.OHNE])}" in README and f"mit −10 bei {z(s[C.MITTEL])}." in README


def test_nach_langen_zufallsfahrten_ist_null_im_mittel_am_besten():
    m = E.mittelwerte(2000, "zufall")
    assert min((C.NULL, C.MITTEL, C.STRENG, C.FAST), key=lambda i: m[i]) == C.NULL


def test_genau_minus_hundert_bremst_vor_allem_nach_zufallsfahrten():
    for n in C.LAENGEN:
        zufall = E.mittelwerte(n, "zufall")[C.STRENG]
        andere = max(E.mittelwerte(n, a)[C.STRENG] for a in C.ARTEN if a != "zufall")
        assert zufall > 4 * andere and zufall > E.mittelwerte(n, "zufall")[C.OHNE]


def test_minus_zehn_ist_meist_eine_gute_wahl_zwischen_null_und_minus_hundert():
    nahe = [E.zaehlungen(n, a)["mittel_nahe_besten"] for n, a in FAELLE]
    assert min(nahe) >= 48 and sum(nahe) >= 0.9 * 60 * len(FAELLE)


def test_knapp_ueber_minus_hundert_ist_nach_kurzen_zufallsfahrten_besser():
    assert E.mittelwerte(500, "zufall")[C.FAST] < E.mittelwerte(500, "zufall")[C.MITTEL] - C.EGAL
    assert E.zaehlungen(500, "zufall")["fast_vor_mittel"] > 30


def test_die_kante_im_readme():
    m = E.mittelwerte(500, "zufall")
    text = _abschnitt("### Die Kante bei −100")
    assert f"von {z(m[C.STRENG])} auf\n{z(m[C.FAST])}" in text


# ---------------------------------------------------------------- Grenzen

@pytest.mark.parametrize("n, art", FAELLE)
def test_mit_logschritten_ist_der_vorteil_in_jeder_zeile_kleiner(n, art):
    vorher, nachher = E.mittelwerte(n, art), E.mit_logschritten(n, art)
    for i in (C.NULL, C.MITTEL, C.STRENG, C.FAST):
        assert nachher[C.OHNE] - nachher[i] < vorher[C.OHNE] - vorher[i] + 1e-9


def test_in_einigen_zeilen_bleibt_kein_vorteil():
    assert any(E.mit_logschritten(n, a)[C.MITTEL] > E.mit_logschritten(n, a)[C.OHNE] for n, a in FAELLE)


def test_bereich_des_besten_werts_am_start():
    v = E.lade()["vstar"]
    assert f"zwischen {z(v.min(), 1)} und {z(v.max(), 1)}" in README


# ---------------------------------------------------------------- Voreinstellung

def test_voreinstellung_ist_das_typische_labyrinth():
    assert C.DEFAULT_LAB == E.typisches_labyrinth()


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_in_jedem_preset_ist_minus_zehn_vorn_oder_nahe(name):
    meldung, satz = E.urteil(E.fall(E.Settings(**C.PRESETS[name])))
    assert meldung == "success", satz


def test_voreinstellung_zeigt_beide_enden():
    f = E.fall(E.Settings())
    assert f.start[C.NULL] > 0.9 and f.start[C.MITTEL] < 0.2                      # 0 verschenkt am Start das Log
    assert f.flaeche[C.STRENG] > f.flaeche[C.MITTEL] + C.EGAL                     # genau −100 bremst


def test_app_und_readme_nennen_denselben_merksatz():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    for teil in ("nicht pauschal auf 0 setzen und nicht **genau** auf den Wert von „nie ankommen“", "eine gute Wahl zwischen den beiden", "nur knapp über −100 im Mittel besser",
                 "mit 2.000 Übergängen war 0"):
        assert teil in app and teil in " ".join(README.replace("\n> ", " ").split())
