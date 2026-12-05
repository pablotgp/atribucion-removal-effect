"""Ejemplo de juguete: removal effect de Markov frente al efecto causal de eliminar un canal.

Dos tipos latentes de cliente (intención alta y baja) y tres canales:
  A = prospección (causal para el tipo de intención baja)
  B = búsqueda de marca (sin efecto causal en intención alta: "peaje")
  D = directo (destino de la redirección)

Todo se calcula de forma exacta con la matriz fundamental (sin Monte Carlo).
Resultado esperado: ver la tabla de teoria/definiciones.md.
"""
import numpy as np

ESTADOS = ["START", "A", "B", "D", "CONV", "NULL"]
TRANSITORIOS = [0, 1, 2, 3]
CONV, NULL = 4, 5


def prob_conversion(P, inicio=0):
    """Probabilidad de absorción en CONV desde START y visitas esperadas a cada estado transitorio."""
    Q = P[np.ix_(TRANSITORIOS, TRANSITORIOS)]
    R = P[np.ix_(TRANSITORIOS, [CONV, NULL])]
    N = np.linalg.inv(np.eye(len(TRANSITORIOS)) - Q)
    return (N @ R)[inicio, 0], N[inicio]


def matriz(filas):
    P = np.zeros((6, 6))
    for i, fila in filas.items():
        P[i] = fila
    P[CONV, CONV] = 1
    P[NULL, NULL] = 1
    return P


# Intención alta: B no tiene efecto causal (convierte 0,7 desde B o desde D)
ALTA = matriz({0: [0, .15, .75, .10, 0, 0], 1: [0, 0, .6, .1, .05, .25],
               2: [0, 0, 0, 0, .7, .3], 3: [0, 0, 0, 0, .7, .3]})
# Intención baja: A es causal; B ayuda un poco
BAJA = matriz({0: [0, .6, .1, .1, 0, .2], 1: [0, 0, .25, .1, .05, .6],
               2: [0, 0, 0, 0, .15, .85], 3: [0, 0, 0, 0, .05, .95]})
PESOS = [.3, .7]


def intervencion(P, canal, rho, destino=3):
    """Verdad estructural: la masa que iba al canal se redirige a `destino` con prob. rho; si no, a NULL."""
    P = P.copy()
    for i in TRANSITORIOS:
        m = P[i, canal]
        P[i, canal] = 0
        P[i, destino] += rho * m
        P[i, NULL] += (1 - rho) * m
    return P


def cadena_agregada(matrices, pesos):
    """Cadena de primer orden que estimaría un analista con los recorridos mezclados (límite del EMV)."""
    num = np.zeros((6, 6))
    for P, w in zip(matrices, pesos):
        _, visitas = prob_conversion(P)
        for i in TRANSITORIOS:
            num[i] += w * visitas[i] * P[i]
    for i in TRANSITORIOS:
        num[i] /= num[i].sum()
    num[CONV, CONV] = 1
    num[NULL, NULL] = 1
    return num


def quitar_a_null(P, canal):
    """Variante ChannelAttribution: el canal pasa a ir a NULL."""
    P = P.copy()
    P[canal] = 0
    P[canal, NULL] = 1
    return P


def quitar_renormalizando(P, canal):
    """Variante 'borrar y renormalizar' las filas de los estados anteriores."""
    P = P.copy()
    for i in TRANSITORIOS:
        P[i, canal] = 0
        if i != canal and P[i].sum() > 0:
            P[i] /= P[i].sum()
    P[canal] = 0
    P[canal, NULL] = 1
    return P


def main():
    tipos = [ALTA, BAJA]
    base_real = sum(w * prob_conversion(P)[0] for P, w in zip(tipos, PESOS))
    Pagr = cadena_agregada(tipos, PESOS)
    base_agr = prob_conversion(Pagr)[0]
    print(f"conversión real = {base_real:.4f} | conversión cadena agregada = {base_agr:.4f}")
    for canal, nombre in [(2, "B (búsqueda de marca)"), (1, "A (prospección)")]:
        re_null = 1 - prob_conversion(quitar_a_null(Pagr, canal))[0] / base_agr
        re_renorm = 1 - prob_conversion(quitar_renormalizando(Pagr, canal))[0] / base_agr
        re_null_tipos = 1 - sum(w * prob_conversion(quitar_a_null(P, canal))[0]
                                for P, w in zip(tipos, PESOS)) / base_real
        print(f"\n{nombre}: RE_null = {re_null:.3f} | RE_renorm = {re_renorm:.3f} | "
              f"RE_null tipo a tipo = {re_null_tipos:.3f}")
        for rho in (0, .5, 1):
            theta = 1 - sum(w * prob_conversion(intervencion(P, canal, rho))[0]
                            for P, w in zip(tipos, PESOS)) / base_real
            print(f"   verdad θ(ρ={rho}) = {theta:.3f}")


if __name__ == "__main__":
    main()
