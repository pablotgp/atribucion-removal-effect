# When is the removal effect causal?

*[Versión en español más abajo](#cuándo-es-causal-el-removal-effect)*

Markov-chain attribution credits each marketing channel with its **removal effect**: the drop in conversion probability
when the channel is removed from the chain. It is routinely read as "what we would lose without the channel", which is
a causal claim. This repository formalises that reading as an intervention with two parameters that customer-journey
data cannot fully identify: the share **ρ** of customers who would arrive through another channel, and how well those
rerouted customers convert relative to the destination's average (**λ**).

**Technical note (PDF, Spanish):** [`nota/nota.pdf`](nota/nota.pdf) · All data are synthetic or public. No proprietary data are used.

## Main results

1. **Without rerouting, the truth is a count.** With ρ = 0, the causal effect of removing a channel is the share of
   conversions whose journey contains it. This is known in substance (Anderl et al., 2016; Zhao et al., 2018); what we add
   is the causal reading and the fact that it needs no Markov model (`teoria/orden_superior.md`).
2. **The first-order removal effect estimates that count with a heterogeneity bias**, which is an order-misspecification
   error: it shrinks with the chain order and vanishes under a stated condition (Theorems 1 and 4, `teoria/`).
3. **With rerouting, the effect depends on ρλ, and λ is not identified for toll channels.** In a toy example the brand
   search channel goes from 0.793 (no rerouting) to 0.068 (everyone reroutes); assuming λ = 1 gives 0.454. Adjusting λ
   for the journey prefix recovers only 0.5 % of λ − 1 there, and a median 9.8 % over a grid of scenarios
   (`teoria/redireccion.md`, `teoria/identificacion_lambda.md`).
4. **Breakpoint ρ\*.** In the public Google Analytics sample, 36.3 % of converting journeys pass through Organic Search
   (second after Referral). With λ = 1 and the same ρ for both channels, losing Direct would cost more conversions than
   losing Organic Search for any ρ above 18.7 % (each session counts as an entry) or 25.5 % (consecutive sessions in the
   same channel collapsed). With each channel's own λ, no ranking ever flips. **This is an illustration, not a
   validation:** there is no ground truth in real data (`ilustracion/recorridos_ga.md`).

![Channel ranking and its fragility to rerouting, Google Merchandise Store](ilustracion/figura_ranking_rho.png)

## Registered predictions

Every prediction in `predicciones/` was committed **before** running the corresponding computation; the commit
timestamps are the record (a self-registration, not a third-party registry). Failed predictions are kept and reported.

| ID | Type | Result |
|---|---|---|
| P01 | Numerical check of theorems (heterogeneity bias) | Passed |
| P02 | Empirical: heterogeneity inflates prospecting, rerouting inflates the toll channel more than prospecting | **Failed** (second part holds in 234/270 cases; the failures were anticipated by P03) |
| P03 | Numerical check of the closed-form rerouting bias | Passed |
| P04 | Numerical check of Theorem 4 (order of the chain) | Passed |
| P05 | Empirical: residual heterogeneity bias of order 2 and 3 chains in dense random graphs | **Failed** (order 3 removes more than predicted: median residual 0.078) |
| P06 | Empirical: "heterogeneity inflates prospecting" in dense random graphs | **Failed** (70.4 % and 68.0 %, threshold 75 % for the second part) |
| P07 | Hand calculation: prefix adjustment recovers λ in the toy example | Passed (recovers 0.5 % of λ − 1) |
| P08 | Empirical: prefix adjustment over the scenario grid | Passed (median 9.8 %; one part exactly at its threshold, 108/135) |
| P09 | Illustration with Google Analytics data | Passed, but **not evidence**: there is no ground truth |

Simulation figures come from `simulacion/resultados/*.json` and the Google Analytics figures from
`ilustracion/resultados_ga.json`.

## Reproduce

Tested with Python 3.14 on Windows.

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                     # tests
python exploracion/juguete.py        # toy example (Windows: set PYTHONIOENCODING=utf-8 first)
python -m simulacion.barrido_fase1a  # regenerate the simulation results (fixed seeds;
python -m simulacion.barrido_orden   #   they overwrite simulacion/resultados/*.json
python -m simulacion.barrido_lambda  #   and only the "fecha" field changes)
```

**Optional: repeat the Google Analytics queries with your own Google Cloud project.** You need the Google Cloud SDK
(`gcloud` and `bq`), a project with the BigQuery API enabled (the free sandbox is enough) and to be logged in. The two
queries process about 0.065 GiB in total; the script dry-runs them first and refuses to run anything above 10 GiB.

```bash
gcloud auth login
export GCP_PROJECT=your-project-id         # PowerShell: $env:GCP_PROJECT = "your-project-id"
python ilustracion/ga_consultas.py dry      # cost estimate only
python ilustracion/ga_consultas.py ejecutar # writes aggregated journeys to datos/ (not versioned)
python -m ilustracion.ga_analisis           # results and figure
```

To rebuild the note: `cd nota && pdflatex nota.tex && pdflatex nota.tex`.

## Repository layout

`teoria/` derivations · `simulacion/` code and results · `ilustracion/` Google Analytics illustration ·
`predicciones/` registered predictions · `literatura/` literature notes · `tests/` tests · `nota/` technical note.
File and variable names are in Spanish.

## Licence and citation

Code under the [MIT licence](LICENSE). To cite this work, see [`CITATION.cff`](CITATION.cff).

Author: Pablo Antonio García Pastor.

---

# ¿Cuándo es causal el removal effect?

La atribución con cadenas de Markov reparte el mérito de las conversiones según el **removal effect**: cuánto cae la
probabilidad de conversión si se quita un canal. Se suele leer como «lo que perderíamos sin el canal», que es una
afirmación causal. Este repositorio formaliza esa lectura como una intervención con dos parámetros que los recorridos no
identifican del todo: la fracción **ρ** de clientes que llegaría por otro canal y cuánto convierten esos clientes
respecto a la media del destino (**λ**).

**Nota técnica (PDF):** [`nota/nota.pdf`](nota/nota.pdf) · Todos los datos son simulados o públicos. No se usan datos propietarios.

## Resultados principales

1. **Sin redirección, la verdad es un recuento.** Con ρ = 0, el efecto causal de quitar un canal es la fracción de
   conversiones cuyo recorrido pasa por él. Es conocido en sustancia (Anderl et al., 2016; Zhao et al., 2018); lo que
   añadimos es la lectura causal y que no necesita ningún modelo de Markov (`teoria/orden_superior.md`).
2. **El removal effect de primer orden estima ese recuento con un sesgo de heterogeneidad**, que es un error de
   especificación del orden: se reduce al subir el orden y desaparece bajo una condición (Teoremas 1 y 4, `teoria/`).
3. **Con redirección, el efecto depende de ρλ, y λ no se identifica en canales peaje.** En un ejemplo de juguete, la
   búsqueda de marca pasa de 0,793 (sin redirección) a 0,068 (si todos se redirigen); suponer λ = 1 da 0,454. Ajustar λ
   por el prefijo del recorrido recupera allí solo el 0,5 % de λ − 1, y una mediana del 9,8 % en una rejilla de escenarios
   (`teoria/redireccion.md`, `teoria/identificacion_lambda.md`).
4. **Punto de ruptura ρ\*.** En la muestra pública de Google Analytics, el 36,3 % de los recorridos con compra pasa por
   Organic Search (segundo tras Referral). Con λ = 1 y la misma ρ en los dos canales, perder Direct costaría más
   conversiones que perder Organic Search para cualquier ρ por encima del 18,7 % (cada sesión cuenta como una entrada)
   o del 25,5 % (sesiones seguidas en el mismo canal colapsadas). Con el λ propio de cada canal, ningún ranking se
   invierte. **Es una ilustración, no una validación:** en datos reales no hay verdad (`ilustracion/recorridos_ga.md`).

La figura de arriba muestra el ranking de canales (izquierda) y desde qué ρ cada canal pierde su puesto (derecha).

## Predicciones registradas

Cada predicción de `predicciones/` se registró con commit **antes** de ejecutar el cálculo correspondiente; la fecha
del commit es el registro (un autorregistro, no un registro externo). Las fallidas se mantienen y se reportan.

| ID | Tipo | Resultado |
|---|---|---|
| P01 | Comprobación numérica de teoremas (sesgo de heterogeneidad) | Se cumple |
| P02 | Empírica: la heterogeneidad infla la prospección y la redirección infla el peaje más que la prospección | **Fallo** (la segunda parte se cumple en 234/270 casos; los fallos los anticipó P03) |
| P03 | Comprobación numérica del sesgo de redirección en forma cerrada | Se cumple |
| P04 | Comprobación numérica del Teorema 4 (orden de la cadena) | Se cumple |
| P05 | Empírica: sesgo de heterogeneidad residual con órdenes 2 y 3 en grafos densos | **Fallo** (el orden 3 elimina más de lo previsto: residuo mediano 0,078) |
| P06 | Empírica: «la heterogeneidad infla la prospección» en grafos densos | **Fallo** (70,4 % y 68,0 %; umbral del 75 % en la segunda parte) |
| P07 | Cuenta a mano: el ajuste por prefijo recupera λ en el juguete | Se cumple (recupera el 0,5 % de λ − 1) |
| P08 | Empírica: ajuste por prefijo en la rejilla de escenarios | Se cumple (mediana 9,8 %; una parte justo en el umbral, 108/135) |
| P09 | Ilustración con datos de Google Analytics | Se cumple, pero **no es evidencia**: no hay verdad |

Las cifras de simulación salen de `simulacion/resultados/*.json` y las de Google Analytics de `ilustracion/resultados_ga.json`.

## Reproducir

Probado con Python 3.14 en Windows. Los comandos son los del bloque en inglés: crear el entorno, instalar
`requirements.txt`, ejecutar los tests y regenerar las simulaciones (semillas fijas; sobrescriben
`simulacion/resultados/*.json` y solo cambia el campo «fecha»). En Windows, antes de `exploracion/juguete.py`, define
`PYTHONIOENCODING=utf-8`.

**Opcional: repetir las consultas de Google Analytics con tu propio proyecto de Google Cloud.** Hace falta el Google
Cloud SDK (`gcloud` y `bq`), un proyecto con la API de BigQuery activada (basta el sandbox gratuito) y haber iniciado
sesión. Define `GCP_PROJECT` con el ID de tu proyecto y ejecuta `ga_consultas.py dry`, `ga_consultas.py ejecutar` y
`python -m ilustracion.ga_analisis`. Las dos consultas procesan unos 0,065 GiB en total; el script hace antes un dry run
y no ejecuta nada que supere los 10 GiB.

## Licencia y cita

Código bajo [licencia MIT](LICENSE). Para citar este trabajo, ver [`CITATION.cff`](CITATION.cff).

Autor: Pablo Antonio García Pastor.
