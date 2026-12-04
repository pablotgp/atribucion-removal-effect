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
- ḡ(r) = de todas las entradas observadas en r, la fracción tras la que el recorrido acaba convirtiendo.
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
| recorridos agregados | pendiente | |
| diagnóstico de construcción | pendiente | |
