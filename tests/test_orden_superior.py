"""Tests de teoria/orden_superior.md."""
import pytest

from simulacion import cadena as c
from simulacion import escenarios as e

A, B, D = 1, 2, 3


def test_orden_1_coincide_con_la_cadena_original(juguete):
    tipos, pesos = juguete
    for canal in (A, B, D):
        assert c.re_null_orden_n(tipos, pesos, canal, 1) == pytest.approx(
            c.re_null(c.cadena_agregada(tipos, pesos), canal), abs=1e-14)


@pytest.mark.parametrize("n", [1, 2, 3])
def test_conversion_de_orden_n_es_la_real(juguete, n):
    tipos, pesos = juguete
    _, Pn = c.cadena_orden_n(tipos, pesos, n)
    assert c.prob_conversion(Pn) == pytest.approx(c.prob_conversion_mezcla(tipos, pesos), abs=1e-14)


def test_ventanas_a_mano():
    """Grafo con ciclo A <-> B y orden 2: ventanas alcanzables (START,), (START,A), (A,B), (B,A)."""
    P = c.matriz({0: [0, 1, 0, 0, 0], 1: [0, 0, .5, .25, .25], 2: [0, .5, 0, 0, .5]}, n_canales=2)
    ventanas, (L,) = c.levantar([P], 2)
    assert sorted(ventanas) == sorted([(0,), (0, 1), (1, 2), (2, 1)])
    assert c.prob_conversion(L) == pytest.approx(1 / 3, abs=1e-14)


def test_teorema4_juguete_canal_a_orden_2(juguete):
    """Después de A como mucho hay una visita transitoria más (B o D): el orden 2 elimina el sesgo."""
    tipos, pesos = juguete
    assert abs(c.sesgo_heterogeneidad_orden_n(tipos, pesos, A, 1)) > .1
    assert c.sesgo_heterogeneidad_orden_n(tipos, pesos, A, 2) == pytest.approx(0.0, abs=1e-14)


def test_teorema3_fraccion_de_conversiones_que_tocan_c(juguete):
    """θ_c(0) = Pr(convierte y pasa por c) / Pr(convierte), con Pr(convierte y pasa por c) = p̄ - Σ w_k p(P_k^{(c)})."""
    tipos, pesos = juguete
    pbar = c.prob_conversion_mezcla(tipos, pesos)
    for canal in (A, B, D):
        tocan = sum(w * (c.prob_conversion(P) - c.prob_conversion(c.quitar_a_null(P, canal))) for P, w in zip(tipos, pesos))
        assert c.theta(tipos, pesos, canal, 0.0, D if canal != D else B) == pytest.approx(tocan / pbar, abs=1e-14)
