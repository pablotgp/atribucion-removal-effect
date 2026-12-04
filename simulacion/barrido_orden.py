"""Barrido de orden superior (Fase 1c adelantada) y roles en grafos densos. Predicciones P04, P05 y P06.

Uso: python -m simulacion.barrido_orden
Escribe simulacion/resultados/orden_*.json y orden_resumen.json. Todo exacto (límite del EMV), sin muestras.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np

from simulacion import cadena as c
from simulacion import escenarios as e
from simulacion.barrido_fase1a import a_json

SEMILLA_P04 = 20261205   # aleatorio_terminales
SEMILLA_P05 = 20261206   # densos K = 2 y K = 3
SEMILLA_P06 = 20261207   # densos K = 2 para roles
ORDENES = [1, 2, 3]
TOL = 1e-10
UMBRAL_H1 = 1e-3
SALIDA = Path(__file__).parent / "resultados"


def sesgos_por_orden(tipos, pesos, canal):
    pbar = c.prob_conversion_mezcla(tipos, pesos)
    fila = {}
    for n in ORDENES:
        _, Pn = c.cadena_orden_n(tipos, pesos, n)
        fila[f"H{n}"] = c.sesgo_heterogeneidad_orden_n(tipos, pesos, canal, n)
        fila[f"error_conversion_{n}"] = abs(c.prob_conversion(Pn) - pbar)
    return fila


def bloque_P04():
    filas = []
    for params, tipos, pesos in e.rejilla_prospeccion_peaje():
        for canal, nombre in [(e.A, "A"), (e.B, "B")]:
            filas.append({"familia": "prospeccion_peaje", **params, "canal": nombre, **sesgos_por_orden(tipos, pesos, canal)})
    rng = np.random.default_rng(SEMILLA_P04)
    for s in range(300):
        tipos, pesos = e.aleatorio_terminales(rng, n_canales=4)
        for canal in range(1, 5):
            filas.append({"familia": "terminales", "sorteo": s, "canal": canal, **sesgos_por_orden(tipos, pesos, canal)})
    return filas


def evaluar_P04(filas):
    ok = {}
    ok["a_conversion_exacta"] = all(f[f"error_conversion_{n}"] < TOL for f in filas for n in ORDENES)
    pp = [f for f in filas if f["familia"] == "prospeccion_peaje"]
    ok["b_A_sin_retorno_cero_desde_orden_2"] = all(abs(f["H2"]) < TOL and abs(f["H3"]) < TOL for f in pp if f["canal"] == "A" and f["retorno"] == 0)
    ok["c_A_con_retorno_cero_en_orden_3"] = all(abs(f["H3"]) < TOL for f in pp if f["canal"] == "A" and f["retorno"] > 0)
    ok["d_A_con_retorno_residuo_en_orden_2"] = all(abs(f["H2"]) > 1e-8 for f in pp if f["canal"] == "A" and f["retorno"] > 0)
    ok["e_B_cero_desde_orden_2"] = all(abs(f["H2"]) < TOL and abs(f["H3"]) < TOL for f in pp if f["canal"] == "B")
    t = [f for f in filas if f["familia"] == "terminales"]
    ok["f_terminales_canal1_cero_desde_orden_2"] = all(abs(f["H2"]) < TOL and abs(f["H3"]) < TOL for f in t if f["canal"] == 1)
    ok["g_terminales_otros_cero_siempre"] = all(abs(f[f"H{n}"]) < TOL for f in t if f["canal"] != 1 for n in ORDENES)
    return {"partes": ok, "acierto": all(ok.values())}


def bloque_P05():
    rng = np.random.default_rng(SEMILLA_P05)
    filas = []
    for K in (2, 3):
        for s in range(150):
            tipos, pesos = e.aleatorio_denso(rng, K=K, n_canales=4)
            for canal in range(1, 5):
                filas.append({"familia": f"densos_K{K}", "sorteo": s, "canal": canal, **sesgos_por_orden(tipos, pesos, canal)})
    return filas


def evaluar_P05(filas):
    sel = [f for f in filas if abs(f["H1"]) >= UMBRAL_H1]
    r2 = np.array([abs(f["H2"]) / abs(f["H1"]) for f in sel])
    r3 = np.array([abs(f["H3"]) / abs(f["H1"]) for f in sel])
    mono = np.mean([abs(f["H3"]) <= abs(f["H2"]) <= abs(f["H1"]) for f in sel])
    m2, m3 = float(np.median(r2)), float(np.median(r3))
    partes = {"mediana_r2_en_[0,3;0,8]": .3 <= m2 <= .8, "mediana_r3_en_[0,1;0,55]": .1 <= m3 <= .55,
              "monotonia_>=_85%": mono >= .85, "orden3_no_elimina_casi_todo_(mediana_r3_>=_0,1)": m3 >= .1}
    return {"n_filas": len(filas), "n_con_H1_>=_umbral": len(sel), "mediana_r2": m2, "mediana_r3": m3,
            "cuartiles_r2": np.percentile(r2, [25, 50, 75]).tolist(), "cuartiles_r3": np.percentile(r3, [25, 50, 75]).tolist(),
            "proporcion_monotona": float(mono), "partes": partes, "acierto": all(partes.values())}


def bloque_P06():
    rng = np.random.default_rng(SEMILLA_P06)
    filas = []
    for s in range(500):
        tipos, pesos = e.aleatorio_denso(rng, K=2, n_canales=4)
        prosp, peaje, alta, comp = e.roles_prospeccion_peaje(tipos, pesos)
        ps = [c.prob_conversion(P) for P in tipos]
        Pagr = c.cadena_agregada(tipos, pesos)
        H = {ch: c.re_null(Pagr, ch) - c.re_null_tipo_a_tipo(tipos, pesos, ch) for ch in range(1, 5)}
        filas.append({"sorteo": s, "prospeccion": prosp, "peaje": peaje, "alta": alta, "composicion": comp,
                      "diferencia_conversion": abs(ps[0] - ps[1]), "H": H,
                      "H_prospeccion": H[prosp], "H_peaje": H[peaje]})
    return filas


def evaluar_P06(filas):
    i = np.mean([f["H_prospeccion"] > 0 for f in filas])
    ii = np.mean([f["H_prospeccion"] > f["H_peaje"] for f in filas])
    dif = np.array([f["diferencia_conversion"] for f in filas])
    cortes = np.percentile(dif, [100 / 3, 200 / 3])
    terciles = {}
    for nombre, mask in [("baja", dif <= cortes[0]), ("media", (dif > cortes[0]) & (dif <= cortes[1])), ("alta", dif > cortes[1])]:
        sub = [f for f, m in zip(filas, mask) if m]
        terciles[nombre] = {"n": len(sub), "i": float(np.mean([f["H_prospeccion"] > 0 for f in sub])),
                            "ii": float(np.mean([f["H_prospeccion"] > f["H_peaje"] for f in sub]))}
    partes = {"i_>=_70%": i >= .7, "ii_>=_75%": ii >= .75}
    return {"proporcion_i": float(i), "proporcion_ii": float(ii), "por_tercil_de_diferencia_de_conversion": terciles,
            "partes": partes, "acierto": all(partes.values())}


def main():
    SALIDA.mkdir(exist_ok=True)
    meta = {"fecha": date.today().isoformat(), "semillas": {"P04": SEMILLA_P04, "P05": SEMILLA_P05, "P06": SEMILLA_P06},
            "tolerancia": TOL, "umbral_H1": UMBRAL_H1}
    f4, f5, f6 = bloque_P04(), bloque_P05(), bloque_P06()
    for nombre, filas in [("orden_P04", f4), ("orden_P05", f5), ("roles_P06", f6)]:
        (SALIDA / f"{nombre}.json").write_text(json.dumps(a_json({**meta, "filas": filas}), indent=1), encoding="utf-8")
    resumen = {**meta, "P04": evaluar_P04(f4), "P05": evaluar_P05(f5), "P06": evaluar_P06(f6)}
    (SALIDA / "orden_resumen.json").write_text(json.dumps(a_json(resumen), indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(a_json(resumen), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
