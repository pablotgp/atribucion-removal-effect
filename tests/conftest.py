"""Fixtures compartidas: el DGP del juguete (exploracion/juguete.py) con la convención de simulacion/cadena.py."""
import pytest

from simulacion.cadena import matriz

A, B, D = 1, 2, 3  # canales; CONV = 4, NULL = 5


@pytest.fixture
def juguete():
    alta = matriz({0: [0, .15, .75, .10, 0, 0], 1: [0, 0, .6, .1, .05, .25],
                   2: [0, 0, 0, 0, .7, .3], 3: [0, 0, 0, 0, .7, .3]}, n_canales=3)
    baja = matriz({0: [0, .6, .1, .1, 0, .2], 1: [0, 0, .25, .1, .05, .6],
                   2: [0, 0, 0, 0, .15, .85], 3: [0, 0, 0, 0, .05, .95]}, n_canales=3)
    return [alta, baja], [.3, .7]
