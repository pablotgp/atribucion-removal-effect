"""Barrido de la fase 1a. Comprueba las predicciones P01, P02 y P03 (predicciones/).

Uso: python simulacion/barrido_fase1a.py
Escribe simulacion/resultados/fase1a_*.json (valores por escenario, semilla incluida) y fase1a_resumen.json.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np

from simulacion import cadena as c
from simulacion import escenarios as e

SEMILLA = 20261204
N_DENSOS = 300
N_TERMINALES = 300
RHOS = [.5, 1.0]
TOL = 1e-10
SALIDA = Path(__file__).parent / "resultados"


def medidas(tipos, pesos, canal, nucleo, rho):
    d = c.descomposicion(tipos, pesos, canal, rho, nucleo)
    d["re_null_tipo_a_tipo"] = c.re_null_tipo_a_tipo(tipos, pesos, canal)
    d["teorema1"] = c.sesgo_heterogeneidad_teorema1(tipos, pesos, canal)
    d["violan_C"] = c.estados_que_violan_C(tipos, pesos, canal)
    if len(tipos) == 2:
        k2 = c.sesgo_heterogeneidad_k2_terminales(tipos, pesos, canal)
        d["teorema2"], d["teorema2_valida"] = k2["sesgo"], k2["valida"]
    if c.es_terminal(tipos, nucleo):
        d["lema3"] = c.sesgo_redireccion_lema3(tipos, pesos, canal, rho, nucleo)
    return d


def familia_aleatoria(nombre, generador, rng, n, **kw):
    filas = []
    for s in range(n):
        tipos, pesos = generador(rng, **kw)
        m = tipos[0].shape[0] - 3
        nucleo = m  # último canal
        for canal in range(1, m + 1):
            if canal == nucleo:
                continue
            filas.append({"familia": nombre, "sorteo": s, "K": len(tipos), "canal": canal, "nucleo": nucleo,
                          **medidas(tipos, pesos, canal, nucleo, 1.0)})
    return filas


def familia_prospeccion_peaje():
    filas = []
    for params, tipos, pesos in e.rejilla_prospeccion_peaje():
        for rho in RHOS:
            fila = dict(params, rho=rho)
            for canal, nombre in [(e.A, "A"), (e.B, "B")]:
                for k, v in medidas(tipos, pesos, canal, e.D, rho).items():
                    fila[f"{k}_{nombre}"] = v
            # Para P03: Σ_k w_k [h_k(B) - h_k(A)] g_k(D)
            fila["indicador_P03"] = sum(w * (c.prob_llegar(P, e.B) - c.prob_llegar(P, e.A)) * c.prob_conversion(P, inicio=e.D)
                                        for P, w in zip(tipos, pesos))
            filas.append(fila)
    return filas


# --------------------------------------------------------------------------- evaluación de predicciones

def evaluar_P01(aleatorios, pp):
    ok = {}
    todas = aleatorios + [{**{k[:-2]: v for k, v in f.items() if k.endswith("_A")}} for f in pp] \
        + [{**{k[:-2]: v for k, v in f.items() if k.endswith("_B")}} for f in pp]
    ok["a_lema2"] = all(abs(f["theta_0"] - f["re_null_tipo_a_tipo"]) < TOL for f in todas)
    ok["b_teorema1"] = all(abs(f["sesgo_heterogeneidad"] - f["teorema1"]) < TOL for f in todas)
    term = [f for f in aleatorios if f["familia"] == "terminales"]
    ok["c_teorema2_valida_y_exacta"] = all(f["teorema2_valida"] and abs(f["teorema2"] - f["sesgo_heterogeneidad"]) < TOL for f in term)
    ok["c_canal_terminal_sesgo_0"] = all(abs(f["sesgo_heterogeneidad"]) < TOL for f in term if f["canal"] != 1)
    ok["d_corolario1"] = all(abs(f["sesgo_heterogeneidad"]) < TOL for f in todas if not f["violan_C"])
    ok["e_lema3"] = all(abs(f["lema3"] - f["sesgo_redireccion"]) < TOL for f in todas if "lema3" in f)
    ok["f_HB_cero_sin_retorno"] = all(abs(f["sesgo_heterogeneidad_B"]) < TOL for f in pp if f["retorno"] == 0)
    signo_HB = []
    for f in pp:
        if f["retorno"] > 0:
            esperado = np.sign((1 - f["peaje"]) / f["peaje"] - .64)
            signo_HB.append(np.sign(f["sesgo_heterogeneidad_B"]) == esperado)
    ok["g_signo_HB_con_retorno"] = all(signo_HB)
    ok["h_HA_positivo_sin_retorno"] = all(f["sesgo_heterogeneidad_A"] > 0 for f in pp if f["retorno"] == 0)
    return {"partes": {k: bool(v) for k, v in ok.items()}, "acierto": bool(all(ok.values()))}


def evaluar_P02(pp):
    escenarios = [f for f in pp if f["rho"] == RHOS[0]]  # H no depende de rho
    i = [f["sesgo_heterogeneidad_A"] > 0 and f["sesgo_heterogeneidad_A"] > f["sesgo_heterogeneidad_B"] for f in escenarios]
    ii = [f["sesgo_redireccion_B"] > f["sesgo_redireccion_A"] for f in pp]
    fallos_i = [{k: f[k] for k in e.REJILLA_PROSPECCION_PEAJE} for f, x in zip(escenarios, i) if not x]
    fallos_ii = [{**{k: f[k] for k in e.REJILLA_PROSPECCION_PEAJE}, "rho": f["rho"]} for f, x in zip(pp, ii) if not x]
    return {"parte_i": f"{sum(i)}/{len(i)}", "parte_ii": f"{sum(ii)}/{len(ii)}",
            "acierto": bool(all(i) and all(ii)), "fallos_i": fallos_i, "fallos_ii": fallos_ii}


def evaluar_P03(pp):
    predicho = [not (f["peaje"] == .2 and f["w_alta"] <= .3) for f in pp]
    observado = [f["sesgo_redireccion_B"] > f["sesgo_redireccion_A"] for f in pp]
    signo = [(f["indicador_P03"] > 0) == o for f, o in zip(pp, observado)]
    return {"coinciden_region": f"{sum(p == o for p, o in zip(predicho, observado))}/{len(pp)}",
            "fallos_observados": sum(not o for o in observado),
            "signo_indicador_coincide": f"{sum(signo)}/{len(pp)}",
            "acierto": bool(all(p == o for p, o in zip(predicho, observado)) and all(signo))}


def a_json(x):
    if isinstance(x, dict):
        return {str(k): a_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [a_json(v) for v in x]
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return x.item()
    return x


def main():
    rng = np.random.default_rng(SEMILLA)
    aleatorios = familia_aleatoria("densos_K2", e.aleatorio_denso, rng, N_DENSOS // 2, K=2, n_canales=4) \
        + familia_aleatoria("densos_K3", e.aleatorio_denso, rng, N_DENSOS // 2, K=3, n_canales=4) \
        + familia_aleatoria("terminales", e.aleatorio_terminales, rng, N_TERMINALES, n_canales=4)
    pp = familia_prospeccion_peaje()
    SALIDA.mkdir(exist_ok=True)
    meta = {"semilla": SEMILLA, "fecha": date.today().isoformat(), "tolerancia": TOL}
    (SALIDA / "fase1a_aleatorios.json").write_text(json.dumps(a_json({**meta, "filas": aleatorios}), indent=1), encoding="utf-8")
    (SALIDA / "fase1a_prospeccion_peaje.json").write_text(json.dumps(a_json({**meta, "filas": pp}), indent=1), encoding="utf-8")
    resumen = {**meta, "P01": evaluar_P01(aleatorios, pp), "P02": evaluar_P02(pp), "P03": evaluar_P03(pp)}
    (SALIDA / "fase1a_resumen.json").write_text(json.dumps(a_json(resumen), indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(a_json({k: (v if k != "P02" else {kk: vv for kk, vv in v.items() if not kk.startswith("fallos")})
                             for k, v in resumen.items()}), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
