# Ilustración con Google Analytics Sample: construcción de los recorridos

**Propósito:** ilustrar para el post cuánto dependen las conclusiones de la redirección. **No valida nada:** en datos
reales no hay verdad. Escrito el 2026-12-05, antes de consultar ningún dato.

## Datos

- `bigquery-public-data.google_analytics_sample.ga_sessions_*`: sesiones GA360 de la Google Merchandise Store, del
  2016-08-01 al 2017-08-01, ofuscadas por Google. Dataset público de BigQuery.
- Solo se descarga una tabla **agregada** (recorrido como cadena de canales, si convierte y cuántos visitantes lo
  siguen), sin identificadores de visitante. Se guarda en `datos/` (en `.gitignore`); al repo solo suben los resultados.

## Construcción

1. **Sesión:** una fila de `ga_sessions_*` con `fullVisitorId`, `visitNumber`, `visitStartTime`, `channelGrouping` y
   `totals.transactions`.
2. **Recorrido:** las sesiones de un `fullVisitorId`, ordenadas por `visitNumber` (y `visitStartTime` para desempatar).
3. **Canal:** `channelGrouping` (Organic Search, Direct, Referral, Paid Search, Social, Display, Affiliates, (Other)).
   Se mantienen las repeticiones seguidas del mismo canal, como en Anderl et al.
4. **Conversión:** una sesión convierte si `totals.transactions > 0`.
5. **Después de una compra:** el recorrido **se corta en la primera sesión con compra**, que se incluye y termina en
   `CONV`. Las sesiones posteriores se descartan: son recompras o visitas de cliente, no parte del recorrido hasta la
   primera conversión. Se informa del número de sesiones descartadas. Variante no aplicada: empezar un recorrido nuevo
   tras cada compra.
6. **Recorridos sin compra:** terminan en `NULL` tras su última sesión observada.
7. **Censura por la izquierda:** `visitNumber` cuenta las visitas desde antes del periodo. Se excluyen los visitantes
   cuya primera sesión observada tiene `visitNumber > 1`, porque su prefijo no se observa. Se informa de cuántos son.
8. **Censura por la derecha:** un recorrido sin compra al final del periodo podría convertir después. Se trata como no
   convertido (limitación conocida).

## Cantidades (sin modelo salvo donde se dice)

Con N recorridos y C(c) = número de recorridos que **convierten y pasan por c**:

- p̄ = recorridos que convierten / N.
- **θ_c(0) = C(c) / recorridos que convierten** (Teorema 3: fracción de conversiones que pasan por c).
- T(c) = recorridos que pasan por c / N.
- ḡ(r) = de todas las entradas observadas en r, la fracción tras la que el recorrido acaba convirtiendo. Hay dos
  definiciones de "entrada", y se dan las dos (añadido el 2026-12-05, tras la revisión independiente):
  - **por sesión** (campos sin sufijo, p. ej. `g_bar_destino`, `rho_lambda1`): cada sesión en r cuenta como una entrada,
    también las que siguen a otra sesión en r;
  - **colapsada** (sufijo `_colapsado`, p. ej. `g_bar_destino_colapsado`, `rho_lambda1_colapsado`): las sesiones seguidas en
    el mismo canal cuentan como una sola entrada.
  Solo cambia ḡ(r); θ_c(0), T(c) y p̄ no dependen de cómo se cuenten las entradas.
- **RE_null de orden 1, 2 y 3:** cadena de orden n estimada por máxima verosimilitud con todos los recorridos, quitando
  toda ventana que termina en c (`simulacion/estimacion.py`).
- **Destino de la redirección r:** `Direct` para todo canal distinto de Direct; para Direct, `Organic Search`. El Lema 3′
  supone que desde r no se puede volver a c, y aquí no se cumple: los valores son una aproximación de primer orden.
- a_c = λ ḡ(r_c) T(c) / p̄ y **ρ\*** de cada par con la fórmula de `teoria/identificacion_lambda.md` (sección 5), con ρ y λ
  comunes a los dos canales, para λ = 1 y λ = 2. Un ranking es **frágil** si ρ\* < 0,5.
- **Canales incluidos en los pares:** los que tocan al menos 30 recorridos que convierten (para no ordenar ruido).

Observación teórica (no es predicción): con el mismo destino, ρ\*(λ = 2) = ρ\*(λ = 1)/2, así que todo par frágil con
λ = 1 lo es con λ = 2. Además, con orden n ≥ longitud máxima de los recorridos, el RE_null estimado coincide exactamente
con θ_c(0) (Teorema 4 aplicado a la distribución empírica).

## Consultas y coste

Las consultas están en `ilustracion/consultas_ga.sql`. Antes de ejecutarlas se hace un dry run
(`bq query --dry_run --use_legacy_sql=false`) y se anota aquí lo que procesarían. Límite: nivel gratuito
(1 TiB procesado al mes). Se para si alguna supera los 10 GiB.

| Consulta | Bytes procesados (dry run) | Fecha |
|---|---|---|
| recorridos agregados | 44 108 209 bytes (0,041 GiB) | 2026-12-05 |
| diagnóstico de construcción | 26 188 973 bytes (0,024 GiB) | 2026-12-05 |

Total ≈ 0,065 GiB, muy por debajo del nivel gratuito. Detalle en `ilustracion/costes_ga.json`.

## Resultados (`ilustracion/resultados_ga.json`  figura `ilustracion/figura_ranking_rho.png`)

**Construcción** (`datos/ga_diagnostico.csv`): 903 653 sesiones de 714 167 visitantes. Se excluyen 12 544 visitantes con
censura por la izquierda y 11 112 sesiones posteriores a la primera compra. Quedan 701 623 recorridos (9 086 con
compra; p̄ = 1,29 %). El recorrido más largo tiene 153 sesiones. Entran en los pares 6 canales con al menos 30
conversiones: Affiliates (12) y (Other) (1) quedan fuera.

| Canal | θ_c(0) | T(c) | RE_null orden 1 | orden 2 | orden 3 |
|---|---|---|---|---|---|
| Referral | 44,8 % | 8,5 % | 43,8 % | 44,5 % | 44,7 % |
| Organic Search | 36,3 % | 44,0 % | 35,9 % | 36,7 % | 36,5 % |
| Direct | 22,7 % | 15,2 % | 19,9 % | 22,3 % | 22,6 % |
| Paid Search | 5,7 % | 2,6 % | 4,8 % | 5,7 % | 5,8 % |
| Display | 1,9 % | 0,5 % | 1,3 % | 1,7 % | 1,8 % |
| Social | 1,2 % | 30,1 % | 1,4 % | 1,4 % | 1,3 % |

**Orden de la cadena:** aquí el RE_null de orden 1 ya está cerca de θ_c(0) (error medio 0,0097), y baja a 0,0012 con orden 3.
El sesgo de primer orden solo invierte un par: con orden 1, Social (1,4 %) queda por encima de Display (1,3 %), al revés que en
θ_c(0) (1,2 % frente a 1,9 %). Con orden 2 y 3 el orden ya coincide.

**Fragilidad:** con λ = 1 hay 3 pares frágiles de 15, todos con Organic Search como líder. El más frágil es Organic Search > Direct:
ρ* = 0,187 (λ = 1) y 0,093 (λ = 2) por sesión; 0,255 y 0,128 con la definición colapsada (`rho_lambda1_colapsado`,
`rho_lambda2_colapsado`), en la que ḡ(Direct) baja de 0,0271 a 0,0195. Con la definición colapsada los pares frágiles con
λ = 1 son 2 en vez de 3: Organic Search > Direct (0,255) y Organic Search > Paid Search (0,491).

Los recorridos que pasan por Organic Search convierten un 1,07 %, frente al 2,71 % de las entradas en Direct (por sesión).
Las dos tasas no tienen la misma base: la primera es por recorrido que toca el canal y la segunda por entrada en el
destino. Aun así, sugieren que λ = 1 puede ser generoso para este canal.

**Qué supone ρ\* en el código.** ρ se aplica a los dos canales del par, con el mismo valor, en dos escenarios separados.
Sin Organic Search, una fracción ρ de su tráfico va a Direct. Sin Direct, la misma fracción ρ va a Organic Search. ρ\* es
el valor en que las dos pérdidas se igualan (0,1908 cada una con ρ = 0,187 y λ = 1, por sesión; campo `perdida_en_rho_lambda1`).

**Corrección (2026-12-05).** Una versión anterior daba ρ\* = 0,474 con un "λ conservador" de 0,394: aplicaba el λ propio
de Organic Search también a Direct, lo que es incoherente. Si cada canal usa su λ propio (sus redirigidos convierten
como hoy convierten sus recorridos: 0,394 para Organic Search y 1,186 para Direct), entonces a_c = θ_c(0) y la pérdida es
(1 − ρ) θ_c(0) en todos los canales, así que **ningún ranking se invierte** (campo `rho_lambda_propios`, que vale 1 en todos
los pares). La fragilidad de Organic Search depende, por tanto, de suponer que sus visitantes convertirían en Direct
como la entrada media en Direct (λ = 1): es exactamente la selección que λ mide y que los datos no identifican.

**Limitaciones:** desde Direct se puede volver a los demás canales, así que (S) no se cumple y el Lema 3′ es una aproximación.
ρ y λ se suponen comunes a cada par. No hay verdad con la que comparar: es una ilustración de sensibilidad, no una estimación.
