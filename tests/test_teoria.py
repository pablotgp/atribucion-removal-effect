"""Tests de teoria/heterogeneidad.md: casos con la cuenta hecha a mano en el documento."""
import pytest

from simulacion import cadena as c

A, B, D = 1, 2, 3


def contraejemplo():
    """Sección 6 de teoria/heterogeneidad.md."""
    t1 = c.matriz({0: [0, .2, .3, .3, 0, .2], 1: [0, 0, .4, .4, .1, .1],
                   2: [0, 0, 0, 0, .6, .4], 3: [0, 0, 0, 0, .2, .8]}, n_canales=3)
    t2 = c.matriz({0: [0, .6, .1, .1, 0, .2], 1: [0, 0, .4, .4, .1, .1],
                   2: [0, 0, 0, 0, .2, .8], 3: [0, 0, 0, 0, .6, .4]}, n_canales=3)
    return [t1, t2], [.5, .5]


def sesgo_het_directo(tipos, pesos, canal):
    return c.descomposicion(tipos, pesos, canal, 0.0, D if canal != D else B)["sesgo_heterogeneidad"]


def test_teorema1_en_el_juguete(juguete):
    tipos, pesos = juguete
    for canal in (A, B, D):
        assert c.sesgo_heterogeneidad_teorema1(tipos, pesos, canal) == pytest.approx(
            sesgo_het_directo(tipos, pesos, canal), abs=1e-14)


def test_b_es_canal_final_y_su_sesgo_es_cero(juguete):
    tipos, pesos = juguete
    assert c.estados_que_violan_C(tipos, pesos, B) == []
    assert sesgo_het_directo(tipos, pesos, B) == pytest.approx(0.0, abs=1e-14)


def test_teorema2_juguete_canal_a_cuenta_a_mano(juguete):
    """Tabla de la sección 5: términos 0,027996/p̄ (B) y 0,004193/p̄ (D), p̄ = 0,25565."""
    tipos, pesos = juguete
    pbar = .25565
    assert c.prob_conversion_mezcla(tipos, pesos) == pytest.approx(pbar, abs=1e-12)
    r = c.sesgo_heterogeneidad_k2_terminales(tipos, pesos, A)
    assert r["valida"]
    assert r["terminos"][B] == pytest.approx(.55 * (.225 * .105 - .07 * .027) / .427 / pbar, abs=1e-14)
    assert r["terminos"][D] == pytest.approx(.65 * (.03 * .042 - .07 * .0045) / .1465 / pbar, abs=1e-14)
    assert r["sesgo"] == pytest.approx(sesgo_het_directo(tipos, pesos, A), abs=1e-14)


def test_contraejemplo_condicion_no_necesaria():
    tipos, pesos = contraejemplo()
    # La condición (C) falla en B y en D ...
    assert c.estados_que_violan_C(tipos, pesos, A) == [B, D]
    r = c.sesgo_heterogeneidad_k2_terminales(tipos, pesos, A)
    assert r["terminos"][B] == pytest.approx(.4 * .016 / .36 / c.prob_conversion_mezcla(tipos, pesos), abs=1e-14)
    assert r["terminos"][D] == pytest.approx(-r["terminos"][B], abs=1e-14)
    # ... y aun así el sesgo de heterogeneidad es 0
    assert sesgo_het_directo(tipos, pesos, A) == pytest.approx(0.0, abs=1e-14)


@pytest.mark.parametrize("canal", [A, B])
@pytest.mark.parametrize("rho", [.3, 1.0])
def test_lema3_redireccion_al_directo_en_el_juguete(juguete, canal, rho):
    """D es terminal, así que el Lema 3 da el sesgo de redirección exacto."""
    tipos, pesos = juguete
    d = c.descomposicion(tipos, pesos, canal, rho, D)
    assert c.sesgo_redireccion_lema3(tipos, pesos, canal, rho, D) == pytest.approx(d["sesgo_redireccion"], abs=1e-14)


def test_prob_llegar_a_mano(juguete):
    """Intención alta: llega a B directo (0,75) o vía A (0,15·0,6) => 0,84."""
    assert c.prob_llegar(juguete[0][0], B) == pytest.approx(.84, abs=1e-14)
