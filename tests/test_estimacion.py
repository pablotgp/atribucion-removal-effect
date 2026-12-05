"""Tests de simulacion/estimacion.py con recorridos inventados y cuentas a mano."""
import pytest

from simulacion import estimacion as est

REC = [(("Organic Search",), True, 2), (("Organic Search", "Direct"), True, 3), (("Social",), False, 10),
       (("Social", "Direct"), True, 1), (("Direct",), False, 4)]


def test_resumen_basico_a_mano():
    b = est.resumen_basico(REC)
    assert b["N"] == 20 and b["conversiones"] == 6
    assert b["theta0"]["Direct"] == pytest.approx(4 / 6)
    assert b["theta0"]["Organic Search"] == pytest.approx(5 / 6)
    assert b["T"]["Social"] == pytest.approx(11 / 20)


def test_g_bar_a_mano():
    """Entradas en Direct: 3 (convierten) + 1 (convierte) + 4 (no) = 8; convierten 4."""
    assert est.g_bar(REC, "Direct") == pytest.approx(4 / 8)


def test_conversion_de_la_cadena_estimada_es_la_empirica():
    for n in (1, 2, 3):
        assert est.re_null_orden_n(REC, n)["p"] == pytest.approx(6 / 20, abs=1e-14)


def test_orden_suficiente_da_exactamente_el_teorema3():
    """Con n >= longitud máxima + 1 (la ventana incluye START), RE_null estimado = fracción de conversiones con c."""
    b = est.resumen_basico(REC)
    re = est.re_null_orden_n(REC, 3)["re"]
    for ch in b["canales"]:
        assert re[ch] == pytest.approx(b["theta0"][ch], abs=1e-12)


def test_re_null_orden_1_a_mano():
    """Orden 1. START -> Organic 5, Social 11, Direct 4 (de 20). Direct -> CONV 4/8. Organic -> CONV 2/5, Direct 3/5.
    Social -> Direct 1/11, NULL 10/11. Sin Organic: p = (11/20)(1/11)(1/2) + (4/20)(1/2) = 0,025 + 0,1 = 0,125.
    p = 0,3, así que RE = 1 - 0,125/0,3 = 7/12."""
    assert est.re_null_orden_n(REC, 1)["re"]["Organic Search"] == pytest.approx(7 / 12, abs=1e-12)


def test_g_bar_colapsado_a_mano():
    """(Direct, Direct, Organic) convierte, 2 visitantes; (Direct,) no convierte, 2 visitantes.
    Por sesión: entradas en Direct = 2·2 + 2 = 6, convierten 4 -> 2/3. Colapsado: 2 + 2 = 4, convierten 2 -> 1/2."""
    rec = [(("Direct", "Direct", "Organic Search"), True, 2), (("Direct",), False, 2)]
    assert est.g_bar(rec, "Direct") == pytest.approx(2 / 3)
    assert est.g_bar_colapsado(rec, "Direct") == pytest.approx(1 / 2)
    assert est.colapsar(("A", "A", "B", "A")) == ("A", "B", "A")
