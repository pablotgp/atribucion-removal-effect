"""Tests de simulacion/redireccion.py: partes que se siguen de la teoría (no el valor de λ_prefijo)."""
import pytest

from simulacion import cadena as c
from simulacion import redireccion as r

A, B, D = 1, 2, 3


def test_lambda_verdadero_del_juguete_cuenta_a_mano(juguete):
    """teoria/redireccion.md, sección 2: T = 0,427, ḡ(D) = 0,02975/0,1465, g_red = 0,18515/0,427."""
    tipos, pesos = juguete
    res = r.lambda_prefijo(tipos, pesos, B, D, n=3)
    assert res["T"] == pytest.approx(.427, abs=1e-14)
    assert res["g_bar"] == pytest.approx(.02975 / .1465, abs=1e-14)
    assert res["g_red"] == pytest.approx(.18515 / .427, abs=1e-14)
    assert res["masa_sin_soporte"] == 0


@pytest.mark.parametrize("canal", [A, B])
def test_lema3_prima_reproduce_theta(juguete, canal):
    tipos, pesos = juguete
    res = r.lambda_prefijo(tipos, pesos, canal, D, n=3)
    a = r.recuperado_con_rho1(res["lambda_verdadero"], res["g_bar"], res["T"], res["p_bar"])
    assert c.theta(tipos, pesos, canal, 0, D) - a == pytest.approx(c.theta(tipos, pesos, canal, 1, D), abs=1e-14)


def test_descomposicion_suma(juguete):
    tipos, pesos = juguete
    res = r.lambda_prefijo(tipos, pesos, B, D, n=3)
    assert res["componente_prefijo"] + res["componente_eleccion"] == pytest.approx(res["g_red"] - res["g_bar"], abs=1e-14)


def test_prefijo_identifica_lambda_si_la_eleccion_no_depende_del_tipo():
    """Si P_k(s, c)/P_k(s, r) es igual en los dos tipos en cada estado, (I) se cumple y λ_prefijo = λ.
    Tipo 1 llega sobre todo a A, tipo 2 casi no. B:D es 1:3 desde START y 3:1 desde A en los dos tipos, así que
    B recibe más clientes vía A (sobre todo tipo 1) y la selección es solo por prefijo."""
    t1 = c.matriz({0: [0, .8, .05, .15, 0, 0], 1: [0, 0, .6, .2, 0, .2],
                   2: [0, 0, 0, 0, .7, .3], 3: [0, 0, 0, 0, .6, .4]}, n_canales=3)
    t2 = c.matriz({0: [0, .1, .15, .45, 0, .3], 1: [0, 0, .3, .1, 0, .6],
                   2: [0, 0, 0, 0, .1, .9], 3: [0, 0, 0, 0, .05, .95]}, n_canales=3)
    res = r.lambda_prefijo([t1, t2], [.5, .5], B, D, n=3)
    assert res["componente_eleccion"] == pytest.approx(0, abs=1e-14)
    assert res["lambda_prefijo"] == pytest.approx(res["lambda_verdadero"], abs=1e-14)
    assert abs(res["lambda_verdadero"] - 1) > .05


def test_rho_ruptura_a_mano():
    assert r.rho_ruptura_umbral(.8, .5, .3) == pytest.approx(1.0)
    assert r.rho_ruptura_ranking(.8, .7, .3, .2) == pytest.approx(1.0)
    assert r.rho_ruptura_ranking(.3, .2, .8, .7) == pytest.approx(1.0)
    assert r.rho_ruptura_ranking(.8, .2, .3, .7) == float("inf")
