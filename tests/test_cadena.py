"""Tests de las piezas base. Los casos "a mano" tienen la cuenta escrita en el docstring."""
import numpy as np
import pytest

from simulacion import cadena as c

# Grafo pequeño con 2 canales: START=0, A=1, B=2, CONV=3, NULL=4
A, B, CONV, NULL = 1, 2, 3, 4


def dos_ramas(conv_a, conv_b):
    """START -> A 0,5 / B 0,5; A -> CONV conv_a; B -> CONV conv_b; resto a NULL."""
    return c.matriz({0: [0, .5, .5, 0, 0],
                     1: [0, 0, 0, conv_a, 1 - conv_a],
                     2: [0, 0, 0, conv_b, 1 - conv_b]}, n_canales=2)


# --------------------------------------------------------------------------- p(P)

def test_prob_conversion_dos_ramas():
    """p = 0,5·0,5 + 0,5·0,2 = 0,35."""
    assert c.prob_conversion(dos_ramas(.5, .2)) == pytest.approx(.35, abs=1e-14)


def test_prob_conversion_y_visitas_con_ciclo():
    """START -> A (1); A -> B 0,5, CONV 0,25, NULL 0,25; B -> A 0,5, NULL 0,5.
    a = 0,25 + 0,5·b, b = 0,5·a  =>  a = 1/3.
    Visitas: v(A) = 1 + 0,25·v(A) => 4/3; v(B) = 0,5·v(A) = 2/3; v(START) = 1."""
    P = c.matriz({0: [0, 1, 0, 0, 0],
                  1: [0, 0, .5, .25, .25],
                  2: [0, .5, 0, 0, .5]}, n_canales=2)
    assert c.prob_conversion(P) == pytest.approx(1 / 3, abs=1e-14)
    np.testing.assert_allclose(c.visitas_esperadas(P), [1, 4 / 3, 2 / 3], atol=1e-14)


def test_matriz_rechaza_filas_que_no_suman_uno():
    with pytest.raises(ValueError):
        c.matriz({0: [0, .5, .4, 0, 0]}, n_canales=2)


# --------------------------------------------------------------------------- cadena agregada

def test_cadena_agregada_a_mano():
    """Ambos tipos: START -> A. Tipo 1 (peso 0,25): A -> CONV 0,8. Tipo 2 (0,75): A -> CONV 0,2.
    Cada tipo visita A una vez, así que P̄(A, CONV) = 0,25·0,8 + 0,75·0,2 = 0,35."""
    t1 = c.matriz({0: [0, 1, 0, 0, 0], 1: [0, 0, 0, .8, .2], 2: [0, 0, 0, 0, 1]}, n_canales=2)
    t2 = c.matriz({0: [0, 1, 0, 0, 0], 1: [0, 0, 0, .2, .8], 2: [0, 0, 0, 0, 1]}, n_canales=2)
    Pagr = c.cadena_agregada([t1, t2], [.25, .75])
    assert Pagr[A, CONV] == pytest.approx(.35, abs=1e-14)
    assert Pagr[A, NULL] == pytest.approx(.65, abs=1e-14)
    # B no lo visita nadie: su fila queda yendo a NULL
    assert Pagr[B, NULL] == 1.0


def test_cadena_agregada_pondera_por_visitas():
    """Tipo 1 (0,5): START -> A -> CONV. Tipo 2 (0,5): START -> B -> A -> NULL.
    A recibe visitas de ambos tipos; START y B solo de lo que hacen. Comprobamos P̄(START,·) y P̄(A,·)."""
    t1 = c.matriz({0: [0, 1, 0, 0, 0], 1: [0, 0, 0, 1, 0], 2: [0, 0, 0, 0, 1]}, n_canales=2)
    t2 = c.matriz({0: [0, 0, 1, 0, 0], 1: [0, 0, 0, 0, 1], 2: [0, 1, 0, 0, 0]}, n_canales=2)
    Pagr = c.cadena_agregada([t1, t2], [.5, .5])
    np.testing.assert_allclose(Pagr[0], [0, .5, .5, 0, 0], atol=1e-14)
    np.testing.assert_allclose(Pagr[A], [0, 0, 0, .5, .5], atol=1e-14)
    np.testing.assert_allclose(Pagr[B], [0, 1, 0, 0, 0], atol=1e-14)


def test_cadena_agregada_de_tipos_iguales_es_la_misma():
    P = dos_ramas(.5, .2)
    np.testing.assert_allclose(c.cadena_agregada([P, P], [.4, .6]), P, atol=1e-14)


def test_cadena_agregada_conserva_visitas_y_conversion(juguete):
    """Conservación de flujo: las visitas esperadas de P̄ son la mezcla de las visitas de cada tipo,
    y por tanto p(P̄) = Σ_k w_k p(P_k)."""
    tipos, pesos = juguete
    Pagr = c.cadena_agregada(tipos, pesos)
    mezcla = sum(w * c.visitas_esperadas(P) for P, w in zip(tipos, pesos))
    np.testing.assert_allclose(c.visitas_esperadas(Pagr), mezcla, atol=1e-12)
    assert c.prob_conversion(Pagr) == pytest.approx(c.prob_conversion_mezcla(tipos, pesos), abs=1e-12)


# --------------------------------------------------------------------------- removal effects

def test_re_null_a_mano():
    """Sin A (a NULL): p = 0,5·0,2 = 0,1  =>  RE_null(A) = 1 - 0,1/0,35 = 5/7."""
    assert c.re_null(dos_ramas(.5, .2), A) == pytest.approx(5 / 7, abs=1e-14)


def test_re_renorm_a_mano():
    """Sin A renormalizando: START -> B 1, p = 0,2  =>  RE_renorm(A) = 1 - 0,2/0,35 = 3/7."""
    assert c.re_renorm(dos_ramas(.5, .2), A) == pytest.approx(3 / 7, abs=1e-14)


def test_re_renorm_negativo_a_mano():
    """A convierte 0,1 y B 0,5: p = 0,3. Renormalizando todo va a B: p = 0,5 => RE_renorm(A) = -2/3."""
    assert c.re_renorm(dos_ramas(.1, .5), A) == pytest.approx(-2 / 3, abs=1e-14)


def test_quitar_a_null_y_renormalizando_dejan_matrices_estocasticas(juguete):
    for P in juguete[0]:
        for canal in (1, 2, 3):
            c.comprobar_estocastica(c.quitar_a_null(P, canal))
            c.comprobar_estocastica(c.quitar_renormalizando(P, canal))


# --------------------------------------------------------------------------- intervención estructural

@pytest.mark.parametrize("rho", [0, .3, .5, 1])
def test_intervencion_a_mano(rho):
    """Quitar A redirigiendo a B: START -> B 0,5 + 0,5ρ, NULL 0,5(1-ρ).
    p = (0,5 + 0,5ρ)·0,2  =>  θ = 1 - (0,1 + 0,1ρ)/0,35."""
    P = dos_ramas(.5, .2)
    Pdo = c.intervencion(P, A, rho, B)
    c.comprobar_estocastica(Pdo)
    np.testing.assert_allclose(Pdo[0], [0, 0, .5 + .5 * rho, 0, .5 * (1 - rho)], atol=1e-14)
    assert c.theta([P], [1.0], A, rho, B) == pytest.approx(1 - (.1 + .1 * rho) / .35, abs=1e-14)


def test_intervencion_con_nucleo_repartido():
    """Núcleo 50 % a B y 50 % a CONV, ρ = 1: START -> B 0,75, CONV 0,25. p = 0,75·0,2 + 0,25 = 0,4."""
    P = dos_ramas(.5, .2)
    r = np.array([0, 0, .5, .5, 0])
    assert c.prob_conversion(c.intervencion(P, A, 1.0, r)) == pytest.approx(.4, abs=1e-14)


def test_intervencion_rechaza_entradas_invalidas():
    P = dos_ramas(.5, .2)
    with pytest.raises(ValueError):
        c.intervencion(P, A, 1.5, B)
    with pytest.raises(ValueError):
        c.intervencion(P, A, .5, A)


def test_theta_cero_es_re_null_de_cada_tipo():
    """Con ρ = 0 cualquier recorrido que llegaría a c acaba en NULL, igual que con c -> NULL."""
    P = dos_ramas(.5, .2)
    assert c.theta([P], [1.0], A, 0.0, B) == pytest.approx(c.re_null(P, A), abs=1e-14)


# --------------------------------------------------------------------------- descomposición

@pytest.mark.parametrize("canal", [1, 2, 3])
@pytest.mark.parametrize("rho", [0, .25, .5, 1])
def test_descomposicion_suma_exactamente(juguete, canal, rho):
    tipos, pesos = juguete
    nucleo = 3 if canal != 3 else 2
    d = c.descomposicion(tipos, pesos, canal, rho, nucleo)
    assert d["sesgo_heterogeneidad"] + d["sesgo_redireccion"] == pytest.approx(d["sesgo_total"], abs=1e-14)
    assert d["re_null"] - d["theta_rho"] == pytest.approx(d["sesgo_total"], abs=1e-14)


# --------------------------------------------------------------------------- reproducción del juguete

@pytest.mark.parametrize("canal, re_null, re_renorm, theta0, theta1", [
    (2, .793, .634, .793, .068),   # B
    (1, .373, -.172, .247, .042),  # A
])
def test_reproduce_tabla_claude_md(juguete, canal, re_null, re_renorm, theta0, theta1):
    tipos, pesos = juguete
    Pagr = c.cadena_agregada(tipos, pesos)
    assert round(c.re_null(Pagr, canal), 3) == re_null
    assert round(c.re_renorm(Pagr, canal), 3) == re_renorm
    assert round(c.theta(tipos, pesos, canal, 0, 3), 3) == theta0
    assert round(c.theta(tipos, pesos, canal, 1, 3), 3) == theta1
    assert c.theta(tipos, pesos, canal, 0, 3) == pytest.approx(c.re_null_tipo_a_tipo(tipos, pesos, canal), abs=1e-14)
