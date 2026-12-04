"""Piezas base: cadenas absorbentes, cadena agregada, removal effects e intervención estructural.

Convención de estados (para cualquier número de canales m):
    índice 0            -> START
    índices 1..m        -> canales
    índice m + 1        -> CONV  (absorbente)
    índice m + 2        -> NULL  (absorbente)
Todos los estados anteriores a CONV son transitorios. Una matriz P es de tamaño (m + 3) x (m + 3).

Todo se calcula de forma exacta con la matriz fundamental N = (I - Q)^-1 (sin Monte Carlo).
Las definiciones siguen la sección "Definiciones" de CLAUDE.md.
"""
from __future__ import annotations

import numpy as np

START = 0
TOL_FILAS = 1e-12


# --------------------------------------------------------------------------- estructura

def indices(P: np.ndarray) -> tuple[list[int], int, int]:
    """Devuelve (transitorios, CONV, NULL) para una matriz con la convención del módulo."""
    n = P.shape[0]
    return list(range(n - 2)), n - 2, n - 1


def matriz(filas: dict[int, list[float]], n_canales: int) -> np.ndarray:
    """Construye P a partir de las filas de los estados transitorios; CONV y NULL quedan absorbentes."""
    n = n_canales + 3
    P = np.zeros((n, n))
    for i, fila in filas.items():
        P[i] = fila
    _, conv, null = indices(P)
    P[conv, conv] = 1.0
    P[null, null] = 1.0
    comprobar_estocastica(P)
    return P


def comprobar_estocastica(P: np.ndarray) -> None:
    """Lanza ValueError si P tiene entradas negativas o alguna fila no suma 1."""
    if np.any(P < -TOL_FILAS):
        raise ValueError("La matriz tiene probabilidades negativas.")
    sumas = P.sum(axis=1)
    if not np.allclose(sumas, 1.0, atol=1e-9):
        raise ValueError(f"Las filas no suman 1: {sumas}")


# --------------------------------------------------------------------------- probabilidad de conversión

def matriz_fundamental(P: np.ndarray) -> np.ndarray:
    """N = (I - Q)^-1: N[i, j] = visitas esperadas a j partiendo de i (contando la visita inicial)."""
    trans, _, _ = indices(P)
    Q = P[np.ix_(trans, trans)]
    return np.linalg.inv(np.eye(len(trans)) - Q)


def visitas_esperadas(P: np.ndarray, inicio: int = START) -> np.ndarray:
    """v(i): visitas esperadas a cada estado transitorio partiendo de `inicio`."""
    return matriz_fundamental(P)[inicio]


def prob_conversion(P: np.ndarray, inicio: int = START) -> float:
    """p(P): probabilidad de absorción en CONV partiendo de `inicio` (B = N·R)."""
    trans, conv, _ = indices(P)
    N = matriz_fundamental(P)
    return float(N[inicio] @ P[trans, conv])


def prob_conversion_mezcla(matrices, pesos) -> float:
    """Σ_k w_k p(P_k): conversión real de la población mezclada."""
    return float(sum(w * prob_conversion(P) for P, w in zip(matrices, pesos)))


# --------------------------------------------------------------------------- cadena agregada

def cadena_agregada(matrices, pesos) -> np.ndarray:
    """Cadena de primer orden que estima un analista con los recorridos mezclados (límite del EMV).

    P̄(i,·) = Σ_k w_k v_k(i) P_k(i,·) / Σ_k w_k v_k(i).
    Un estado que no visita ningún tipo no aparece en los datos: su fila se deja yendo a NULL
    (es irrelevante para cualquier probabilidad desde START).
    """
    pesos = np.asarray(pesos, dtype=float)
    if not np.isclose(pesos.sum(), 1.0):
        raise ValueError("Los pesos de los tipos deben sumar 1.")
    trans, conv, null = indices(matrices[0])
    n = matrices[0].shape[0]
    flujo = np.zeros((n, n))
    for P, w in zip(matrices, pesos):
        v = visitas_esperadas(P)
        for i in trans:
            flujo[i] += w * v[i] * P[i]
    Pagr = np.zeros((n, n))
    for i in trans:
        total = flujo[i].sum()
        if total > 0:
            Pagr[i] = flujo[i] / total
        else:
            Pagr[i, null] = 1.0
    Pagr[conv, conv] = 1.0
    Pagr[null, null] = 1.0
    return Pagr


# --------------------------------------------------------------------------- removal effects

def quitar_a_null(P: np.ndarray, canal: int) -> np.ndarray:
    """Variante ChannelAttribution: la fila del canal pasa a ir a NULL con probabilidad 1."""
    _, _, null = indices(P)
    P = P.copy()
    P[canal] = 0.0
    P[canal, null] = 1.0
    return P


def quitar_renormalizando(P: np.ndarray, canal: int) -> np.ndarray:
    """Variante 'borrar y renormalizar': se elimina la columna del canal y se renormalizan las filas."""
    trans, _, null = indices(P)
    P = P.copy()
    for i in trans:
        P[i, canal] = 0.0
        if i != canal and P[i].sum() > 0:
            P[i] /= P[i].sum()
    P[canal] = 0.0
    P[canal, null] = 1.0
    return P


def re_null(P: np.ndarray, canal: int) -> float:
    """RE_null(c) = 1 - p(P^{c->NULL}) / p(P)."""
    return 1.0 - prob_conversion(quitar_a_null(P, canal)) / prob_conversion(P)


def re_renorm(P: np.ndarray, canal: int) -> float:
    """RE_renorm(c) = 1 - p(P sin c, renormalizada) / p(P)."""
    return 1.0 - prob_conversion(quitar_renormalizando(P, canal)) / prob_conversion(P)


def re_null_tipo_a_tipo(matrices, pesos, canal: int) -> float:
    """RE_null calculado con la conversión de la mezcla real (cada tipo con su propia cadena)."""
    sin = sum(w * prob_conversion(quitar_a_null(P, canal)) for P, w in zip(matrices, pesos))
    return 1.0 - sin / prob_conversion_mezcla(matrices, pesos)


# --------------------------------------------------------------------------- intervención estructural

def _nucleo_vector(P: np.ndarray, nucleo) -> np.ndarray:
    """Convierte el núcleo de redirección en un vector de probabilidades sobre todos los estados."""
    n = P.shape[0]
    if np.isscalar(nucleo):
        r = np.zeros(n)
        r[int(nucleo)] = 1.0
        return r
    r = np.asarray(nucleo, dtype=float)
    if r.shape != (n,) or np.any(r < 0) or not np.isclose(r.sum(), 1.0):
        raise ValueError("El núcleo de redirección debe ser una distribución sobre los estados.")
    return r


def intervencion(P: np.ndarray, canal: int, rho: float, nucleo) -> np.ndarray:
    """do(c deja de existir): la masa que iba a c va con prob. rho según `nucleo` y con 1 - rho a NULL.

    `nucleo` es un índice de estado (p. ej. el canal directo) o una distribución sobre los estados.
    No debe poner masa en el propio canal eliminado.
    """
    if not 0.0 <= rho <= 1.0:
        raise ValueError("rho debe estar en [0, 1].")
    trans, _, null = indices(P)
    r = _nucleo_vector(P, nucleo)
    if r[canal] > 0:
        raise ValueError("El núcleo no puede redirigir al canal eliminado.")
    P = P.copy()
    for i in trans:
        m = P[i, canal]
        P[i, canal] = 0.0
        P[i] += rho * m * r
        P[i, null] += (1.0 - rho) * m
    return P


def theta(matrices, pesos, canal: int, rho: float, nucleo) -> float:
    """Verdad estructural θ_c(ρ, r) = 1 - Σ_k w_k p(P_k^{do(c),ρ,r}) / Σ_k w_k p(P_k)."""
    sin = sum(w * prob_conversion(intervencion(P, canal, rho, nucleo)) for P, w in zip(matrices, pesos))
    return 1.0 - sin / prob_conversion_mezcla(matrices, pesos)


# --------------------------------------------------------------------------- descomposición del sesgo

def descomposicion(matrices, pesos, canal: int, rho: float, nucleo) -> dict[str, float]:
    """RE_null(c; P̄) - θ_c(ρ) = [RE_null(c; P̄) - θ_c(0)] + [θ_c(0) - θ_c(ρ)].

    Es una identidad (suma telescópica); su contenido está en caracterizar cada término.
    """
    Pagr = cadena_agregada(matrices, pesos)
    re = re_null(Pagr, canal)
    t0 = theta(matrices, pesos, canal, 0.0, nucleo)
    tr = theta(matrices, pesos, canal, rho, nucleo)
    return {
        "re_null": re,
        "theta_0": t0,
        "theta_rho": tr,
        "sesgo_total": re - tr,
        "sesgo_heterogeneidad": re - t0,
        "sesgo_redireccion": t0 - tr,
    }
