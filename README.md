# When is the removal effect causal?

**Estado: en desarrollo (fase 1).**

Markov-chain attribution credits each channel with its *removal effect*: the drop in conversion probability when the
channel is removed from the chain. It is routinely read as "what we would lose without the channel", which is a causal
claim. This project asks when that reading holds, decomposes the error into a **latent-heterogeneity bias** and a
**rerouting bias**, and proposes a **sensitivity band** for the causal effect as a function of the share of customers who reroute.

All data are synthetic or public. No proprietary data are used.

---

La atribución con cadenas de Markov reparte el mérito según el *removal effect*: cuánto cae la probabilidad de conversión
si se quita un canal. Se suele leer como "lo que perderíamos sin el canal", que es una afirmación causal. Este proyecto
estudia cuándo es cierta, separa el error en **sesgo de heterogeneidad** y **sesgo de redirección**, y propone una
**banda de sensibilidad** en función de qué parte de los clientes se redirige a otro canal.

## Reproducir

```bash
pip install -r requirements.txt
python exploracion/juguete.py
pytest
```

Autor: Pablo Antonio García Pastor.
