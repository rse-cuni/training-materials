import pytest

from cbc.flags import absolute_neutrophil_count, is_anaemic, is_neutropenic
from cbc.io import load_samples


def test_anc_is_wbc_times_neutrophil_fraction():
    assert absolute_neutrophil_count(5.0, 60) == pytest.approx(3.0)


def test_neutropenia_threshold_is_exclusive():
    assert is_neutropenic(1.4)
    assert not is_neutropenic(1.5)


def test_anaemia_threshold_depends_on_sex():
    assert is_anaemic(125, "M")
    assert not is_anaemic(125, "F")


def test_load_samples_reads_all_rows():
    samples = load_samples("data/cbc_samples.csv")
    assert len(samples) == 72
