"""Generadores de DGP (tipos latentes y matrices de transición) para la fase 1.

Convención de estados de simulacion/cadena.py: START = 0, canales 1..m, CONV = m + 1, NULL = m + 2.
"""
from __future__ import annotations

import itertools

import numpy as np

from simulacion.cadena import matriz

A, B, D = 1, 2, 3  # en prospeccion_peaje: prospección, peaje (búsqueda de marca), directo


# --------------------------------------------------------------------------- familia prospección / peaje

def prospeccion_peaje(w_alta: float, peaje: float, retorno: float, efecto_prospeccion: float):
    """Dos tipos (intención alta y baja) y canales A (prospección), B (peaje) y D (directo).

    - peaje: fracción de las llegadas de intención alta que no pasan por A y entran por B en vez de por D.
    - retorno: probabilidad de pasar de B a D (si es 0, B es un canal final).
    - efecto_prospeccion: P(A -> CONV) para intención baja (A es causal para ese tipo).
    B no tiene efecto causal en intención alta: convierte 0,7 desde B (directa o vía D) y desde D.
    """
    if not (0 <= peaje <= 1 and 0 <= retorno <= 1 and 0 <= efecto_prospeccion <= .65):
        raise ValueError("Parámetros fuera de rango.")
    g = retorno
    alta = matriz({
        0: [0, .15, .85 * peaje, .85 * (1 - peaje), 0, 0],
        1: [0, 0, .7 * peaje, .7 * (1 - peaje), .05, .25],
        2: [0, 0, 0, g, .7 * (1 - g), .3 * (1 - g)],
        3: [0, 0, 0, 0, .7, .3],
    }, n_canales=3)
    baja = matriz({
        0: [0, .6, .1, .1, 0, .2],
        1: [0, 0, .25, .1, efecto_prospeccion, .65 - efecto_prospeccion],
        2: [0, 0, 0, g, .15 * (1 - g), .85 * (1 - g)],
        3: [0, 0, 0, 0, .05, .95],
    }, n_canales=3)
    return [alta, baja], [w_alta, 1 - w_alta]


REJILLA_PROSPECCION_PEAJE = {
    "w_alta": [.1, .3, .5, .7, .9],
    "peaje": [.2, .5, .8],
    "retorno": [0, .2, .4],
    "efecto_prospeccion": [.05, .15, .3],
}


def rejilla_prospeccion_peaje():
    """Itera sobre la rejilla: devuelve (parámetros, tipos, pesos)."""
    claves = list(REJILLA_PROSPECCION_PEAJE)
    for valores in itertools.product(*REJILLA_PROSPECCION_PEAJE.values()):
        params = dict(zip(claves, valores))
        tipos, pesos = prospeccion_peaje(**params)
        yield params, tipos, pesos


# --------------------------------------------------------------------------- familias aleatorias

def aleatorio_denso(rng: np.random.Generator, K: int, n_canales: int):
    """K tipos con filas Dirichlet(1): cualquier canal puede ir a cualquier otro (ciclos incluidos, sin autobucles)."""
    n = n_canales + 3
    conv, null = n - 2, n - 1
    tipos = []
    for _ in range(K):
        filas = {}
        destinos0 = list(range(1, n_canales + 1)) + [null]
        fila = np.zeros(n)
        fila[destinos0] = rng.dirichlet(np.ones(len(destinos0)))
        filas[0] = fila
        for i in range(1, n_canales + 1):
            destinos = [j for j in range(1, n_canales + 1) if j != i] + [conv, null]
            fila = np.zeros(n)
            fila[destinos] = rng.dirichlet(np.ones(len(destinos)))
            filas[i] = fila
        tipos.append(matriz(filas, n_canales))
    pesos = rng.dirichlet(np.ones(K))
    return tipos, list(pesos)


def aleatorio_terminales(rng: np.random.Generator, n_canales: int):
    """K = 2. El canal 1 va a los demás canales o a absorción; los canales 2..m van directamente a absorción."""
    n = n_canales + 3
    conv, null = n - 2, n - 1
    tipos = []
    for _ in range(2):
        filas = {}
        destinos0 = list(range(1, n_canales + 1)) + [null]
        fila = np.zeros(n)
        fila[destinos0] = rng.dirichlet(np.ones(len(destinos0)))
        filas[0] = fila
        destinos1 = list(range(2, n_canales + 1)) + [conv, null]
        fila = np.zeros(n)
        fila[destinos1] = rng.dirichlet(np.ones(len(destinos1)))
        filas[1] = fila
        for i in range(2, n_canales + 1):
            fila = np.zeros(n)
            fila[[conv, null]] = rng.dirichlet(np.ones(2))
            filas[i] = fila
        tipos.append(matriz(filas, n_canales))
    pesos = rng.dirichlet(np.ones(2))
    return tipos, list(pesos)


# --------------------------------------------------------------------------- roles en grafos aleatorios (P06)

def roles_prospeccion_peaje(tipos, pesos):
    """Define 'prospección' y 'peaje' en un DGP con K = 2 a partir de los primitivos, sin mirar ningún sesgo.

    - Tipo de intención alta: el de mayor p(P_k).
    - Composición de un canal: π_alta(c) = w_alta v_alta(c) / Σ_k w_k v_k(c), la fracción de sus visitas que son de
      intención alta.
    - Prospección: el canal con menor π_alta (sus visitantes son sobre todo de intención baja).
    - Peaje: el canal con mayor π_alta (sus visitantes son sobre todo de intención alta).
    Devuelve (prospeccion, peaje, alta, composiciones).
    """
    from simulacion.cadena import prob_conversion, visitas_esperadas
    if len(tipos) != 2:
        raise ValueError("Los roles se definen para K = 2.")
    alta = int(np.argmax([prob_conversion(P) for P in tipos]))
    m = tipos[0].shape[0] - 3
    v = [visitas_esperadas(P) for P in tipos]
    comp = {ch: pesos[alta] * v[alta][ch] / sum(pesos[k] * v[k][ch] for k in range(2)) for ch in range(1, m + 1)}
    return min(comp, key=comp.get), max(comp, key=comp.get), alta, comp
