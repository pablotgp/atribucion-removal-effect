# Identificar λ por reponderación del prefijo (método de `channel-measurement`)

Fuente del método: García Pastor (2026), *When channels measure differently*, secciones 2 (planteamiento), 3
(identificación como cambio de medida), 3.4 (estimadores) y 8 (sensibilidad), leídas en la versión española
(`paper/es/s2_planteamiento.tex`, `s3_identificacion.tex`, `s4_clasificador.tex`, `s8_sensibilidad.tex`).

## 1. Traducción

| `channel-measurement` | Aquí |
|---|---|
| Unidad | Un cliente en el instante en que elige el siguiente canal |
| Grupo objetivo S (desviado al canal básico) | Los que iban a entrar en c **por primera vez**: en el mundo sin c, se redirigen a r |
| Canal donante D = 0 | Las entradas observadas en r |
| Resultado Y | Convertir después de entrar en r |
| Covariables X | El **prefijo** del recorrido antes de esa elección: la ventana H de los n últimos estados (con n grande, el recorrido entero) |
| θ = E[Y(0) ∣ S = 1] | g_red(r): conversión en r de los redirigidos (λ = g_red / ḡ(r)) |
| w = dP/dQ | Cociente entre la ley del prefijo al entrar en c y al entrar en r; estimable con un clasificador calibrado "entra en c frente a entra en r" dado H |
| (A2) intercambiabilidad condicional | (I) abajo |
| (A3) soporte P ≪ Q | Todo prefijo desde el que se entra en c aparece también antes de entrar en r |
| MSM(Λ) | La parte de λ que el prefijo no explica (sección 5) |

## 2. Estimando

Sea N_c(h) el número esperado de **primeras** entradas en c con prefijo h (suma T(c)), y m_r(h) la conversión observada
tras entrar en r con prefijo h (sobre todas las entradas observadas en r). Bajo (I), (S) y soporte:

  **θ_c(ρ) = [ Pr(convierte y pasa por c) − ρ · Σ_h N_c(h) m_r(h) ] / p̄,**

es decir, λ queda identificado como

  **λ_pref = Σ_h P(h) m_r(h) / ḡ(r),   P(h) = N_c(h)/T(c),   ḡ(r) = Σ_h Q(h) m_r(h),**

con Q(h) la fracción de entradas observadas en r que llegan con prefijo h. Es el Teorema de identificación del paper,
θ = E_Q[w(H) Y], con w = P/Q. El primer término es el Teorema 3 (conocido en sustancia).

## 3. Supuestos

- **(S)** desde r no se puede volver a c (Lema 3′).
- **(I) Ignorabilidad secuencial dado el prefijo.** Para todo prefijo h, la conversión esperada en r de quien ahora
  elegiría c es la misma que la de quien, con el mismo prefijo, elige r:
  E[Y_r ∣ H = h, siguiente = c] = E[Y ∣ H = h, siguiente = r].
  Es el supuesto de aleatorización secuencial (Robins) aplicado a la elección del siguiente canal: dado el prefijo, la
  elección entre c y r no lleva información sobre cómo convertiría el cliente en r.
- **Soporte:** P(h) > 0 ⇒ Q(h) > 0. Si falla, la masa sin soporte ε se trata como en el Teorema de Lebesgue del paper.
- ρ sigue sin identificarse; es el parámetro de sensibilidad que queda.

**(I) en el modelo de tipos.** Con tipos latentes k y elección de primer orden dentro de cada tipo, la composición por
tipos de quienes eligen c con prefijo h es π_k(h) P_k(s, c) y la de quienes eligen r es π_k(h) P_k(s, r), con s el último
estado de h y π_k(h) la composición de los que llegan a h. **(I) se cumple en h si el cociente P_k(s, c)/P_k(s, r)
es el mismo en todos los tipos con π_k(h) > 0** (con K = 2 y g_1(r) ≠ g_2(r), si y solo si; con K > 2 los efectos
pueden compensarse). En palabras: el
prefijo controla la selección que ya ha ocurrido, pero no la que ocurre **en la propia elección de c**.

## 4. Descomposición exacta de lo que recupera el prefijo

  g_red − ḡ(r) = [ Σ_h P(h) m_r(h) − Σ_h Q(h) m_r(h) ]  +  [ Σ_h P(h) (m_r^c(h) − m_r(h)) ]
               = (selección por prefijo: identificada)     +  (selección en la elección: no identificada)

con m_r^c(h) la conversión en r de quienes iban a c con prefijo h. La fracción de λ − 1 recuperada es
(λ_pref − 1)/(λ − 1).

**Por qué esperamos que el juguete sea el peor caso.** La búsqueda de marca recibe a la intención alta **desde el
inicio** (`START` → B), así que la selección ocurre en la primera elección, cuando el prefijo es solo `START` y no
contiene información. Ver la predicción P07.

## 5. Punto de ruptura ρ* (a partir del Lema 3′)

Con a_c = λ_c ḡ(r_c) T(c)/p̄ (lo que se recupera con ρ = 1), θ_c(ρ) = θ_c(0) − ρ a_c es lineal y decreciente en ρ.

- **Umbral τ:** θ_c(ρ) < τ si y solo si ρ > **ρ*_τ = (θ_c(0) − τ)/a_c**. Si ρ*_τ ≤ 0, el canal ya está por debajo; si
  ρ*_τ > 1, ninguna redirección lo baja del umbral.
- **Ranking entre c y c′** (θ_c(0) > θ_c′(0)) con una fracción común ρ: θ_c(ρ) − θ_c′(ρ) = Δ_0 − ρ (a_c − a_c′). El
  orden se invierte si y solo si a_c > a_c′ y ρ > **ρ* = Δ_0/(a_c − a_c′)**, con Δ_0 = θ_c(0) − θ_c′(0). Si ρ* > 1, el
  ranking es robusto en toda la banda.
- **Con fracciones distintas** (ρ_c, ρ_c′): el orden se invierte en el semiplano ρ_c a_c − ρ_c′ a_c′ > Δ_0 del cuadrado [0,1]².
- Como ρ y λ solo entran como producto, el punto de ruptura en κ = ρλ es κ* = ρ* λ. Con λ identificado por el prefijo,
  ρ* depende solo de ρ; sin él, hay que barrer λ.

## 6. Resultados (exactos; `simulacion/resultados/lambda_resumen.json`)

**Juguete, canal B (P07, cuenta a mano confirmada).** λ verdadero = 2,135; ingenuo = 1; ajustado por prefijo = 1,005.
El prefijo recupera el 0,5 % de λ − 1. Componente de prefijo 0,0011 frente a componente de elección 0,2294: casi toda
la selección ocurre en la elección de B desde `START`.

**Juguete, canal A.** λ verdadero = 0,461 (los redirigidos desde A son sobre todo de intención baja). A solo se alcanza
desde `START`, así que el prefijo no lleva información y λ_prefijo = 1 exactamente. Con λ = 1, θ_A(1) sale −0,199, un
valor imposible: suponer λ = 1 puede violar las cotas.

**Rejilla prospeccion_peaje, canal B (P08, predicción empírica, acertada).** Fracción recuperada: mediana 0,098;
mediana 0,170 con peaje 0,2, 0,377 con peaje 0,5 y 0,000 con peaje 0,8 (rango −0,117 a 0,024); máximo 0,644.
λ_prefijo está más cerca de λ que el ingenuo en 108/135 escenarios.

**Punto de ruptura en el juguete (τ = 0,1).** Con λ verdadero, B baja de 0,1 a partir de ρ* = 0,956; con λ = 1 o con
λ_prefijo, ρ* ≈ 2,0 > 1: nunca. El ranking B > A es robusto en toda la banda con cualquiera de los tres λ (con el
verdadero, ρ* = 1,05 > 1).

**Lectura.** El ajuste por prefijo recupera la selección que ya ha ocurrido antes de c. En un canal peaje la selección
es la propia elección del canal (buscar la marca **es** la señal de intención), y eso es exactamente lo que (I) excluye.
Recupera una parte apreciable solo cuando la selección ocurre en elecciones posteriores a otros contactos (peaje 0,5).
