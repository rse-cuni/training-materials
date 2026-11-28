"""Clinical flags for CBC values.

Units: wbc in 10^9/L, neut_pct in %, hgb in g/L.
"""

NEUTROPENIA_ANC = 1.5  # 10^9/L
ANAEMIA_HGB = {"F": 120, "M": 130}  # g/L, by sex


def absolute_neutrophil_count(wbc, neut_pct):
    """Absolute neutrophil count (ANC) in 10^9/L."""
    return wbc * neut_pct / 100


def is_neutropenic(anc):
    """True if the ANC is below the neutropenia threshold."""
    return anc < NEUTROPENIA_ANC


def is_anaemic(hgb, sex):
    """True if haemoglobin is below the threshold for this sex ("F" or "M")."""
    return hgb < ANAEMIA_HGB[sex]
