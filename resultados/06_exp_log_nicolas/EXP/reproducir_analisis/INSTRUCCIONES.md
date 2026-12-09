# Scripts utilizados en la consolidación
Estos scripts reconstruyen ambos informes juntos; requieren los tres respaldos originales, no solo este ZIP. No ejecutan tareas en Google Cloud.

Preparar una carpeta de trabajo con upload/ y output/informes_finales/. Copiar los tres archivos .tar.gz originales dentro de upload/ y los tres scripts dentro de output/informes_finales/. Los nombres exactos están en auditar.py. Instalar Python con numpy, pandas, scipy, matplotlib, rdata y reportlab; el generador PDF utiliza las fuentes DejaVu de Linux.

Ejecutar, en orden:
python3 output/informes_finales/auditar.py
python3 output/informes_finales/analizar.py
python3 output/informes_finales/informes.py

Se generan fuentes/, Consolidado_EXP/ y Consolidado_LOG/. Los archivos CSV incluidos ya están calculados y se pueden abrir sin ejecutar los scripts. El dataset crudo no es necesario para recalcular las curvas guardadas, pero sí para volver a entrenar.
