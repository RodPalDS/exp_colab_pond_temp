# Exponencial y logarítmica — adaptación de BF_LINEAL.R
Estado: preparado para validación en la VM; no se ejecutó R en el entorno de preparación ni se iniciaron entrenamientos.

Fuente: BF_LINEAL.R y config_lineal.yaml recibidos el 26/11/2026. Los diff muestran cada modificación.

Se conservan meses, semillas, muestreo, hiperparámetros, selección de modelo, métrica y aplicación de pesos en búsqueda y entrenamiento final. Validación sin pesos. Promedio de pesos por fila igual a 1, calculado después del muestreo en cada etapa, igual que Rodrigo.

Con u entre 0 (mes más antiguo) y 1 (más reciente):
- Exponencial: w = 5^u.
- Logarítmica: w = 1 + 4 log(1+9u)/log(10).
- Referencia de Rodrigo: w = 1 + 4u.

El 9 es una elección de curvatura fijada para esta propuesta, no un parámetro de Rodrigo ni optimizado sobre junio. Las tres curvas tienen extremos relativos 1 y 5; eso no iguala toda su distribución ni el tamaño muestral efectivo.

Después se divide w por su promedio sobre las filas seleccionadas. Los pesos absolutos normalizados no son 1 y 5; su razón es 5.

Cambios operativos: nombres EXP/LOG y notificaciones deshabilitadas para no enviar avisos a Rodrigo. No se reutilizan búsquedas de otros métodos. Este paquete no incluye un lanzador ni crea recursos de nube. Los configs conservan semillas de plantilla, deben generarse para cada corrida antes de entrenar.

Verificación en VM: Rscript verificar.R (solo sintaxis y fórmulas; no entrena). Después se requiere prueba de integración con LightGBM y preparar el lanzador de 20 corridas. Conservar julio y agosto en el crudo para etiquetar junio; el script recorta posteriormente.
