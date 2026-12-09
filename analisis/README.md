# Análisis

Análisis locales que sostienen el diseño y la lectura de nuestros experimentos. Los scripts de Python los corrimos fuera de este repositorio y tienen rutas absolutas (`/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/...`): para volver a correrlos, cambiar esa ruta por `analisis/`.

| Carpeta | Qué es | Estado |
|---|---|---|
| `7001_eda_ponderacion` | EDA para la ponderación: clientes y bajas por mes, ceros y NA, PSI, validación adversarial, tamaño efectivo, transferencia entre meses (`B14_transferencia.csv`: un modelo por mes de entrenamiento, evaluado en cada mes posterior). Resumen en `resumen.json`, figuras en `figs/` | Terminado. Base del diagnóstico |
| `7002_pesos_similitud` | Pesos por similitud de cada mes con el mes a predecir (esquema "S") y scripts para la VM | **Preparado, no lo corrimos**: no hay corridas `SIM_*` |
| `7003_pesos_tasa` | Cálculo de los pesos por tasa de bajas y diff contra `BF_NUEVO.R`. `BF_TASA.R` y `preparar_tasa.sh` están en `codigo/` | Corrido: `resultados/04_tasa` |
| `7004_analisis_pesos` | Diagnóstico: peso de cada esquema sobre el bloque 202010–202104 contra su resultado; 202106 como mes excepcional; estimación del escalón antes de correrlo | Terminado |
| `7005_ablacion` | Análisis de la ablación en 202104, 202105 y 202106, las 10 variables con quiebre por mes y figuras. El script está en `codigo/7005_ablacion.R` | Terminado |
| `7007_ventana_decision` | Estudio de evento: cómo caen 14 variables en los meses previos a la baja (ventana de decisión del cliente) | Exploratorio, no entró al informe |
| `7008_curvas` | Curvas de ganancia, cortes fijos y resúmenes de las corridas de baseline, lineal, escalón y tasa juntos en tres CSV | Derivado de `resultados/` |

El escalón (`7006_escalon`) no tiene carpeta propia: su `BF_ESCALON.R` y `preparar_escalon.sh` son idénticos a los de `codigo/`.
