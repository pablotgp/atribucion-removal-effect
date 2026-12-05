# Definiciones y ejemplo de juguete

Fuente de verdad de la notación del proyecto. El resto de `teoria/` y el código (`simulacion/cadena.py`) la siguen.

## Definiciones

Estados transitorios: `START` y los canales `C = {c_1, …, c_m}`. Absorbentes: `CONV`, `NULL`.

- **Tipos latentes** k = 1..K, con pesos w_k y matrices de transición P_k (primer orden dentro de cada tipo).
- **Probabilidad de conversión** p(P): probabilidad de absorción en `CONV` partiendo de `START`
  (matriz fundamental N = (I − Q)⁻¹, B = N·R).
- **Cadena agregada observada** P̄: lo que estima un analista con los recorridos mezclados. Es el límite del
  estimador de máxima verosimilitud de primer orden:
  P̄(i,·) = Σ_k w_k v_k(i) P_k(i,·) / Σ_k w_k v_k(i), con v_k(i) = visitas esperadas al estado i bajo P_k desde `START`.
- **RE_null(c)** (variante de ChannelAttribution): la fila de c pasa a ir a `NULL` con probabilidad 1.
  RE_null(c) = 1 − p(P̄^{c→NULL}) / p(P̄).
- **RE_renorm(c)** (variante "borrar y renormalizar"): se elimina la columna c y se renormalizan las filas de los estados anteriores.
- **Verdad estructural θ_c(ρ, r):** intervención "el canal c deja de existir". La masa de probabilidad que iba a c
  se redirige con probabilidad ρ según un núcleo de redirección r(·) (p. ej. al canal directo) y con probabilidad 1 − ρ va a `NULL`.
  θ_c(ρ, r) = 1 − Σ_k w_k p(P_k^{do(c),ρ,r}) / Σ_k w_k p(P_k).
- **Tasa media del destino** ḡ(r): fracción de las visitas observadas a r tras las que el recorrido convierte (identificada).
- **λ**: conversión en r de los redirigidos dividida por ḡ(r) (no identificada; λ ≤ 1/ḡ(r)). Con destino terminal,
  θ_c(ρ, λ) = θ_c(0) − ρ λ ḡ(r) T(c)/p̄, con T(c) = Pr(pasar por c). ρ y λ solo entran como producto; se mantienen
  separados porque sus rangos plausibles se razonan por separado (comportamiento frente a selección).
- **Descomposición (identidad, no teorema):**
  RE_null(c) − θ_c(ρ) = [RE_null(c; P̄) − θ_c(0)]  (sesgo de heterogeneidad)  +  [θ_c(0) − θ_c(ρ)]  (sesgo de redirección).
  θ_c(0) coincide con el RE_null tipo a tipo en general (Lema 2, `teoria/heterogeneidad.md`).

## Ejemplo de juguete (`exploracion/juguete.py`)

Dos tipos (30 % intención alta, 70 % baja) y canales A (prospección, causal para intención baja), B (búsqueda de marca,
sin efecto causal en intención alta) y D (directo). La tabla la reproduce `tests/test_cadena.py::test_reproduce_tabla_claude_md`.

| Canal | RE_null | RE_renorm | θ(ρ=0) | θ(ρ=1) |
|---|---|---|---|---|
| B | 0,793 | 0,634 | 0,793 | 0,068 |
| A | 0,373 | −0,172 | 0,247 | 0,042 |

Estos números dependen del proceso generador elegido a mano: muestran que los fenómenos existen, no su tamaño en la realidad.

Nota: la predicción registrada P07 (`predicciones/prediccion_07_lambda_prefijo_juguete.json`) dice "juguete de CLAUDE.md"
porque se registró cuando estas definiciones estaban en un fichero de trabajo que no se publica. Es este mismo juguete;
la predicción no se modifica porque las predicciones registradas no se reescriben.
