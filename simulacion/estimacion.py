"""Cantidades a partir de recorridos observados (lista de (canales, convierte, número de visitantes)).

Teorema 3 (fracción de conversiones que pasan por c), RE_null de orden n estimado por máxima verosimilitud,
tasa media del destino ḡ(r) y lo que recupera la redirección (Lema 3').
"""
from __future__ import annotations

import numpy as np

from simulacion import cadena as c

START = "START"


def resumen_basico(recorridos):
    N = sum(k for _, _, k in recorridos)
    conv = sum(k for _, y, k in recorridos if y)
    canales = sorted({ch for r, _, _ in recorridos for ch in r})
    toca = {ch: sum(k for r, _, k in recorridos if ch in r) for ch in canales}
    toca_conv = {ch: sum(k for r, y, k in recorridos if y and ch in r) for ch in canales}
    return {"N": N, "conversiones": conv, "p_bar": conv / N, "canales": canales,
            "T": {ch: toca[ch] / N for ch in canales},
            "recorridos_conv_con_c": toca_conv,
            "theta0": {ch: toca_conv[ch] / conv for ch in canales}}


def g_bar(recorridos, destino):
    """De todas las entradas observadas en `destino`, fracción tras la que el recorrido acaba convirtiendo."""
    entradas = sum(k * r.count(destino) for r, _, k in recorridos)
    return sum(k * r.count(destino) for r, y, k in recorridos if y) / entradas


def colapsar(recorrido):
    """Sesiones consecutivas del mismo canal cuentan como una sola entrada: (A, A, B, A) -> (A, B, A)."""
    return tuple(ch for i, ch in enumerate(recorrido) if i == 0 or ch != recorrido[i - 1])


def g_bar_colapsado(recorridos, destino):
    """Como g_bar, pero con las rachas de sesiones seguidas en el destino contadas como una sola entrada."""
    return g_bar([(colapsar(r), y, k) for r, y, k in recorridos], destino)


def cadena_orden_n(recorridos, n: int):
    """EMV de orden n: ventanas de los n últimos estados (empezando por START). Devuelve (ventanas, P)."""
    ventanas, pos = [(START,)], {(START,): 0}
    cuentas = {}
    for r, y, k in recorridos:
        h = (START,)
        for ch in r:
            g = (h + (ch,))[-n:]
            if g not in pos:
                pos[g] = len(ventanas)
                ventanas.append(g)
            cuentas[(h, g)] = cuentas.get((h, g), 0) + k
            h = g
        fin = "CONV" if y else "NULL"
        cuentas[(h, fin)] = cuentas.get((h, fin), 0) + k
    T = len(ventanas)
    P = np.zeros((T + 2, T + 2))
    for (h, g), k in cuentas.items():
        j = T if g == "CONV" else T + 1 if g == "NULL" else pos[g]
        P[pos[h], j] += k
    for i in range(T):
        P[i] = P[i] / P[i].sum() if P[i].sum() > 0 else np.eye(T + 2)[T + 1]
    P[T, T] = P[T + 1, T + 1] = 1.0
    return ventanas, P


def re_null_orden_n(recorridos, n: int) -> dict:
    """RE_null(c) = 1 - p(sin c)/p de la cadena de orden n estimada, para cada canal."""
    ventanas, P = cadena_orden_n(recorridos, n)
    p = c.prob_conversion(P)
    canales = sorted({h[-1] for h in ventanas if h[-1] != START})
    return {"p": p, "re": {ch: 1 - c.prob_conversion(c.quitar_a_null_orden_n(P, ventanas, ch)) / p for ch in canales}}


def destino_por_defecto(canal: str) -> str:
    return "Organic Search" if canal == "Direct" else "Direct"


def tabla_ruptura(recorridos, canales, lambdas=(1.0, 2.0)) -> dict:
    """θ_c(0), a_c(λ) y ρ* de cada par (fracción y λ comunes)."""
    from simulacion.redireccion import rho_ruptura_ranking
    b = resumen_basico(recorridos)
    gb = {ch: g_bar(recorridos, destino_por_defecto(ch)) for ch in canales}
    out = {"canales": {}, "pares": []}
    for ch in canales:
        out["canales"][ch] = {"theta0": b["theta0"][ch], "T": b["T"][ch], "destino": destino_por_defecto(ch),
                              "g_bar_destino": gb[ch],
                              **{f"a_lambda{l:g}": l * gb[ch] * b["T"][ch] / b["p_bar"] for l in lambdas}}
    orden = sorted(canales, key=lambda x: -b["theta0"][x])
    for i, ci in enumerate(orden):
        for cj in orden[i + 1:]:
            fila = {"lider": ci, "segundo": cj, "delta_theta0": b["theta0"][ci] - b["theta0"][cj]}
            for l in lambdas:
                fila[f"rho_lambda{l:g}"] = rho_ruptura_ranking(
                    b["theta0"][ci], out["canales"][ci][f"a_lambda{l:g}"], b["theta0"][cj], out["canales"][cj][f"a_lambda{l:g}"])
            out["pares"].append(fila)
    return out
