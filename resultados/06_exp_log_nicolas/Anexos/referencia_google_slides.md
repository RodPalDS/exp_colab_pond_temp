## Diapositiva 1
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
DMEyF 2026  /  experimentos colaborativos
Ponderación
temporal del
entrenamiento
Resultados de los experimentos, Grupo A
Data Mining en Economía y Finanzas, edición 2026
Maestría en Data Mining y Descubrimiento del Conocimiento, FCEN-UBA
Exposición del 2 de diciembre de 2026


## Diapositiva 2
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
PROBLEMA: #15 — PONDERACIÓN TEMPORAL DEL ENTRENAMIENTO
“¿Conviene ponderar los meses por su cercanía
en el tiempo o por su parecido con el presente?”
Cinco esquemas de pesos por fila sobre el mismo baseline, con las mismas semillas primigenias. El resto del baseline queda igual.
Grupo A:
Nicolás Baranek · Rodrigo Palpa
Grupo B:
Fray Campos · Verónica Monzón
3


## Diapositiva 3
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  01
Hipótesis experimental
Si cada mes pesa según cuánto se parece al presente, el modelo obtiene mayor ganancia, más que ponderando por cercanía en el tiempo y que el baseline.
Así quedó escrita en noviembre. El resultado no la confirma en esa forma: lo que gana es descargarle peso al tramo final del entrenamiento.
COMPARAMOS
Baseline uniforme, tres curvas de recencia, tasa de bajas y un escalón de régimen.
MEDIMOS
Ganancia máxima suavizada en 202106, envíos en el máximo y AUC, con 10 semillas primigenias pareadas.
QUEREMOS SABER
Si ponderar gana, y con qué criterio conviene repartir el peso entre los meses.
01
■ 01 Hipótesis
□ 02
□ 03
□ 04
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
4


## Diapositiva 4
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  02
Bibliografía
REFERENCIA
QUÉ DICE
QUÉ PASÓ CON NUESTRA EVIDENCIA
Shimodaira (2000)
Sugiyama y otros (2007)
Si cambia la distribución, el peso que corrige es cuánto se parece cada dato al período a predecir.
Sostiene el enfoque, pero el parecido que importó fue el de las variables, no el del comportamiento
Cortes, Mansour y Mohri (2010)
Ponderar funciona con pesos acotados; pesos muy desiguales vuelven inestable el modelo.
Confirmada · el esquema más concentrado deja la muestra efectiva en 55 %
Hentschel, Haas y Tian (2018)
El decaimiento exponencial es el estándar para olvidar el pasado de a poco.
No se verificó · las tres curvas de recencia perdieron
Byrd y Lipton (2019)
El efecto de los pesos depende de la regularización y de los hiperparámetros.
Controlado · los hiperparámetros resultaron idénticos al baseline
Gama y otros (2014)
Los métodos que se adaptan al cambio se evalúan respetando el orden del tiempo.
Respetado · se entrena con el pasado y se mide en un mes posterior
□ 01
■ 02 Bibliografía
□ 03
□ 04
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
5


## Diapositiva 5
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  03
Sesgos cognitivos (conflictos de intereses)
SESGO DECLARADO EN NOVIEMBRE
QUÉ DIO LA EVIDENCIA
Por el esfuerzo
Diseñamos los pesos por similitud; nos gustaría que le ganen a la recencia.
No hubo mejora chica que interpretar. Las curvas de recencia perdieron de forma clara y el esquema ganador no es ninguno de los que habíamos diseñado.
Rodrigo
Lo natural es pensar que lo reciente explica mejor el futuro.
Perforado. Los cuatro esquemas que priorizan lo reciente pierden, y el orden es monótono: cuanto más fuerte la recencia, peor el resultado.
Nicolás
La baja se viene construyendo; espero que la trayectoria aporte.
No se puso a prueba como peso. Un estudio de evento posterior mostró que el deterioro es continuo y no marca un punto de quiebre.
La regla de decisión y el margen quedaron fijados antes de ver un solo resultado, como estaba escrito en el plan.
□ 01
□ 02
■ 03 Sesgos
□ 04
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
6


## Diapositiva 6
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  04
Qué corrimos, y en qué se apartó del plan
EN EL PLAN DE NOVIEMBRE
QUÉ PASÓ
Experimento 1 · Recencia
lineal · exponencial · logarítmica
Corrido completo, las tres variantes, 10 semillas primigenias
Experimento 2 · Similitud del estado (S)
Diseñado y codificado, no llegó a correrse
Experimento 3 · Estado más trayectoria (ST)
No corrido
—
Se agregó tasa de bajas, surgido al buscar un criterio que no fuera la recencia
Nombrado en Limitaciones, para Futuros
Se agregó escalón en 202010, surgido del diagnóstico de por qué perdían los demás
Del plan, slide 05: “Pesos escalonados, un escalón en 202010 y una ventana corta sin pesos quedan para Futuros.”
□ 01
□ 02
□ 03
■ 04 Diseño
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
7


## Diapositiva 7
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  04
Cinco esquemas, un solo baseline
ESQUEMA
REGLA DE PESO POR MES
DIRECCIÓN
Lineal
1 + 4u
a lo reciente
Exponencial
5 elevado a u
a lo reciente
Logarítmica
1 + 4·ln(1 + 9u) / ln(10)
a lo reciente
Tasa de bajas
proporcional a la tasa del mes
mixta
Escalón 202010
1 hasta 202009 · 0,16 desde 202010
al bloque viejo
u va de 0 (antiguo) a 1 (reciente). Todos los pesos se reescalan a promedio 1 sobre las filas usadas, por separado en la búsqueda y en el entrenamiento final.
□ 01
□ 02
□ 03
■ 04 Diseño
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
8


## Diapositiva 8
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  04
Peso de cada mes en el entrenamiento
□ 01
□ 02
□ 03
■ 04 Diseño
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
9


## Diapositiva 9
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  04
Por qué el corte va en 202010
□ 01
□ 02
□ 03
■ 04 Diseño
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
10


## Diapositiva 10
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  04
Cómo medimos
01
Mismo corte que el baseline
Se entrena con 201901 a 202104 y se mide en 202106, con la bayesiana completa por semilla y 10 modelos finales por corrida.
02
Semillas pareadas
Cada esquema contra el baseline en la misma semilla. El baseline varía 494,1 ± 6,9 M entre semillas, más que el efecto buscado.
03
Nada más cambia
Verificado por código: campos, undersampling, semillas de búsqueda y final, y consumo de números al azar.
04
Wilcoxon como apoyo
Pareado y corregido por Holm sobre los cinco experimentos. No es garantía de que la mejora se repita en otro mes.
Los pesos no usan etiquetas del futuro: el escalón depende solo del calendario y la tasa de bajas, de meses de entrenamiento.
□ 01
□ 02
□ 03
■ 04 Diseño
□ 05
□ 06
□ 07
□ 08
□ 09
□ 10
11


## Diapositiva 11
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  05
Limitaciones
01 Un solo mes de evaluación. Todo se mide en 202106, y nuestro propio diagnóstico dice que es el único de 19 meses donde los meses viejos entrenan mejor que los recientes.
02 Búsqueda por AUC, evaluación por ganancia. Las dos métricas ordenan los meses de forma casi ortogonal: correlación 0,046.
03 El identificador del cliente está entre los predictores. numero_de_cliente y foto_mes quedaron dentro de las 762 columnas, y el primero encabeza la importancia.
04 Potencia y corridas perdidas. La ablación es de 5 semillas y dos corridas del escalón se cayeron por preemption de máquinas spot.
05 El corte 202010 no se optimizó. Se tomó del EDA de calidad de datos y se usó tal cual, sin probar otros meses ni otros valores de peso.
La ventaja del escalón podría no sostenerse en agosto. Es la crítica que le haríamos a este trabajo.
□ 01
□ 02
□ 03
□ 04
■ 05 Limitaciones
□ 06
□ 07
□ 08
□ 09
□ 10
12


## Diapositiva 12
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Los cinco esquemas contra el baseline
ESQUEMA
n
GANANCIA MEDIANA
MEDIA ± SD
DIF. VS BASELINE
GANA
ENVÍOS
Baseline
10
493,70 M
494,12 ± 6,94
—
—
12.216
Escalón 202010
10
503,76 M
503,39 ± 5,26
+10,26 M
9/10
12.161
Tasa de bajas
9
492,63 M
492,01 ± 6,84
−1,90 M
1/9
12.315
Logarítmica
10
490,59 M
490,82 ± 6,22
−3,40 M
1/10
12.636
Lineal
9
489,90 M
489,36 ± 7,02
−4,14 M
0/9
12.604
Exponencial
10
488,24 M
487,79 ± 6,05
−6,53 M
0/10
12.833
Ganancia máxima suavizada en 202106, ventana 1001. La diferencia es la mediana de las diferencias pareadas por semilla, no la resta de medianas. Envíos: mediana del brazo.
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
13


## Diapositiva 13
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Ganancia por semilla en los seis brazos
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
14


## Diapositiva 14
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Diferencia pareada, semilla por semilla
Cada punto es una semilla primigenia; la barra vertical es la mediana. A la derecha, en cuántas semillas superó al baseline.
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
15


## Diapositiva 15
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Ganancia contra cantidad de envíos
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
16


## Diapositiva 16
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Wilcoxon pareado
HIPÓTESIS EVALUADA
n
p BILATERAL
p UNILATERAL
p HOLM
CONCLUSIÓN
Escalón > baseline
10
0,0039
0,0020
0,0156
Supera al baseline
Tasa de bajas > baseline
9
0,0078
0,9980
0,0156
Queda por debajo
Logarítmica > baseline
10
0,0098
0,9971
0,0098
Queda por debajo
Lineal > baseline
9
0,0039
1,0000
0,0117
Queda por debajo
Exponencial > baseline
10
0,0020
1,0000
0,0098
Queda por debajo
Corrección de Holm sobre las cinco comparaciones. El p bilateral bajo de los cuatro que pierden indica que la diferencia tampoco es ruido: pierden de forma consistente.
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
17


## Diapositiva 17
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Las diez variables de la ablación
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
18


## Diapositiva 18
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  06
Ablación: borrar las variables con quiebre
QUÉ SE BORRA DEL DATASET
ESCALÓN − BASELINE
EFECTO DE BORRAR,
SOBRE EL BASELINE SOLO
Nada · referencia
+8,62 M  5/5
—
Las 10 variables
+2,40 M  3/5
+5,76 M  4/5
Solo el grupo 1 · internet, tmobile_app, cmobile_app_trx
+2,59 M  2/2
+13,35 M  2/2
Solo el grupo 2 · Visa_fultimo_cierre, Master_fultimo_cierre
+12,09 M  4/5
−0,49 M  2/5
Son dos comparaciones distintas. La primera columna enfrenta escalón y baseline sobre el mismo dataset, el de esa fila. La segunda compara el baseline consigo mismo, con y sin esas variables. Pipeline corto, 202106, 5 semillas pareadas; la corrida del grupo 1 alcanzó solo 2 antes de que se apagara la VM.
□ 01
□ 02
□ 03
□ 04
□ 05
■ 06 Resultados
□ 07
□ 08
□ 09
□ 10
19


## Diapositiva 19
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  07
Discusión de los resultados
resultados ↔ hipótesis
Queda refutada
Ponderar por cercanía temporal empeora, y de manera ordenada: cuanto más fuerte la recencia, peor. Lo que gana va en la dirección contraria.
familia ↔ familia
No era la ponderación
La ventaja del escalón cae de +8,6 a +2,4 M al borrar las variables con quiebre. Borrarlas rinde más que ponderar y es más directo.
problema ↔ otros problemas
Coincide con selección de meses
Ese grupo llegó a +11,20 M descartando meses. Dos caminos distintos, el mismo orden de mejora, y los dos apuntan al tramo 2020.
El diagnóstico explica los cinco resultados con un solo factor: cuánto peso recibe el bloque que arranca en 202010. Su correlación con la diferencia observada es −0,96, y un placebo con la misma muestra efectiva y sin efecto descarta que sea regularización.
□ 01
□ 02
□ 03
□ 04
□ 05
□ 06
■ 07 Discusión
□ 08
□ 09
□ 10
20


## Diapositiva 20
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  08
Conclusiones
01 La recencia no ayuda: molesta. Cuatro esquemas que priorizan los meses recientes pierden, de forma ordenada y consistente.
02 Un solo factor explica los cinco resultados. El peso que recibe el bloque que arranca en 202010, con correlación −0,96.
03 La ponderación estaba arreglando un problema de datos. Borrar tres variables rinde +5,76 M por sí solo, y después el escalón casi no agrega.
04 El mismo peso se consigue sin tirar media muestra. Un escalón llega al mismo 6 % del bloque con 81 % de muestra efectiva, contra 55 %.
05 Un esquema de pesos puede ganar por la razón equivocada. Lo revelaron el placebo y la ablación, que buscaban explicar y no ganar.
□ 01
□ 02
□ 03
□ 04
□ 05
□ 06
□ 07
■ 08 Conclusiones
□ 09
□ 10
21


## Diapositiva 21
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  08
El costo de concentrar el peso
Tamaño efectivo de Kish sobre las filas ponderadas. Hacia la izquierda, menos peso al bloque con el quiebre; hacia arriba, menos información desperdiciada.
□ 01
□ 02
□ 03
□ 04
□ 05
□ 06
□ 07
■ 08 Conclusiones
□ 09
□ 10
22


## Diapositiva 22
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  09
Futuros problemas y experimentos
NUEVAS PREGUNTAS
EXTENSIONES
¿Por qué 202106 es excepcional?
Único de 19 meses donde lo viejo entrena mejor.
Repetir en 202104 y 202105. Sin eso no sabemos si el escalón es un hallazgo o una propiedad de junio.
¿Por qué AUC y ganancia ordenan al revés?
Correlación 0,046 entre ambas.
Optimizar la bayesiana por ganancia y ver si los esquemas de recencia cambian de signo.
¿Conviene corregir el dato en vez de ponderar?
Imputar en lugar de borrar, y cruzarlo con el problema de variables rotas, que ataca lo mismo por otro lado.
¿El deterioro del cliente sirve como peso?
La caída es continua y no marca una fecha.
Ponderar por distancia a la baja: subirle el peso a los CONTINUA de clientes que se van en 3 a 8 meses.
□ 01
□ 02
□ 03
□ 04
□ 05
□ 06
□ 07
□ 08
■ 09 Futuros
□ 10
23


## Diapositiva 23
Data Mining en Economía y Finanzas 2026   /   Experimentos colaborativos 2026
Ponderación temporal · Grupo A  /  10
Anexo: material para replicar
01
Código
BF_ESCALON.R y 7005_ablacion.R, el lanzador derivado del baseline, y el diff contra BF_NUEVO.R que muestra que lo único que cambia son los pesos.
02
Cómo correrlo
Partiendo del dataset de la competencia: preparar, lanzar por semilla y recoger resultados del bucket.
03
Salidas originales
resumen.csv de cada corrida, resultados de la ablación, pesos por mes aplicados y la tabla consolidada por semilla.
04
Evidencia del corte
EDA de calidad de datos: porcentaje de ceros por mes y validación adversarial que fija el quiebre en 202010.
github / familia_de_experimentos  ·  [completar con el link del repositorio]
□ 01
□ 02
□ 03
□ 04
□ 05
□ 06
□ 07
□ 08
□ 09
■ 10 Anexo
24

