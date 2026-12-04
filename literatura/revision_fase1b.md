# Revisión de literatura enfocada (fase 1b, 2026-12-05)

Tres preguntas: (1) ¿el Teorema 3 (θ_c(0) = fracción de conversiones que pasan por c) es conocido?; (2) ¿qué hace el
CASV de Singal y otros (2022) y cubre la redirección?; (3) ¿hay análisis de sensibilidad del removal effect frente a la
redirección?

**Regla 8:** esta revisión NO permite afirmar que algo "no está hecho". Faltan por leer fuentes clave (ver tabla).

## Qué se ha leído y cómo

| Fuente | Qué se leyó | Cómo |
|---|---|---|
| Anderl, Becker, von Wangenheim y Schumann, "Mapping the Customer Journey: A Graph-Based Framework for Online Attribution Modeling", capítulo 3 de la tesis de E. Anderl (Univ. Passau, defendida el 20-11-2014) | **Entero** (pp. 33-63 de la tesis) | Texto extraído del PDF de opus4.kobv.de. **Es la versión de trabajo de 2014, no el artículo de IJRM 2016**, que no he leído y puede diferir. |
| Tao, Chen, Snyder, Kumar, Meisami y Xue, arXiv:2302.06075 v1 (versión de preprint del artículo de Management Science 2025) | Secciones 1-4.1 **leídas literalmente** (por un agente de lectura); resto (4.2-7, apéndices) **solo búsqueda de términos** en el texto completo extraído del PDF | No es lectura completa. El artículo publicado no lo he visto. |
| Zhao, Mahboobi y Bagheri (2018), "Shapley Value Methods for Attribution Modeling in Online Advertising", arXiv:1804.05327 | Pp. 4-6 (definición del juego) y 18 (conclusión) leídas; resto **solo búsqueda de términos** | Texto extraído del PDF. |
| Singal, Besbes, Désir, Goyal e Iyengar (2022), "Shapley Meets Uniform", Management Science 68(10); versión WWW 2019 | **Nada del texto.** Solo el resumen, a través de fichas de buscadores | Rotman: 404. SSRN, ACM DL, ResearchGate, Semantic Scholar e INSEAD: 403 o verificación anti-bots. |
| Dalessandro et al. (2012), Berman (2018), Archak et al. (2010), Li y Kannan (2014), Danaher y van Heerde (2018), Blake, Nosko y Tadelis (2015), Kakalejčík et al. (2018) | **No leídos** | No intentado o sin acceso. |
| Búsquedas web generales (5 consultas sobre "removal effect", "any-touch", "substitution", "redirect", "sensitivity") | Fichas de resultados | Solo blogs, tesis de grado y páginas comerciales relevantes; ningún artículo sobre sensibilidad a la redirección. |

## 1. ¿Es conocido el Teorema 3?

**En sustancia, sí. No es una aportación nueva.**

- **Anderl et al. (tesis 2014, §3.4.3):** al quitar un estado, "all incoming edges … are redirected to the absorbing NULL state",
  y entonces el removal effect "is equivalent to the multiplication of Visit(s_i) and Eventual Conversion(s_i)", con la
  prueba atribuida a **Archak, Mirrokni y Muthukrishnan (2010)**. Visit × Eventual Conversion es, dentro de la cadena,
  Pr(pasar por s_i y convertir): es la versión "dentro del modelo" del Teorema 3. Archak et al. (2010) no está leído.
- **Zhao et al. (2018, ec. 4 y 6):** el valor de una coalición S son las conversiones de los usuarios que "have converted
  after visiting some channel(s) only in S". Quitar c de la coalición total pierde exactamente las conversiones que
  tocaron c: es el numerador del Teorema 3, usado como función característica de un juego, sin presentarlo como
  identificación causal.
- **Singal et al. (2022):** según el resumen, el CASV "coincides with an adjusted unique-uniform attribution", un esquema
  que reparte el valor entre los canales distintos de cada recorrido que convierte. Probablemente contiene algo
  equivalente, pero **no lo he podido comprobar**.

Lo que puede quedar nuestro, a confirmar con Archak et al. (2010) y Singal et al. (2022): (a) leer esa cantidad como el
efecto causal de eliminar c **bajo el supuesto explícito ρ = 0**, válido para cualquier DGP; (b) que el removal effect
de primer orden la estima con un sesgo de especificación (Teoremas 1, 2 y 4). Es una aclaración útil, no un resultado
de peso.

## 2. ¿Qué hace el CASV de Singal et al. y cubre la redirección?

**No lo sé: no he podido leer el artículo.** Solo consta del resumen: modelo markoviano del recorrido por el embudo con
acciones publicitarias que tienen efectos distintos en distintas etapas, un valor de Shapley "contrafactual ajustado" y la
equivalencia con un unique-uniform ajustado. Tao et al. (§1.1.2, leído) lo citan como trabajo que da base teórica a los
removal effects con una cadena de Markov discreta, y les critican que ignoran la distancia temporal. No dicen nada de
redirección.

Para responder a la pregunta hace falta el PDF (acceso institucional o copia de los autores).

## 3. ¿Hay análisis de sensibilidad del removal effect frente a la redirección?

**No he encontrado ninguno, pero la búsqueda no es concluyente.**

- **Anderl et al. (2014):** no hay sensibilidad. Limitaciones (§3.7): interpretación causal difícil por efectos de
  selección; "we also do not address consumer heterogeneity". La sustitución solo aparece en otro sentido (Tucker 2012:
  anunciantes que sustituyen campañas). Lo único parecido a un análisis de sensibilidad es la estabilidad del removal
  effect entre réplicas de validación cruzada según el orden (Tabla 7): recomiendan orden 2 o 3.
- **Tao et al.:** al quitar eventos, estos desaparecen y pueden arrastrar a los posteriores ("may result in the missing of
  certain subsequent touchpoints"). No hay transferencia a otros canales, y en el texto completo no aparecen "substitut",
  "redirect", "sensitiv" ni "heterogen". Mencionan efectos de arrastre y de desbordamiento (spillover) entre canales
  (Li y Kannan 2014), que son excitación, no sustitución.
- **Zhao et al.:** no hay sensibilidad ni sustitución. En la conclusión mencionan los canales offline y los usuarios
  "leales".
- **Búsquedas web:** solo comentarios de divulgación (la búsqueda de marca convierte gente que habría convertido igual) y
  estudios de sensibilidad al orden de la cadena (Kakalejčík et al., no leído).

**Fuentes que más probablemente lo tocarían y siguen sin leer:** Singal et al. (2022), Dalessandro et al. (2012),
Berman (2018), Danaher y van Heerde (2018, "Delusion in attribution") y Li y Kannan (2014). En el lado empírico,
Blake, Nosko y Tadelis (2015) es la evidencia natural para calibrar ρ y λ en búsqueda de marca. En el lado metodológico,
la sensibilidad en inferencia causal (Rosenbaum, modelo de sensibilidad marginal, Manski) para encuadrar (ρ, λ).

## Consecuencias para el proyecto

1. El Teorema 3 se presenta como observación conocida en sustancia, citando Archak et al. (2010) y Zhao et al. (2018)
   una vez leídos, no como resultado propio.
2. La banda en (ρ, λ) sigue siendo la candidata a aportación, pero su novedad **no está confirmada** mientras no se
   lean Singal et al., Dalessandro et al., Berman y Danaher y van Heerde.
