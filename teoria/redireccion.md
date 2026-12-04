# Redirección: la verdad en función de dos parámetros no identificados

Notación de `teoria/heterogeneidad.md` y `teoria/orden_superior.md`. Canal eliminado c, destino de la redirección r.

## 1. Lema 3 reformulado

Supuesto (S): desde r no se puede volver a c (por ejemplo, r es terminal, como el canal directo en el juguete).

Cantidades que **sí** se identifican con los recorridos:

- T(c) = Pr(el recorrido pasa por c) = Σ_k w_k h_k(c).
- p̄ = Pr(convierte), y Pr(convierte y pasa por c). Su cociente es θ_c(0) (Teorema 3).
- ḡ(r) = **tasa media de conversión del destino**: de todas las visitas observadas a r, la fracción tras la que el
  recorrido acaba convirtiendo, ḡ(r) = Σ_k w_k v_k(r) g_k(r) / Σ_k w_k v_k(r). Si r es terminal es simplemente P̄(r, `CONV`).

Parámetros que **no** se identifican:

- **ρ ∈ [0, 1]: fracción de quienes iban a c que se redirige a r.** Si varía por tipo (ρ_k), ρ es la media
  ponderada por la masa que llega a c: ρ = Σ_k w_k h_k(c) ρ_k / T(c).
- **λ ≥ 0: conversión de los redirigidos relativa a la tasa media del destino.**
  λ = g_red(r) / ḡ(r), con g_red(r) = Σ_k w_k h_k(c) ρ_k g_k(r) / Σ_k w_k h_k(c) ρ_k la conversión en r de quienes llegan
  redirigidos. Como g_red ≤ 1, λ ≤ 1/ḡ(r).

**Lema 3′.** Bajo (S),

  **θ_c(ρ, λ) = θ_c(0) − ρ · λ · ḡ(r) · T(c) / p̄,**

es decir, sesgo_red(c) = θ_c(0) − θ_c(ρ, λ) = ρ λ ḡ(r) T(c) / p̄.

*Demostración.* Por el Lema 3 con ρ_k por tipo, la conversión recuperada es Σ_k w_k h_k(c) ρ_k g_k(r)
= [Σ_k w_k h_k(c) ρ_k] · g_red(r) = ρ T(c) · λ ḡ(r). Se divide por p̄. ∎

En lenguaje claro: de las conversiones que pasaban por c, se recuperan las de los clientes que se redirigen (ρ)
multiplicadas por lo bien que convierten en el destino. Esto último **no** es la tasa que se observa en el destino,
porque quienes se redirigen no son un cliente medio del destino. λ mide esa diferencia.

**Observación honesta sobre los dos parámetros.** En la fórmula ρ y λ solo aparecen como producto κ = ρλ: los datos
no distinguen "se redirige la mitad y convierte el doble" de "se redirige todo y convierte como la media". Se mantienen
separados porque cada uno tiene un rango defendible distinto: ρ ∈ [0, 1] es una pregunta de comportamiento (¿buscaría
la marca de otra forma?), y λ es una pregunta de selección (¿los que usaban c son mejores clientes que la media del
destino?), acotada por λ ≤ 1/ḡ(r). La banda es la imagen del rectángulo [ρ_min, ρ_max] × [λ_min, λ_max].
Con λ = 1 (suponer que el redirigido convierte como la media del destino) se obtiene lo que haría un analista que
"rellena" el canal quitado con la tasa observada del destino.

Pendiente: si (S) no se cumple (desde r se puede volver a c), la fórmula deja de ser lineal en ρ.

## 2. Por qué en el juguete la búsqueda de marca pasa de 0,79 a 0,07

Cuentas a mano con `exploracion/juguete.py` (pesos 0,3 alta y 0,7 baja; destino r = D, terminal):

| Cantidad | Intención alta | Intención baja | Mezcla |
|---|---|---|---|
| h_k(B): llega a B | 0,75 + 0,15·0,6 = 0,84 | 0,1 + 0,6·0,25 = 0,25 | T(B) = 0,252 + 0,175 = 0,427 |
| convierte desde B | 0,7 | 0,15 | |
| g_k(D): convierte desde D | 0,7 | 0,05 | |
| v_k(D): visitas a D | 0,10 + 0,15·0,1 = 0,115 | 0,1 + 0,6·0,1 = 0,16 | |

- Conversiones que pasan por B: 0,3·0,84·0,7 + 0,7·0,25·0,15 = 0,20265, de p̄ = 0,25565. θ_B(0) = **0,793**.
- Tasa media observada en D: ḡ(D) = (0,3·0,115·0,7 + 0,7·0,16·0,05)/(0,3·0,115 + 0,7·0,16) = 0,02975/0,1465 = 0,203.
- Conversión de los redirigidos (ρ = 1): g_red(D) = (0,252·0,7 + 0,175·0,05)/0,427 = 0,18515/0,427 = 0,434. Así que **λ = 2,14**.
- Recuperado: ρ λ ḡ(D) T(B) / p̄ = 0,18515/0,25565 = 0,724. θ_B(1, λ = 2,14) = 0,793 − 0,724 = **0,068**.

En lenguaje claro: el 79 % de las conversiones pasa por la búsqueda de marca, y por eso el removal effect le da casi
todo el mérito. Pero dos tercios de quienes la usan son de intención alta (0,252 de 0,427), y esos clientes convierten
igual (0,7) si entran por el directo. Si la búsqueda de marca desapareciera y todos se fueran al directo, se
recuperaría casi todo, y el efecto real sería del 7 %.

El segundo parámetro importa mucho: quien suponga λ = 1, es decir, que los redirigidos convierten como el visitante
medio del directo (0,203), obtiene θ_B(1, 1) = 0,793 − 0,203·0,427/0,25565 = 0,793 − 0,339 = **0,454**. Se equivoca en
casi 0,39, porque el visitante medio del directo está diluido por clientes de intención baja, y los que vendrían de la
búsqueda de marca no.

(Cifras calculadas a mano; quedan por comprobar con un test cuando se retome el código.)
