# Literatura pendiente

Estado: ver `literatura/revision_fase1b.md` (2026-12-05) para lo leído entero y lo leído en parte. Del resto solo se han leído resúmenes y páginas de editoriales. **Hay que leer los papers enteros antes de afirmar que algo no está hecho.**

## Imprescindibles

- **Anderl, Becker, von Wangenheim y Schumann (2016).** Mapping the customer journey: lessons learned from graph-based online attribution modeling. *International Journal of Research in Marketing*, 33(3), 457–474. Origen del removal effect y de las cadenas de orden superior.
- **Singal, Besbes, Desir, Goyal e Iyengar (2022).** Shapley meets uniform: an axiomatic framework for attribution in online advertising. *Management Science*, 68(10), 7457–7479. doi:10.1287/mnsc.2021.4263. Proponen el CASV y un modelo markoviano del recorrido. **Comprobar si tratan heterogeneidad latente o redirección.** Es el trabajo más cercano.
- **Tao, Chen, Snyder, Kumar, Meisami y Xue (2025).** A graphical point process framework for understanding removal effects in multi-touch attribution. *Management Science*. doi:10.1287/mnsc.2023.00457. Preprint: arXiv:2302.06075. Definen removal effects "directo" y "total" en procesos puntuales. Comprobar qué supuestos causales hacen.
- **Berman (2018).** Beyond the last touch: attribution in online advertising. *Marketing Science*, 37(5), 771–792. Modelo teórico; last-touch incentiva mostrar anuncios a quien compraría igualmente.
- **Dalessandro, Perlich, Stitelman y Provost (2012).** Causally motivated attribution for online advertising. ADKDD.

- **Archak, Mirrokni y Muthukrishnan (2010).** Mining advertiser-specific user behavior using adfactors. WWW. Según Anderl et al., prueban que el removal effect (entradas a NULL) es Visit × Eventual Conversion. Leer: es el antecedente del Teorema 3.

## A revisar

- Li y Kannan (2014), atribución en canales online (*Journal of Marketing Research*).
- Li, Kannan, Viswanathan y Pani (2016), *Marketing Science* 35(6), atribución en búsqueda de pago.
- Danaher y van Heerde (2018), "Delusion in attribution", *Journal of Marketing Research* 55(5).
- Blake, Nosko y Tadelis (2015), *Econometrica* 83(1): experimento de campo con búsqueda de pago (evidencia de canal "peaje").
- Kakalejčík y otros (2018), Markov en e-commerce y elección del orden.
- Yao y otros (2022), CausalMTA (KDD) y Tang y otros, DCRMTA (arXiv:2401.08875): atribución causal con deep learning. Enfoque distinto al nuestro.
- Shender y otros, "A time to event framework for multi-touch attribution" (arXiv:2009.08432): evaluación frente a incrementalidad experimental.
- Literatura de sensibilidad en inferencia causal (Rosenbaum; modelo de sensibilidad marginal; cotas de Manski) para encuadrar ρ.

## Repos que ya hacen "Markov frente a verdad simulada" (por eso no es nuestra aportación)

- github.com/SlateGitOrg/attributiongap
- github.com/TomasVargas1911/multi-touch-attribution
- github.com/KushPatel29/marketing-attribution-analytics

## Datos

- Criteo Attribution Modeling for Bidding Dataset (2017): 30 días de tráfico con impresiones, clics, conversiones y atribución. Hugging Face: `criteo/criteo-attribution-dataset`. Licencia CC BY-NC-SA 4.0. Paper: arXiv:1707.06409.

## Preguntas abiertas para la revisión (añadidas en la fase 1a)

- ¿Está escrito que el removal effect con ρ = 0 (sin redirección) es la fracción de conversiones cuyo recorrido contiene el canal
  (`teoria/orden_superior.md`, Teorema 3)? Relación con la atribución "any-touch" y con lo que dice Anderl et al. (2016) sobre el orden de la cadena.
- ¿Alguien relaciona explícitamente la heterogeneidad latente de clientes con la necesidad de cadenas de orden superior en atribución?
