# Consolidado EXP — 30 de noviembre de 2026

Abrir Informe_integral_EXP.pdf. Incluye metodología, resultados de diez corridas y cien modelos, curvas de ganancia, hiperparámetros, semillas y limitaciones.

- datos_originales/: contenido final conservado sin modificar, con manifiesto original.
- analisis/: tablas completas, métricas recalculadas y curvas (CSV comprimido con gzip).
- figuras/: gráficos para reutilizar.
- reproducir_analisis/: scripts originales y auditoría de integración; leer INSTRUCCIONES.md.
- historico_nickybaranek/: veinte archivos históricos que cambiaron o faltaban en la copia final. Los archivos idénticos no se duplican. Para interpretar resultados usar siempre datos_originales/.

Las referencias de baseline y lineal provienen de la tabla redondeada compartida por el equipo; no se recibieron sus predicciones ni resúmenes originales. No se presentan como resultados auditados.

Se incluyen todos los archivos recibidos de este experimento, no todos los recursos que pudieran seguir en Google Cloud. No están el dataset crudo ni los modelito.txt excluidos durante el respaldo. Los RDS de checkpoints contienen predicciones y contexto, no reemplazan modelos entrenados para predecir sobre datos nuevos.

El inventario SHA256 permite comprobar los archivos entregados. Excluye al propio inventario para evitar una referencia circular.
