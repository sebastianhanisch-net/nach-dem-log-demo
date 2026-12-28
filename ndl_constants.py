"""Konstanten: Messaufbau, Auswahlwerte, Farben, Presets."""

ARTEN = ("zufall", "experte", "mix", "schlecht")          # Namen der Datenarten in rw_logdaten
ART_NAME = {"zufall": "Zufall", "experte": "Experte mit Rauschen", "mix": "Mischung", "schlecht": "Experte mit Fehlern"}
ART_HILFE = {
    "zufall": "Ein Fahrer, der in jeder Zelle eine zufällige Richtung wählt.",
    "experte": "Ein guter Fahrer, der in einem Fünftel der Schritte eine zufällige Richtung wählt.",
    "mix": "Je Fahrt eine Münze: mit Wahrscheinlichkeit 1/2 Zufall, sonst Experte mit Rauschen.",
    "schlecht": "Wie der Experte, aber in jeder Zelle mit Wahrscheinlichkeit 1/4 eine fest gezogene Zufallsrichtung statt der optimalen.",
}

# Startwerte unbelegter Paare. None = ohne Log (alles beginnt bei 0). Der fünfte Wert steht nur in der Rechnung von Hand.
OHNE, NULL, MITTEL, STRENG, FAST = 0, 1, 2, 3, 4
STARTWERTE = (None, 0.0, -10.0, -100.0, -99.99)
GEZEICHNET = (NULL, MITTEL, STRENG, OHNE)
LINIE_NAME = {OHNE: "ohne Log", NULL: "Startwert 0", MITTEL: "Startwert −10", STRENG: "Startwert −100", FAST: "Startwert −99,99"}
LINIE_FARBE = {OHNE: "#8c8c8c", NULL: "#d97706", MITTEL: "#2F6B65", STRENG: "#7c3aed"}
LINIE_STRICH = {OHNE: "dash", NULL: "solid", MITTEL: "solid", STRENG: "solid"}

LAENGEN = (500, 2000)                                     # Übergänge im Log
LABYRINTHE = list(range(500, 530)) + list(range(700, 730))
LAEUFE, SCHRITTE, JEDE = 40, 5000, 100
EGAL = 0.02                                               # Flächen, die höchstens so weit auseinanderliegen, gelten als gleich gut

DEFAULT_ART, DEFAULT_N, DEFAULT_LAB = "schlecht", 500, 705          # Labyrinth: ndl_evaluation.typisches_labyrinth()

PRESETS = {
    "Log mit Fehlern (Voreinstellung)": {"art": "schlecht", "n": 500, "lab": DEFAULT_LAB},
    "Zufallsfahrten": {"art": "zufall", "n": 500, "lab": DEFAULT_LAB},
    "Gutes, langes Log": {"art": "experte", "n": 2000, "lab": DEFAULT_LAB},
}
PRESET_HELP = {
    "Log mit Fehlern (Voreinstellung)": "500 Übergänge von einem Fahrer, der in etwa einem Viertel der Zellen einer fest gezogenen Zufallsrichtung folgt und in einem Fünftel der Schritte zufällig fährt.",
    "Zufallsfahrten": "500 Übergänge von zufälligem Fahren.",
    "Gutes, langes Log": "2000 Übergänge von einem guten, leicht verrauschten Fahrer.",
}
