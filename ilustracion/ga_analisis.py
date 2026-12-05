"""Análisis de la ilustración GA (ilustracion/recorridos_ga.md) y evaluación de P09.

  python -m ilustracion.ga_analisis [ruta_csv_recorridos]
Lee datos/ga_recorridos.csv (y datos/ga_diagnostico.csv si existe); escribe ilustracion/resultados_ga.json y
ilustracion/figura_ranking_rho.png.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

from simulacion import estimacion as est
from simulacion.barrido_fase1a import a_json

RAIZ = Path(__file__).resolve().parents[1]
MIN_CONV = 30
FRAGIL = .5
# Color fijo por canal (paleta de referencia, orden fijo; nunca por posición en el ranking)
COLORES = {"Organic Search": "#2a78d6", "Direct": "#eb6834", "Referral": "#1baf7a", "Paid Search": "#eda100",
           "Social": "#e87ba4", "Display": "#008300", "Affiliates": "#6250d6", "(Other)": "#e34948"}


def leer(ruta: Path):
    with ruta.open(encoding="utf-8") as f:
        return [(tuple(r["recorrido"].split(">")), r["convierte"].strip().lower() == "true", int(r["visitantes"]))
                for r in csv.DictReader(f)]


def analizar(recorridos) -> dict:
    b = est.resumen_basico(recorridos)
    canales = [ch for ch in b["canales"] if b["recorridos_conv_con_c"][ch] >= MIN_CONV]
    re = {n: est.re_null_orden_n(recorridos, n) for n in (1, 2, 3)}
    rup = est.tabla_ruptura(recorridos, canales)
    long_max = max(len(r) for r, _, _ in recorridos)
    return {"N": b["N"], "conversiones": b["conversiones"], "p_bar": b["p_bar"], "longitud_maxima": long_max,
            "canales_incluidos": canales, "theta0": b["theta0"], "T": b["T"],
            "recorridos_conv_con_c": b["recorridos_conv_con_c"],
            "re_null": {f"orden{n}": re[n]["re"] for n in re}, "ruptura": rup}


def evaluar_P09(r) -> dict:
    ch = r["canales_incluidos"]
    th = {c: r["theta0"][c] for c in ch}
    top = max(th, key=th.get)
    err = {n: float(np.mean([abs(r["re_null"][f"orden{n}"][c] - th[c]) for c in ch])) for n in (1, 2, 3)}
    pares = r["ruptura"]["pares"]
    frag1 = [p for p in pares if p["rho_lambda1"] < FRAGIL]
    frag2 = [p for p in pares if p["rho_lambda2"] < FRAGIL]
    a1 = {c: r["ruptura"]["canales"][c]["a_lambda1"] for c in ch}
    partes = {
        "a_referral_primero": top == "Referral",
        "b_error_decrece_1_2_3": err[1] > err[2] > err[3],
        "c_al_menos_3_fragiles_lambda1": len(frag1) >= 3,
        "c_lider_fragil_con_a_mayor_que_theta0": all(a1[p["lider"]] > th[p["lider"]] for p in frag1),
        "d_primero_robusto_lambda2": not any(p["lider"] == top for p in frag2),
    }
    return {"primero": top, "error_medio_re_vs_theta0": err, "n_pares": len(pares),
            "fragiles_lambda1": [(p["lider"], p["segundo"], p["rho_lambda1"]) for p in frag1],
            "fragiles_lambda2": [(p["lider"], p["segundo"], p["rho_lambda2"]) for p in frag2],
            "partes": partes, "acierto": all(partes.values())}


def rho_perdida_puesto(r, lam) -> dict:
    """Para cada canal, el menor ρ* entre los pares en que es el líder: a partir de ahí lo adelanta uno peor situado."""
    out = {}
    for p in r["ruptura"]["pares"]:
        out[p["lider"]] = min(out.get(p["lider"], float("inf")), p[f"rho_lambda{lam}"])
    return out


def figura(r, ruta: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ch = sorted(r["canales_incluidos"], key=lambda c: r["theta0"][c])   # el primero arriba
    y = np.arange(len(ch))
    tinta, tinta2, fondo = "#0b0b0b", "#52514e", "#fcfcfb"
    fig, (e1, e2) = plt.subplots(1, 2, figsize=(11, .55 * len(ch) + 2.2), sharey=True, facecolor=fondo,
                                 gridspec_kw={"width_ratios": [1, 1.25]})
    for e in (e1, e2):
        e.set_facecolor(fondo)
        for lado in ("top", "right"):
            e.spines[lado].set_visible(False)
        e.tick_params(colors=tinta2, labelsize=9)
    th = [r["theta0"][c] for c in ch]
    e1.barh(y, th, height=.62, color="#2a78d6")
    for yi, v in zip(y, th):
        e1.text(v + .01, yi, f"{100 * v:.1f} %".replace(".", ","), va="center", fontsize=9, color=tinta)
    e1.set_yticks(y, ch, fontsize=10, color=tinta)
    e1.set_xlim(0, max(th) * 1.25)
    e1.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f} %"))
    e1.set_xlabel("Fracción de conversiones cuyo recorrido pasa por el canal", fontsize=9, color=tinta2)
    e1.set_title("Si el canal desaparece y nadie se redirige (ρ = 0)", fontsize=10, color=tinta, loc="left")
    tope = 1.1
    for lam, color, desp in ((1, "#eb6834", .14), (2, "#1baf7a", -.14)):
        rp = rho_perdida_puesto(r, lam)
        for yi, c in zip(y, ch):
            if c not in rp:
                continue
            v = rp[c]
            x = min(v, tope)
            e2.plot([x], [yi + desp], "o", ms=8, color=color, mec=fondo, mew=2, zorder=3)
            txt = "nunca" if v > 1 else f"{v:.2f}".replace(".", ",")
            e2.text(x + .025, yi + desp, txt, va="center", fontsize=8, color=tinta)
        e2.plot([], [], "o", ms=8, color=color, label=f"λ = {lam}: {'convierten como' if lam == 1 else 'el doble que'} la media del destino")
    ultimo = ch[0]
    e2.text(.02, 0, "último: no puede perder puesto", va="center", fontsize=8, color=tinta2)
    e2.axvline(FRAGIL, color="#a3a29d", lw=.8, ls="--")
    # Etiqueta a la altura de la fila superior, separada del título del panel (allí no hay puntos cerca de ρ = 0,5)
    e2.text(FRAGIL - .015, len(ch) - 1, "← frágil", ha="right", va="center", fontsize=8, color=tinta2)
    e2.set_xlim(0, tope + .15)
    e2.set_xticks([0, .25, .5, .75, 1, tope], ["0", "0,25", "0,5", "0,75", "1", "> 1"])
    e2.set_xlabel("ρ*: fracción de redirección a partir de la cual un canal peor situado lo adelanta", fontsize=9, color=tinta2)
    e2.set_title("¿Desde qué ρ lo adelanta un canal peor situado?", fontsize=10, color=tinta, loc="left", pad=10)
    e2.legend(loc="lower right", fontsize=8, frameon=False)
    e2.grid(axis="x", color="#e6e5e0", lw=.6)
    fig.suptitle("Google Merchandise Store (GA360, 2016-17): ranking de canales y su fragilidad ante la redirección",
                 fontsize=12, color=tinta, x=.01, ha="left")
    fig.text(.01, .01, "Destino de la redirección: Direct (Organic Search para Direct). ρ y λ comunes a cada par; "
             "aproximación del Lema 3′. Fuente: ilustracion/resultados_ga.json", fontsize=7.5, color=tinta2)
    fig.tight_layout(rect=(0, .03, 1, .95))
    fig.savefig(ruta, dpi=200, facecolor=fondo)


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos" / "ga_recorridos.csv"
    r = analizar(leer(ruta))
    diag = RAIZ / "datos" / "ga_diagnostico.csv"
    if diag.exists():
        with diag.open(encoding="utf-8") as f:
            r["diagnostico"] = next(csv.DictReader(f))
    r["P09"] = evaluar_P09(r)
    r["rho_perdida_puesto"] = {f"lambda{l}": rho_perdida_puesto(r, l) for l in (1, 2)}
    # Escenario "cada canal con su λ propio": los redirigidos de c convierten en su destino como hoy convierten los
    # recorridos que pasan por c, λ_c = conv_c / ḡ(r_c). Entonces a_c = θ_c(0) y θ_c(ρ) = (1 − ρ) θ_c(0): con ρ común,
    # ningún ranking se invierte para ρ < 1. Se calcula para comprobarlo, no se supone.
    from simulacion.redireccion import rho_ruptura_ranking
    for c in r["canales_incluidos"]:
        k = r["ruptura"]["canales"][c]
        k["conversion_recorridos"] = r["recorridos_conv_con_c"][c] / (r["T"][c] * r["N"])
        k["lambda_propio"] = k["conversion_recorridos"] / k["g_bar_destino"]
        k["a_lambda_propio"] = k["lambda_propio"] * k["a_lambda1"]
    for p in r["ruptura"]["pares"]:
        ki, kj = r["ruptura"]["canales"][p["lider"]], r["ruptura"]["canales"][p["segundo"]]
        if p["rho_lambda1"] < float("inf"):   # pérdida de cada canal en el punto de cruce (λ = 1): deben coincidir
            p["perdida_en_rho_lambda1"] = r["theta0"][p["lider"]] - p["rho_lambda1"] * ki["a_lambda1"]
        p["rho_lambda_propios"] = rho_ruptura_ranking(r["theta0"][p["lider"]], ki["a_lambda_propio"],
                                                      r["theta0"][p["segundo"]], kj["a_lambda_propio"])
    # Variante de definición: sesiones consecutivas del mismo canal = una sola entrada en el destino. Solo cambia ḡ(r)
    # (θ_c(0), T(c) y p̄ no dependen de cómo se cuentan las entradas). Se guarda junto a la definición por sesión.
    recorridos_leidos = leer(ruta)
    for c in r["canales_incluidos"]:
        k = r["ruptura"]["canales"][c]
        k["g_bar_destino_colapsado"] = est.g_bar_colapsado(recorridos_leidos, k["destino"])
        for l in (1, 2):
            k[f"a_lambda{l}_colapsado"] = l * k["g_bar_destino_colapsado"] * r["T"][c] / r["p_bar"]
    for p in r["ruptura"]["pares"]:
        ki, kj = r["ruptura"]["canales"][p["lider"]], r["ruptura"]["canales"][p["segundo"]]
        for l in (1, 2):
            p[f"rho_lambda{l}_colapsado"] = rho_ruptura_ranking(r["theta0"][p["lider"]], ki[f"a_lambda{l}_colapsado"],
                                                                r["theta0"][p["segundo"]], kj[f"a_lambda{l}_colapsado"])
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "ilustracion" / "resultados_ga.json"
    salida.write_text(json.dumps(a_json(r), indent=1, ensure_ascii=False), encoding="utf-8")
    figura(r, salida.with_name("figura_ranking_rho.png"))
    print(json.dumps(a_json(r["P09"]), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
