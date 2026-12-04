# Predicciones registradas

Cada predicción se escribe aquí **y se hace commit antes de ejecutar** la simulación correspondiente.
La fecha del commit es el registro. Es un autorregistro con fecha, no un registro externo.
Las predicciones fallidas se mantienen y se reportan.

Un fichero JSON por lote, p. ej. `prediccion_01_heterogeneidad.json`:

```json
{
  "id": "P01",
  "fecha": "AAAA-MM-DD",
  "escenario": "simulacion/escenarios.py::heterogeneidad_k2",
  "prediccion": "El sesgo de heterogeneidad del canal B es 0 cuando ... y crece con ...",
  "criterio_de_acierto": "Signo correcto en los 20 escenarios y |sesgo| < 1e-10 cuando se cumple la condición",
  "razonamiento": "Por qué esperamos esto (una o dos frases).",
  "resultado": null,
  "acierto": null,
  "fichero_resultados": null
}
```

Después de ejecutar se rellenan `resultado`, `acierto` y `fichero_resultados` en un commit **posterior**, sin tocar el resto.
