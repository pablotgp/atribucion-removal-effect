"""Redirección: λ verdadero, λ identificado por reponderación del prefijo y puntos de ruptura.

Ver teoria/redireccion.md (Lema 3') y teoria/identificacion_lambda.md. Todo exacto, sin muestras.
El prefijo es la ventana de los n últimos estados antes de elegir el siguiente canal (simulacion.cadena.levantar).
"""
from __future__ import annotations

import numpy as np

from simulacion import cadena as c


def lambda_prefijo(matrices, pesos, canal: int, destino: int, n: int) -> dict:
    """λ verdadero, λ ingenuo (= 1) y λ ajustado por el prefijo de longitud n, con su descomposición.

    Supone (S): desde `destino` no se puede volver a `canal`. Los donantes son todas las entradas observadas en el
    destino; el grupo objetivo, las primeras entradas en el canal (las que se redirigirían).
    """
    ventanas, levantadas = c.levantar(matrices, n)
    g = [c.prob_conversion(P, inicio=destino) for P in matrices]   # g_k(r)
    pbar = c.prob_conversion_mezcla(matrices, pesos)
    filas = []
    for i, h in enumerate(ventanas):
        s = h[-1]
        if s == canal:
            continue
        v = [c.visitas_esperadas(L)[i] for L in levantadas]
        u = [c.visitas_esperadas(c.quitar_a_null_orden_n(L, ventanas, canal))[i] for L in levantadas]
        obj = [pesos[k] * u[k] * matrices[k][s, canal] for k in range(len(matrices))]    # entran en c por 1.ª vez
        don = [pesos[k] * v[k] * matrices[k][s, destino] for k in range(len(matrices))]  # entran en r
        if sum(obj) == 0 and sum(don) == 0:
            continue
        filas.append({
            "prefijo": h, "N_c": sum(obj), "N_r": sum(don),
            "m_r": sum(d * gk for d, gk in zip(don, g)) / sum(don) if sum(don) > 0 else None,
            "m_r_c": sum(o * gk for o, gk in zip(obj, g)) / sum(obj) if sum(obj) > 0 else None,
        })
    T = sum(f["N_c"] for f in filas)
    Nr = sum(f["N_r"] for f in filas)
    sin_soporte = sum(f["N_c"] for f in filas if f["N_r"] == 0) / T
    g_red = sum(f["N_c"] * f["m_r_c"] for f in filas if f["N_c"] > 0) / T
    gbar = sum(f["N_r"] * f["m_r"] for f in filas if f["N_r"] > 0) / Nr
    g_pref = sum(f["N_c"] * f["m_r"] for f in filas if f["N_c"] > 0 and f["N_r"] > 0) / (T * (1 - sin_soporte)) if sin_soporte < 1 else np.nan
    lam, lam_pref = g_red / gbar, g_pref / gbar
    return {
        "T": T, "p_bar": pbar, "g_red": g_red, "g_bar": gbar, "g_pref": g_pref,
        "lambda_verdadero": lam, "lambda_ingenuo": 1.0, "lambda_prefijo": lam_pref,
        "fraccion_recuperada": (lam_pref - 1) / (lam - 1) if lam != 1 else np.nan,
        "componente_prefijo": g_pref - gbar, "componente_eleccion": g_red - g_pref,
        "masa_sin_soporte": sin_soporte, "prefijos": filas,
    }


def recuperado_con_rho1(lam: float, gbar: float, T: float, pbar: float) -> float:
    """a_c = λ ḡ(r) T(c) / p̄: lo que la redirección recupera con ρ = 1 (Lema 3')."""
    return lam * gbar * T / pbar


def rho_ruptura_umbral(theta0: float, a: float, tau: float) -> float:
    """Menor ρ con θ_c(ρ) < τ: (θ_c(0) - τ)/a. Puede salir fuera de [0, 1]."""
    return (theta0 - tau) / a


def rho_ruptura_ranking(theta0_c: float, a_c: float, theta0_cp: float, a_cp: float) -> float:
    """Menor ρ común que invierte el orden entre c (θ_c(0) > θ_c'(0)) y c'. inf si nunca se invierte."""
    if theta0_c < theta0_cp:
        theta0_c, a_c, theta0_cp, a_cp = theta0_cp, a_cp, theta0_c, a_c
    return (theta0_c - theta0_cp) / (a_c - a_cp) if a_c > a_cp else float("inf")
