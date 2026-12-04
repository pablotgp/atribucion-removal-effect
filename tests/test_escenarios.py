"""Los generadores producen matrices estocásticas y son reproducibles con la semilla."""
import numpy as np

from simulacion import cadena as c
from simulacion import escenarios as e


def test_rejilla_prospeccion_peaje_es_estocastica():
    n = 0
    for params, tipos, pesos in e.rejilla_prospeccion_peaje():
        for P in tipos:
            c.comprobar_estocastica(P)
        assert np.isclose(sum(pesos), 1)
        n += 1
    assert n == 135


def test_peaje_sin_efecto_causal_en_intencion_alta():
    (alta, _), _ = e.prospeccion_peaje(.3, .5, .2, .1)
    assert np.isclose(c.prob_conversion(alta, inicio=e.B), c.prob_conversion(alta, inicio=e.D))


def test_aleatorios_reproducibles_y_estocasticos():
    for gen, args in [(e.aleatorio_denso, (3, 4)), (e.aleatorio_terminales, (4,))]:
        t1, w1 = gen(np.random.default_rng(7), *args)
        t2, w2 = gen(np.random.default_rng(7), *args)
        assert all(np.array_equal(a, b) for a, b in zip(t1, t2)) and w1 == w2
        for P in t1:
            c.comprobar_estocastica(P)


def test_roles_en_prospeccion_peaje_reconocen_a_y_b():
    """En la familia construida a mano, la definición general asigna A a prospección y B a peaje."""
    tipos, pesos = e.prospeccion_peaje(.3, .8, 0, .15)
    prosp, peaje, alta, _ = e.roles_prospeccion_peaje(tipos, pesos)
    assert (prosp, peaje, alta) == (e.A, e.B, 0)
