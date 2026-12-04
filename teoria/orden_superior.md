# Cadenas de orden superior y sesgo de heterogeneidad

Notación de `teoria/heterogeneidad.md`. Todo es exacto (límite del EMV de la mezcla), sin muestras.

## 1. θ_c(0) se identifica con los recorridos, sin modelo de Markov

**Teorema 3.** Para cualquier DGP en el que la intervención con ρ = 0 solo corta el recorrido en el momento en que
iría a c (antes de llegar a c todo sigue igual):

  θ_c(0) = Pr(el recorrido convierte y pasa por c) / Pr(el recorrido convierte),

es decir, **la fracción de conversiones cuyo recorrido contiene c**.

*Demostración (acoplamiento).* Se usan los mismos recorridos en el mundo con c y en el mundo sin c. Un recorrido que
nunca toca c es idéntico en los dos y convierte igual. Uno que toca c, en el mundo sin c (ρ = 0) va a `NULL` en ese
momento. Así que las conversiones que se pierden son exactamente las de los recorridos que pasan por c. ∎

En el modelo de tipos, Pr(convierte y pasa por c) = p̄ − Σ_k w_k p(P_k^{(c)}), que es el Lema 2.

En lenguaje claro: con ρ = 0, la verdad es un recuento directo sobre los recorridos observados. La cadena de Markov
de primer orden no hace falta para calcularla, y si se usa, introduce el sesgo de heterogeneidad. **El sesgo de
heterogeneidad es un error de especificación del orden de la cadena, no un problema de identificación.** La parte que los
recorridos no identifican es la redirección (ρ).

**Conocido en sustancia** (`literatura/revision_fase1b.md`): dentro de la cadena es la identidad removal effect =
Visit × Eventual Conversion (Archak et al. 2010, citado por Anderl et al.), y como valor de coalición aparece en Zhao et al.
(2018). Lo propio sería solo leerlo como efecto causal bajo ρ = 0 para cualquier DGP. Pendiente leer Archak et al. y Singal et al.

## 2. La cadena de orden n como límite del EMV

Un recorrido es X_0 = `START`, X_1, X_2, … hasta absorberse. La **ventana** en el instante t es
h_t = (X_{max(0, t−n+1)}, …, X_t): los n últimos estados, o menos al principio (entonces empieza por `START`).

La cadena de orden n es una cadena de primer orden sobre ventanas. Dentro del tipo k, como P_k es de primer orden,
de la ventana h se pasa a la ventana (h, s) recortada a n con probabilidad P_k(último(h), s). Llamamos L_k a esta
**cadena levantada** del tipo k. El EMV de orden n con los recorridos mezclados tiende a

  P̄^{(n)}(h, ·) = Σ_k w_k ν_k(h) L_k(h, ·) / Σ_k w_k ν_k(h),

con ν_k(h) las visitas esperadas a la ventana h bajo L_k, es decir, la **cadena agregada** (operador Agr) de las cadenas
levantadas. Por eso el Lema 1 y el Teorema 1 valen tal cual con ventanas en lugar de estados:

- p(P̄^{(n)}) = p̄ para todo n;
- quitar c (RE_null de orden n) es mandar a `NULL` toda ventana que termina en c;
- sesgo_het^{(n)}(c) = RE_null^{(n)}(c) − θ_c(0) = [p(P̃^{(n)}) − p(P̄^{(n),(c)})]/p̄, con P̃^{(n)} ponderada por las visitas a
  cada ventana antes de la primera visita a c.

## 3. Cuándo el orden n elimina el sesgo del todo

**Teorema 4.** Si en todos los tipos, después de cualquier visita a c, el recorrido se absorbe tras como mucho n − 1
visitas más a estados transitorios, entonces sesgo_het^{(n)}(c) = 0.

*Demostración.* Una ventana que no contiene c y se visita después de haber pasado por c necesita n estados transitorios
seguidos sin c después de esa visita. Con la hipótesis eso no ocurre, así que todas las visitas a ventanas sin c son
previas a c: u_k(h) = v_k(h), se cumple (C2) en la cadena levantada y el Corolario 1 da sesgo 0. Las ventanas que
contienen c no se alcanzan en el mundo sin c. ∎

Casos (hipótesis comprobada a mano):

| DGP | canal | visitas transitorias máximas después de c | orden que elimina el sesgo |
|---|---|---|---|
| juguete | A | 1 (A → B o D, y absorción) | 2 |
| juguete | B | 0 | 1 (ya lo sabíamos) |
| prospeccion_peaje, retorno = 0 | A | 1 | 2 |
| prospeccion_peaje, retorno > 0 | A | 2 (A → B → D) | 3; con orden 2 queda un residuo |
| prospeccion_peaje, retorno > 0 | B | 1 (B → D) | 2 |
| aleatorio_terminales | canal 1 | 1 | 2 |

**Con ciclos** (familias densas) la hipótesis no se cumple para ningún n: siempre se puede volver a un canal muchas
veces después de c. El residuo de orden n solo viene de visitas posteriores a c con un retraso de al menos n pasos.
Su número esperado decae geométricamente con n, así que **esperamos** que el sesgo tienda a 0 cuando n → ∞, pero no lo
he demostrado (habría que acotar cómo la contaminación de cada ventana afecta a p). Cuánto queda con n = 2 y 3 es una
pregunta empírica: predicción P05.

**Resultado de P05** (`simulacion/resultados/orden_resumen.json`; la predicción falló). En grafos densos aleatorios con
4 canales, K = 2 y 3, en 1115 casos con |H_1| >= 1e-3, la mediana de |H_n|/|H_1| es 0,272 con orden 2 y 0,078 con orden 3.
Es decir, en la mediana el orden 2 quita casi tres cuartas partes del sesgo y el orden 3 más del 90 %. Yo esperaba unos
0,6 y 0,36. Advertencias: en estas familias los recorridos son cortos (de un canal se sigue a otro con probabilidad
media 3/5) y |H_1| es pequeño (mediana 0,012, frente a 0,126 del canal A en el juguete); con recorridos más largos el
residuo debería ser mayor. En el 21,5 % de los casos el sesgo no baja de forma monótona con el orden; suelen ser casos con
|H_1| pequeño y cambio de signo.

## 4. Qué cambia para el proyecto

1. Con datos infinitos, el sesgo de heterogeneidad respecto a θ_c(0) se puede eliminar: basta con un orden suficiente
   o, directamente, con contar la fracción de conversiones que pasan por c (Teorema 3).
2. Con datos finitos, el orden alto tiene un coste: muchas ventanas con pocas observaciones. El equilibrio entre sesgo
   de orden y varianza es la parte que queda de la Fase 1c (con muestras).
3. Lo que **ningún** orden arregla es la redirección: θ_c(ρ) para ρ > 0 depende de qué harían los clientes sin c, y eso
   no está en los recorridos. Esto refuerza que el centro del proyecto sea la banda de sensibilidad en ρ.
