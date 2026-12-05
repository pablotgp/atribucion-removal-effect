# When is the removal effect causal?

**Status: in development (phase 1).**

Markov-chain attribution credits each channel with its *removal effect*: the drop in conversion probability when the
channel is removed from the chain. It is routinely read as "what we would lose without the channel", which is a causal
claim. This project asks when that reading holds, decomposes the error into a **latent-heterogeneity bias** and a
**rerouting bias**, and proposes a **sensitivity band** for the causal effect as a function of two parameters: the share of
customers who reroute (ρ) and how well rerouted customers convert relative to the destination's average (λ).

All data are synthetic or public. No proprietary data are used.

## Results so far

Simulation figures come from `simulacion/resultados/*.json` and the Google Analytics figures from
`ilustracion/resultados_ga.json`; each prediction in `predicciones/` was committed before running.
Two kinds of results are kept apart:

**Numerical checks of theorems and hand calculations** (derived first, then verified; passing them shows that the
derivation and the code agree, not that anything empirical was predicted):

- P01: flow lemma, θ_c(0) = per-type removal effect, Theorem 1 (heterogeneity bias as the difference of two aggregated
  chains), closed-form bias for K = 2 (`teoria/heterogeneidad.md`). Passed.
- P03: closed-form rerouting bias with a terminal redirection target (Lemma 3). Passed.
- P04: an order-n chain removes the heterogeneity bias when at most n − 1 transient visits follow the channel
  (Theorem 4, `teoria/orden_superior.md`). Passed.

- P07 (a hand calculation, not a theorem): check that adjusting λ (the conversion of redirected customers relative to the destination
  average) for the journey prefix recovers 0.5 % of λ − 1 in the toy example (`teoria/identificacion_lambda.md`). Passed.

**Empirical predictions** (not implied by a theorem):

- P02: in the prospecting/toll family, heterogeneity inflates prospecting (135/135 scenarios) but rerouting inflates the
  toll channel more than prospecting in only 234/270 cases. **Failed**; the failures were anticipated by P03 before running.
- P05: in dense random graphs with cycles, order 2 and 3 chains remove **more** heterogeneity bias than predicted
  (median residual 0.272 and 0.078 of the first-order bias). **Failed.**
- P06: in dense random graphs, the "heterogeneity inflates prospecting" sign holds in 70.4 % of draws (threshold 70 %)
  and "more than the toll channel" in 68.0 % (threshold 75 %). **Failed**; it is a tendency that grows with how different the types are.
- P08: in the prospecting/toll family, prefix adjustment recovers a median 9.8 % of λ − 1 for the toll channel
  (0 % when the toll share is 0.8, at most 64.4 %). Passed, with part (c) exactly at its threshold (108/135).
- P09 (illustration with real data, Google Analytics Sample): Referral first; RE error shrinks with chain order; 3 fragile
  pairs with λ = 1 (per-session definition), all led by Organic Search. Passed, but this is not evidence for or against
  anything: there is no ground truth here, it is a sensitivity illustration.

**Illustration (`ilustracion/recorridos_ga.md`).** In the Google Merchandise Store sample, 36.3 % of converting journeys
touch Organic Search (second after Referral). Suppose that, if either channel disappeared, the same share ρ of its traffic
would arrive through the other one (organic → direct, direct → organic) and convert like the average entry there (λ = 1).
Then losing Direct would cost more conversions than losing Organic Search for any ρ above 18.7 % (counting every session as
an entry into the destination) or 25.5 % (counting consecutive sessions in the same channel as one entry). If instead
redirected customers converted as they do today, no ranking would ever flip: the conclusion rests on λ, which journey data
cannot fully identify (adjusting for the journey prefix recovers only part of it, P07–P08).

## Reproduce

```bash
pip install -r requirements.txt
python exploracion/juguete.py   # on Windows: set PYTHONIOENCODING=utf-8 first (θ in the output)
python -m simulacion.barrido_fase1a
python -m simulacion.barrido_orden
python -m simulacion.barrido_lambda
python ilustracion/ga_consultas.py ejecutar   # requires bq + a Google Cloud project
python -m ilustracion.ga_analisis
pytest
```

---

La atribución con cadenas de Markov reparte el mérito según el *removal effect*: cuánto cae la probabilidad de conversión
si se quita un canal. Se suele leer como "lo que perderíamos sin el canal", que es una afirmación causal. Este proyecto
estudia cuándo es cierta, separa el error en **sesgo de heterogeneidad** y **sesgo de redirección**, y propone una
**banda de sensibilidad** en función de dos parámetros: qué parte de los clientes se redirige a otro canal (ρ) y cuánto
convierten los redirigidos respecto a la media del destino (λ).

## Resultados hasta ahora

Las cifras de simulación salen de `simulacion/resultados/*.json` y las de Google Analytics de
`ilustracion/resultados_ga.json`; cada predicción de `predicciones/` se registró con commit antes de ejecutar.
Se separan dos tipos de resultado:

**Comprobaciones numéricas de teoremas y de cuentas a mano** (primero la derivación, después la comprobación; que se
cumplan muestra que derivación y código coinciden, no que se haya acertado nada empírico):

- P01: lema de flujos, θ_c(0) = removal effect tipo a tipo, Teorema 1 (el sesgo de heterogeneidad como diferencia de dos
  cadenas agregadas), fórmula cerrada con K = 2 (`teoria/heterogeneidad.md`). Se cumple.
- P03: fórmula cerrada del sesgo de redirección con destino terminal (Lema 3). Se cumple.
- P04: una cadena de orden n elimina el sesgo de heterogeneidad si después del canal hay como mucho n − 1 visitas
  transitorias (Teorema 4, `teoria/orden_superior.md`). Se cumple.

- P07 (cuenta a mano, no un teorema): ajustar λ (conversión de los redirigidos respecto a la media del destino) por
  el prefijo del recorrido recupera el 0,5 % de λ − 1 en el juguete (`teoria/identificacion_lambda.md`). Se cumple.

**Predicciones empíricas** (no se siguen de un teorema):

- P02: en la familia prospección/peaje, la heterogeneidad infla la prospección (135/135 escenarios), pero la redirección
  infla más el peaje solo en 234/270 casos. **Fallo**; los fallos los anticipó P03 antes de ejecutar.
- P05: en grafos densos con ciclos, las cadenas de orden 2 y 3 eliminan **más** sesgo de heterogeneidad del previsto
  (residuo mediano de 0,272 y 0,078 del sesgo de primer orden). **Fallo.**
- P06: en grafos densos, "la heterogeneidad infla la prospección" se cumple en el 70,4 % de los sorteos (umbral 70 %) y
  "más que el peaje" en el 68,0 % (umbral 75 %). **Fallo**; es una tendencia que crece con lo distintos que son los tipos.
- P08: en la familia prospección/peaje, el ajuste por prefijo recupera una mediana del 9,8 % de λ − 1 en el canal peaje
  (0 % con peaje 0,8; como mucho 64,4 %). Se cumple, con la parte (c) justo en el umbral (108/135).
- P09 (ilustración con datos reales, Google Analytics Sample): Referral primero; el error del RE baja con el orden; 3 pares
  frágiles con λ = 1 (definición por sesión), todos con Organic Search como líder. Se cumple, pero no es evidencia de nada:
  aquí no hay verdad, es una ilustración de sensibilidad.

**Ilustración (`ilustracion/recorridos_ga.md`).** En la muestra de la Google Merchandise Store, el 36,3 % de los recorridos con
compra pasa por Organic Search (segundo tras Referral). Supongamos que, si desapareciera cualquiera de los dos canales, la misma
fracción ρ de su tráfico llegara por el otro (orgánico → directo, directo → orgánico) y convirtiera como la entrada media allí
(λ = 1). Entonces perder Direct costaría más conversiones que perder Organic Search para cualquier ρ por encima del 18,7 %
(contando cada sesión como una entrada en el destino) o del 25,5 % (contando las sesiones seguidas en el mismo canal como una
sola entrada). Si los redirigidos convirtieran como hoy, ningún ranking se invertiría: la conclusión depende de λ, que los
recorridos no identifican del todo (el ajuste por el prefijo del recorrido solo recupera una parte, P07–P08).

Autor: Pablo Antonio García Pastor.
