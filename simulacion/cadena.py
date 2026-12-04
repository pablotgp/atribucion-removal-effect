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


# --------------------------------------------------------------------------- teoría (teoria/heterogeneidad.md)

def cadena_agregada_sin(matrices, pesos, canal: int) -> np.ndarray:
    """P̃: cadena agregada del mundo sin c, ponderada por las visitas previas a la primera visita a c (Teorema 1)."""
    return cadena_agregada([quitar_a_null(P, canal) for P in matrices], pesos)


def sesgo_heterogeneidad_teorema1(matrices, pesos, canal: int) -> float:
    """[p(P̃) - p(P̄^{(c)})] / p̄ (Teorema 1)."""
    Pagr = cadena_agregada(matrices, pesos)
    Ptil = cadena_agregada_sin(matrices, pesos, canal)
    return (prob_conversion(Ptil) - prob_conversion(quitar_a_null(Pagr, canal))) / prob_conversion_mezcla(matrices, pesos)


def es_terminal(matrices, estado: int) -> bool:
    """True si el estado va directamente a absorción en todos los tipos."""
    trans, _, _ = indices(matrices[0])
    return all(np.allclose(P[estado, trans], 0.0) for P in matrices)


def estados_que_violan_C(matrices, pesos, canal: int, tol: float = 1e-12) -> list[int]:
    """Estados i ≠ c con U(i) > 0 donde P̃(i,·) ≠ P̄(i,·) (falla la condición (C) del Corolario 1)."""
    trans, _, _ = indices(matrices[0])
    Pagr = cadena_agregada(matrices, pesos)
    Ptil = cadena_agregada_sin(matrices, pesos, canal)
    U = sum(w * visitas_esperadas(quitar_a_null(P, canal)) for P, w in zip(matrices, pesos))
    return [i for i in trans if i != canal and U[i] > tol and not np.allclose(Pagr[i], Ptil[i], atol=tol)]


def sesgo_heterogeneidad_k2_terminales(matrices, pesos, canal: int) -> dict:
    """Fórmula exacta del Teorema 2 (K = 2).

    Devuelve {'sesgo', 'terminos' (por estado j), 'valida'}; 'valida' es True si todos los estados que violan (C)
    van directamente a absorción (hipótesis (H)). Si no es válida, el número no tiene por qué ser el sesgo.
    """
    if len(matrices) != 2:
        raise ValueError("La fórmula cerrada es para K = 2.")
    trans, conv, _ = indices(matrices[0])
    v = [visitas_esperadas(P) for P in matrices]
    u = [visitas_esperadas(quitar_a_null(P, canal)) for P in matrices]
    pbar = prob_conversion_mezcla(matrices, pesos)
    terminos = {}
    for j in trans:
        if j == canal or j == START or not es_terminal(matrices, j):
            continue
        x = [pesos[k] * u[k][j] for k in range(2)]
        y = [pesos[k] * (v[k][j] - u[k][j]) for k in range(2)]
        V = sum(x) + sum(y)
        if V <= 0:
            continue
        b = [matrices[k][j, conv] for k in range(2)]
        terminos[j] = (b[0] - b[1]) * (x[0] * y[1] - x[1] * y[0]) / V / pbar
    violan = estados_que_violan_C(matrices, pesos, canal)
    valida = all(es_terminal(matrices, i) for i in violan)
    return {"sesgo": float(sum(terminos.values())), "terminos": terminos, "valida": valida}


def prob_llegar(P: np.ndarray, canal: int) -> float:
    """h(c): probabilidad de visitar alguna vez el canal desde START (= visitas esperadas a c en P^{(c)})."""
    return float(visitas_esperadas(quitar_a_null(P, canal))[canal])


def sesgo_redireccion_lema3(matrices, pesos, canal: int, rho: float, destino: int) -> float:
    """ρ Σ_k w_k h_k(c) g_k(r) / p̄ (Lema 3). Solo es el sesgo si desde `destino` no se puede llegar a `canal`."""
    total = sum(w * prob_llegar(P, canal) * prob_conversion(P, inicio=destino) for P, w in zip(matrices, pesos))
    return rho * total / prob_conversion_mezcla(matrices, pesos)


# --------------------------------------------------------------------------- orden superior (teoria/orden_superior.md)

def levantar(matrices, n: int):
    """Cadenas levantadas a ventanas de los n últimos estados.

    Devuelve (ventanas, [L_k]). Las ventanas son tuplas de estados; la 0 es (START,). Los dos últimos estados de cada
    L_k son CONV y NULL, así que L_k sigue la convención del módulo y sirve con cadena_agregada, prob_conversion, etc.
    Solo se incluyen ventanas alcanzables con alguno de los tipos.
    """
    if n < 1:
        raise ValueError("El orden debe ser >= 1.")
    trans, conv, null = indices(matrices[0])
    soporte = sum(matrices) > 0
    ventanas, pos, cola = [(START,)], {(START,): 0}, [(START,)]
    while cola:
        h = cola.pop()
        for s in trans:
            if soporte[h[-1], s]:
                g = (h + (s,))[-n:]
                if g not in pos:
                    pos[g] = len(ventanas)
                    ventanas.append(g)
                    cola.append(g)
    T = len(ventanas)
    levantadas = []
    for P in matrices:
        L = np.zeros((T + 2, T + 2))
        for h, i in pos.items():
            for s in trans:
                if P[h[-1], s] > 0:
                    L[i, pos[(h + (s,))[-n:]]] += P[h[-1], s]
            L[i, T] = P[h[-1], conv]
            L[i, T + 1] = P[h[-1], null]
        L[T, T] = L[T + 1, T + 1] = 1.0
        levantadas.append(L)
    return ventanas, levantadas


def cadena_orden_n(matrices, pesos, n: int):
    """P̄^{(n)}: límite del EMV de orden n con los recorridos mezclados. Devuelve (ventanas, P̄^{(n)})."""
    ventanas, levantadas = levantar(matrices, n)
    return ventanas, cadena_agregada(levantadas, pesos)


def quitar_a_null_orden_n(Pn: np.ndarray, ventanas, canal: int) -> np.ndarray:
    """RE_null en la cadena de ventanas: toda ventana que termina en el canal va a NULL."""
    _, _, null = indices(Pn)
    Pn = Pn.copy()
    for i, h in enumerate(ventanas):
        if h[-1] == canal:
            Pn[i] = 0.0
            Pn[i, null] = 1.0
    return Pn


def re_null_orden_n(matrices, pesos, canal: int, n: int) -> float:
    ventanas, Pn = cadena_orden_n(matrices, pesos, n)
    return 1.0 - prob_conversion(quitar_a_null_orden_n(Pn, ventanas, canal)) / prob_conversion(Pn)


def sesgo_heterogeneidad_orden_n(matrices, pesos, canal: int, n: int) -> float:
    """RE_null^{(n)}(c) - θ_c(0)."""
    return re_null_orden_n(matrices, pesos, canal, n) - re_null_tipo_a_tipo(matrices, pesos, canal)
