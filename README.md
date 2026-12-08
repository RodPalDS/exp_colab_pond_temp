# DMEyF 2026 · Experimentos colaborativos · Grupo A

Ponderación temporal del entrenamiento (Rodrigo Palpa y Nicolás Baranek).
Datos: `competencia_02`, entrenamiento 201901–202104, prueba **202106**. LightGBM, ensamble de 10 modelos por semilla primigenia.
Ganancia: +1.072.500 por BAJA+2 contactado, −27.500 por cualquier otro contacto; máximo de la curva suavizada (media móvil de 1.001).

Este repositorio junta en un solo lugar lo que estaba repartido en dos cuentas de Google Cloud (cuenta 1 y cuenta 2) más lo que entregó Nicolás.

## Resultados (ganancia máxima en 202106, millones)

| Experimento | Carpeta | Semillas completas | Media | Mediana | Dif. media vs. baseline | Gana al baseline | Wilcoxon p |
|---|---|---|---|---|---|---|---|
| Baseline (sin pesos) | `resultados/01_baseline` | 10 | 494,12 | 493,70 | — | — | — |
| Lineal (1 → 5) | `resultados/02_lineal` | 9 | 489,36 | 489,90 | −4,89 | 0/9 | 0,004 |
| Escalón 202010 (0,16) | `resultados/03_escalon` | 10 | 503,39 | 503,76 | **+9,27** | **9/10** | 0,004 |
| Tasa proporcional | `resultados/04_tasa` | 9 | 492,01 | 492,63 | −2,24 | 1/9 | 0,008 |
| Exponencial (Nicolás) | `resultados/06_exp_log_nicolas` | 10* | 487,80 | 488,23 | −6,32 | 0/10 | 0,002 |
| Logarítmica (Nicolás) | `resultados/06_exp_log_nicolas` | 10* | 490,83 | 490,61 | −3,29 | 1/10 | 0,010 |

\* EXP y LOG salen de los `resumen.csv` originales de Nicolás (`resultados/06_exp_log_nicolas/EXP` y `LOG`).
Wilcoxon bilateral exacto sobre las diferencias pareadas por semilla contra el baseline, sin corrección por comparaciones múltiples.
Detalle por semilla: `resumen/resultados_por_semilla.csv`. Totales: `resumen/resumen_por_experimento.csv`.

Semillas: 100267, 355049, 571369, 103651, 700103, 100613, 101611, 849571, 655531, 102481.

## Informe

`ponderacion_temporal_grupoA.ipynb` es el resumen de todo el trabajo: hipótesis, diagnóstico, escalón, resultados y ablación. Se ejecuta desde la raíz del repositorio, lee todos sus números de `resultados/` y guarda los gráficos en `figuras/`.

## Estructura

```
ponderacion_temporal_grupoA.ipynb   informe del grupo (lee de resultados/)
figuras/                     gráficos que genera el notebook
analisis/                    EDA, diagnóstico y análisis previos de Rodrigo (7001–7008, ver su README)
codigo/                      scripts R, configs y lanzadores (unión de las dos cuentas)
  versiones_anteriores/      7005_ablacion.R de la cuenta 1 (antes de agregar SIN_ROTAS y GRUPO)
resultados/
  01_baseline/               BFN_<semilla>  (+ BASE_571369: primera corrida del baseline, 7/11)
  02_lineal/                 LIN_<semilla>
  03_escalon/                ESC_<semilla>
  04_tasa/                   TAS_<semilla>
  05_ablacion/               ABL_<mes>[_variante]
  06_exp_log_nicolas/        EXP/ y LOG/ por semilla, Anexos, informe PDF y resumen consolidado
resumen/                     tablas consolidadas
logs/corrida.log             log operativo de la cuenta 1
```

Cada carpeta de corrida tiene `resumen.csv`, `curva_ganancia.csv`, `ganancia_por_envios.csv`, `tabla_referencia_cortes_fijos.csv`, `BO_log.txt`, config YAML, log, bitácora, pesos por mes, importancia de variables y tiempos.

## Ablación (`resultados/05_ablacion`, 5 semillas: 355049, 571369, 655531, 700103, 849571)

| Carpeta | Qué es | Brazos |
|---|---|---|
| `ABL_202104`, `ABL_202105`, `ABL_202106` | mismos brazos evaluados en tres meses de prueba | uniforme, drogaB, escalón, control |
| `ABL_202106_sinrotas` | quitando las 10 variables "rotas" (`GRUPO=todos`) | uniforme, escalón |
| `ABL_202106_sinrotas1` | quitando solo el grupo 1 (internet, tmobile_app, cmobile_app_trx); **solo 2 semillas, sin resultados_ensamble** | uniforme, escalón |
| `ABL_202106_sinrotas2` | quitando solo el grupo 2 (Visa/Master_fultimo_cierre) | uniforme, escalón |
| `ABL_202106_drogaB` | sin las 10 variables, agregando el brazo drogaB | uniforme, drogaB, escalón |

Ganancias de los ensambles: `resumen/ablacion_ensambles.csv`. Los grupos de variables están definidos en `codigo/7005_ablacion.R`.

## Ablación en otros meses

En 202104 y 202105, el escalón y la exponencial invertida pierden contra el baseline en 4 de 5 semillas (pipeline corto). La ventaja que muestran en 202106 no se repite fuera de junio. Detalle en el notebook, sección "6 bis".

## Corridas incompletas (se dejan como evidencia y no se cuentan)

- `02_lineal/LIN_101611`: cortada en el entrenamiento final (iteración 6 de 10), sin `resumen.csv`.
- `04_tasa/TAS_100613`: cortada en el entrenamiento final (iteración 9 de 10), sin `resumen.csv`.

## Qué se ordenó al juntar las dos cuentas

- El código repetido en ambas cuentas era idéntico y quedó una sola vez. `7005_ablacion.R` era distinto: quedó la versión de la cuenta 2, la más nueva, y la anterior va en `codigo/versiones_anteriores/`.
- `ABL_202106_backup` era una copia idéntica de `ABL_202106` y no se incluyó.
- Escalón y tasa estaban repartidos entre las dos cuentas (6 + 4 semillas) y no había semillas repetidas.

## EXP y LOG (Nicolás)

`resultados/06_exp_log_nicolas/` tiene la entrega completa de Nicolás, sin los archivos pesados:

- `EXP/EXP_<semilla>` y `LOG/LOG_<semilla>`: una carpeta por semilla igual que el resto (resumen, curva, BO_log, config, R ejecutado, logs, pesos, importancia).
- `EXP/` y `LOG/` también traen su informe integral, `analisis/`, `figuras/`, `reproducir_analisis/` y el manifiesto. `EXP/historico_nickybaranek` guarda los archivos de la cuenta anterior que cambiaron.
- `Anexos/`: cuadros, figuras, código con diffs y `recalcular_cuadros.py`.
- `resumen_consolidado_EXP_LOG.csv`, el informe PDF y las curvas promedio.
- `codigo_preparado_v2/`: la versión previa del código, del 26/11 (no es la que corrió).

**No se incluyen** las probabilidades y los checkpoints (`.rds`, unos 420 MB), los `curva_verificada_*.csv.gz` (repiten `curva_ganancia.csv`) ni los `Rplots.pdf`. Están en los zips originales de Nicolás. Por eso `SHA256SUMS` y `MANIFIESTO.json` listan archivos que acá no están.

## Observación

En la semilla 655531, el baseline (`BFN_655531`) eligió otros hiperparámetros (3200 iteraciones, 1454 hojas) que lineal, escalón, tasa, EXP y LOG (3273 iteraciones, 1471 hojas). En las otras nueve semillas son los mismos. En esa semilla, la comparación no aísla solo el efecto del peso.

## Lo que no está en el repositorio

El dataset crudo y los modelos entrenados.
