-- Consultas de la ilustración (ilustracion/recorridos_ga.md). Dos consultas separadas por la línea "-- @@".
-- Solo devuelven agregados: ningún identificador de visitante sale de BigQuery.

-- @@ recorridos
WITH s AS (
  SELECT fullVisitorId AS v, visitNumber AS n, visitStartTime AS t, channelGrouping AS canal,
         IFNULL(totals.transactions, 0) > 0 AS compra
  FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`
  WHERE _TABLE_SUFFIX BETWEEN '20160801' AND '20170801'
),
vis AS (
  SELECT v, MIN(n) AS n_min, MIN(IF(compra, n, NULL)) AS n_compra
  FROM s GROUP BY v
),
rec AS (
  SELECT s.v, STRING_AGG(s.canal, '>' ORDER BY s.n, s.t) AS recorrido, LOGICAL_OR(s.compra) AS convierte
  FROM s JOIN vis USING (v)
  WHERE vis.n_min = 1 AND (vis.n_compra IS NULL OR s.n <= vis.n_compra)
  GROUP BY s.v
)
SELECT recorrido, convierte, COUNT(*) AS visitantes
FROM rec GROUP BY recorrido, convierte

-- @@ diagnostico
WITH s AS (
  SELECT fullVisitorId AS v, visitNumber AS n, IFNULL(totals.transactions, 0) > 0 AS compra
  FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`
  WHERE _TABLE_SUFFIX BETWEEN '20160801' AND '20170801'
),
vis AS (
  SELECT v, MIN(n) AS n_min, MIN(IF(compra, n, NULL)) AS n_compra FROM s GROUP BY v
)
SELECT
  (SELECT COUNT(*) FROM s) AS sesiones,
  (SELECT COUNTIF(compra) FROM s) AS sesiones_con_compra,
  (SELECT COUNT(*) FROM vis) AS visitantes,
  (SELECT COUNTIF(n_min > 1) FROM vis) AS visitantes_censura_izquierda,
  (SELECT COUNT(*) FROM s JOIN vis USING (v)
     WHERE vis.n_min = 1 AND vis.n_compra IS NOT NULL AND s.n > vis.n_compra) AS sesiones_tras_compra
