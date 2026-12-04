"""λ identificado por el prefijo: juguete (P07) y rejilla prospeccion_peaje (P08). Exacto, sin muestras.

Uso: python -m simulacion.barrido_lambda
Escribe simulacion/resultados/lambda_*.json y lambda_resumen.json.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np

from simulacion import cadena as c
from simulacion import escenarios as e
from simulacion import redireccion as r
from simulacion.barrido_fase1a import a_json

SALIDA = Path(__file__).parent / "resultados"
A, B, D = e.A, e.B, e.D
TAU = .1   # umbral de ejemplo para ρ*


def juguete():
    alta = c.matriz({0: [0, .15, .75, .10, 0, 0], 1: [0, 0, .6, .1, .05, .25],
                     2: [0, 0, 0, 0, .7, .3], 3: [0, 0, 0, 0, .7, .3]}, n_canales=3)
    baja = c.matriz({0: [0, .6, .1, .1, 0, .2], 1: [0, 0, .25, .1, .05, .6],
                     2: [0, 0, 0, 0, .15, .85], 3: [0, 0, 0, 0, .05, .95]}, n_canales=3)
    return [alta, baja], [.3, .7]


def resumen_canal(tipos, pesos, canal, n):
    res = r.lambda_prefijo(tipos, pesos, canal, D, n)
    th0 = c.re_null_tipo_a_tipo(tipos, pesos, canal)
    out = {k: v for k, v in res.items() if k != "prefijos"}
    out["prefijos"] = [{**f, "prefijo": list(f["prefijo"])} for f in res["prefijos"]]
    out["theta_0"] = th0
    for nombre in ("verdadero", "ingenuo", "prefijo"):
        a = r.recuperado_con_rho1(res[f"lambda_{nombre}"], res["g_bar"], res["T"], res["p_bar"])
        out[f"a_{nombre}"] = a
        out[f"theta_1_{nombre}"] = th0 - a
        out[f"rho_umbral_{nombre}"] = r.rho_ruptura_umbral(th0, a, TAU)
    return out


def bloque_juguete():
    tipos, pesos = juguete()
    salida = {}
    for n in (1, 3):
        salida[f"n{n}"] = {nombre: resumen_canal(tipos, pesos, canal, n) for canal, nombre in [(B, "B"), (A, "A")]}
    j = salida["n3"]
    for nombre in ("verdadero", "ingenuo", "prefijo"):
        salida[f"rho_ranking_B_A_{nombre}"] = r.rho_ruptura_ranking(j["B"]["theta_0"], j["B"][f"a_{nombre}"],
                                                                    j["A"]["theta_0"], j["A"][f"a_{nombre}"])
    return salida


def bloque_rejilla():
    filas = []
    for params, tipos, pesos in e.rejilla_prospeccion_peaje():
        res = r.lambda_prefijo(tipos, pesos, B, D, n=4)
        filas.append({**params, **{k: v for k, v in res.items() if k != "prefijos"}})
    return filas


def evaluar_P07(j):
    b = j["n3"]["B"]
    partes = {"lambda_prefijo_en_[1,000;1,010]": 1.0 <= b["lambda_prefijo"] <= 1.010,
              "fraccion_recuperada_<_0,05": b["fraccion_recuperada"] < .05,
              "lambda_verdadero_2,135": abs(b["lambda_verdadero"] - 2.135239) < 1e-5}
    return {"lambda_verdadero": b["lambda_verdadero"], "lambda_prefijo": b["lambda_prefijo"],
            "fraccion_recuperada": b["fraccion_recuperada"], "partes": partes, "acierto": all(partes.values())}


def evaluar_P08(filas):
    fr = np.array([f["fraccion_recuperada"] for f in filas])
    p08 = [f["fraccion_recuperada"] for f in filas if f["peaje"] == .8]
    mejora = np.mean([abs(f["lambda_prefijo"] - f["lambda_verdadero"]) < abs(1 - f["lambda_verdadero"]) for f in filas])
    partes = {"peaje_0,8_fraccion_<_0,10_en_todos": bool(max(p08) < .10),
              "mediana_fraccion_<_0,5": bool(np.median(fr) < .5),
              "prefijo_mas_cerca_que_ingenuo_>=_80%": bool(mejora >= .8)}
    por_peaje = {str(p): {"mediana": float(np.median([f["fraccion_recuperada"] for f in filas if f["peaje"] == p])),
                          "min": float(min(f["fraccion_recuperada"] for f in filas if f["peaje"] == p)),
                          "max": float(max(f["fraccion_recuperada"] for f in filas if f["peaje"] == p))}
                 for p in e.REJILLA_PROSPECCION_PEAJE["peaje"]}
    return {"mediana_fraccion": float(np.median(fr)), "max_fraccion_peaje_0,8": float(max(p08)),
            "proporcion_prefijo_mas_cerca": float(mejora), "por_peaje": por_peaje,
            "partes": partes, "acierto": all(partes.values())}


def main():
    SALIDA.mkdir(exist_ok=True)
    meta = {"fecha": date.today().isoformat(), "tau": TAU, "nota": "exacto, sin muestras; destino D; prefijo = ventana de n estados"}
    j, filas = bloque_juguete(), bloque_rejilla()
    (SALIDA / "lambda_juguete.json").write_text(json.dumps(a_json({**meta, **j}), indent=1), encoding="utf-8")
    (SALIDA / "lambda_prospeccion_peaje.json").write_text(json.dumps(a_json({**meta, "filas": filas}), indent=1), encoding="utf-8")
    res = {**meta, "P07": evaluar_P07(j), "P08": evaluar_P08(filas),
           "juguete_rho": {k: j[k] for k in j if k.startswith("rho_")} | {
               f"{canal}_{campo}": j["n3"][canal][campo] for canal in ("B", "A")
               for campo in ("theta_0", "theta_1_verdadero", "theta_1_ingenuo", "theta_1_prefijo",
                             "rho_umbral_verdadero", "rho_umbral_ingenuo", "rho_umbral_prefijo",
                             "componente_prefijo", "componente_eleccion")}}
    (SALIDA / "lambda_resumen.json").write_text(json.dumps(a_json(res), indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(a_json(res), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
