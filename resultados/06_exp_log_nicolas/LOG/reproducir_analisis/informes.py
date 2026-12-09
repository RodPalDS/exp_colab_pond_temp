from pathlib import Path
import json,datetime,shutil,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from zoneinfo import ZoneInfo
R=Path(__file__).resolve().parent
AUD=json.loads((R/'auditoria.json').read_text());S=[100267,355049,571369,103651,700103,100613,101611,849571,655531,102481]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',font));pdfmetrics.registerFont(TTFont('DVB',bold))
ST=getSampleStyleSheet();ST.add(ParagraphStyle(name='BodyX',fontName='DV',fontSize=9.5,leading=13,spaceAfter=8));ST.add(ParagraphStyle(name='TitleX',fontName='DVB',fontSize=23,leading=28,spaceAfter=14));ST.add(ParagraphStyle(name='H1X',fontName='DVB',fontSize=16,leading=20,spaceAfter=12));ST.add(ParagraphStyle(name='H2X',fontName='DVB',fontSize=11,leading=15,spaceAfter=8));ST.add(ParagraphStyle(name='SmallX',fontName='DV',fontSize=8,leading=11,spaceAfter=6));ST.add(ParagraphStyle(name='CellX',fontName='DV',fontSize=8,leading=11));ST.add(ParagraphStyle(name='HeadX',fontName='DVB',fontSize=8,leading=11,textColor=colors.white))
W=495
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def num(x,n=2):return f'{x:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')
def integer(x):return f'{int(x):,}'.replace(',','.')
def para(s,style='BodyX'):return Paragraph(s,ST[style])
def table(headers,rows,widths=None,font=8):
 data=[[Paragraph(str(x),ST['HeadX']) for x in headers]]+[[Paragraph(str(x),ST['CellX']) for x in row] for row in rows]
 t=Table(data,colWidths=widths or [W/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#25384b')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#D9D9D9')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f4f6')]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),3.5),('BOTTOMPADDING',(0,0),(-1,-1),3.5)]))
 return t

def footer(c,doc):
 c.saveState();c.setFont('DV',8);c.setFillColor(colors.HexColor('#55616c'));c.drawString(50,25,'DMEyF | Ponderación temporal | Consolidado al 30 de noviembre de 2026');c.drawRightString(545,25,str(doc.page));c.restoreState()

for typ in ['EXP','LOG']:
 dst=R/f'Consolidado_{typ}';a=dst/'analisis';fig=dst/'figuras';fig.mkdir(exist_ok=True)
 df=pd.read_csv(a/'resumen_consolidado.csv').set_index('primigenia').loc[S].reset_index();stat=json.loads((a/'estadisticas.json').read_text());times=pd.read_csv(a/'semillas_secundarias_y_tiempos_100.csv');bo=pd.read_csv(a/'evaluaciones_BO_120.csv');weights=pd.read_csv(a/'pesos_por_mes_todas_las_corridas.csv');imp=pd.read_csv(a/'importancias_declaradas.csv')
 curves={s:pd.read_csv(a/f'curva_verificada_{s}.csv.gz') for s in S}
 # Seed-level full curves, fixed limits for comparability.
 f,axes=plt.subplots(5,2,figsize=(9,11.4),sharex=True,sharey=True)
 for ax,s in zip(axes.flat,S):
  c=curves[s];ix=(c.pos>=6000)&(c.pos<=18000);c=c.loc[ix].iloc[::10];ax.plot(c.pos,c.ganancia_acumulada/1e6,color='#afbac3',lw=.5,label='Cruda');ax.plot(c.pos,c.ganancia_suavizada_1001/1e6,color='#116b79',lw=1.3,label='Suavizada 1001');r=df[df.primigenia==s].iloc[0];ax.scatter([r.envios_en_el_maximo],[r.ganancia_M],s=16,color='#bd6033',zorder=5);ax.set_title(f'{typ} {s}  |  {r.ganancia_M:.2f} M',fontsize=10);ax.grid(alpha=.15);ax.set_ylim(350,520)
 for ax in axes[-1]:ax.set_xlabel('Contactos')
 for ax in axes[:,0]:ax.set_ylabel('Ganancia M')
 axes[0,0].legend(fontsize=7,loc='lower right');f.tight_layout();f.savefig(fig/'curvas_por_semilla.png',dpi=160);plt.close(f)
 # Shape weights normalized over actual training rows, average over seeds.
 f,ax=plt.subplots(figsize=(8,3.0))
 for t,color in [('EXP','#b86734'),('LOG','#116b79')]:
  w=pd.read_csv(R/f'Consolidado_{t}/analisis/pesos_por_mes_todas_las_corridas.csv');g=w[w.etapa=='final'].groupby('foto_mes').peso.mean();ax.plot(range(len(g)),g.values,label=t,color=color,lw=2)
 ax.set_xticks([0,6,12,18,24,27],['ene 2019','jul 2019','ene 2020','jul 2020','ene 2021','abr 2021']);ax.set_ylabel('Peso normalizado');ax.legend();ax.grid(alpha=.2);f.tight_layout();f.savefig(fig/'pesos.png',dpi=170);plt.close(f)
 # Mean of independent gain curves at same contact count, not an ensemble of 100 models.
 f,ax=plt.subplots(figsize=(8,3.0))
 for t,color in [('EXP','#b86734'),('LOG','#116b79')]:
  cs=[pd.read_csv(R/f'Consolidado_{t}/analisis/curva_verificada_{s}.csv.gz',usecols=['pos','ganancia_suavizada_1001']) for s in S]
  mean=np.mean([c.ganancia_suavizada_1001.values for c in cs],axis=0);x=cs[0].pos.values;ix=(x>=6000)&(x<=18000);ax.plot(x[ix][::10],mean[ix][::10]/1e6,label=t,color=color,lw=2)
 ax.set_xlabel('Contactos');ax.set_ylabel('Ganancia suavizada media M');ax.legend();ax.grid(alpha=.2);f.tight_layout();f.savefig(fig/'curvas_medias.png',dpi=170);plt.close(f)
 story=[]
 def P(s,style='BodyX'):story.append(para(s,style))
 def H(s):P(s,'H1X')
 def page():story.append(PageBreak())
 label='exponencial' if typ=='EXP' else 'logarítmica'
 P('Ponderación temporal '+label,'TitleX');P('Informe integral del experimento '+typ,'H2X');P('Nicky Baranek | Experimentos colaborativos DMEyF | 30 de noviembre de 2026','SmallX')
 P(f'<b>Resultado principal.</b> Las diez corridas están completas. La ganancia máxima suavizada media es <b>{num(stat["mean_gain_M"])} M</b>. Frente a la referencia de baseline del equipo, la diferencia media es <b>{num(stat["mean_delta_baseline_M"])} M ({num(stat["delta_pct"])}%)</b>. '+('EXP queda por debajo en las diez semillas.' if typ=='EXP' else 'LOG queda por debajo en nueve semillas y mejora en 849571.'))
 P('LOG supera a EXP en las diez semillas, con una mejora media de 3,03 M. Bajo este diseño, dar más peso al pasado reciente no mejoró la referencia del baseline en promedio. Esto no prueba que la recencia sea inútil en otros períodos, tasas o diseños.')
 story.append(table(['Indicador','Resultado'],[['Corridas / modelos finales','10 / 100'],['Clientes del test junio 2021','164.114'],['Clientes con recompensa positiva BAJA+2','1.098'],['Ganancia media a 12.000 contactos',num(stat['mean_fixed_12000_M'])+' M'],['Desvío entre máximos suavizados',num(stat['sd_gain_M'])+' M'],['AUC media en junio',num(stat['mean_auc'],6)]],[285,210]));story.append(Spacer(1,14))
 P('Resultados de los diez ensambles','H2X')
 story.append(table(['Primigenia','Baseline M*',typ+' M','Diferencia M*','Contactos'],[[s,num(df.loc[df.primigenia==s,'baseline_M_aprox'].iloc[0],1),num(df.loc[df.primigenia==s,'ganancia_M'].iloc[0]),num(df.loc[df.primigenia==s,'delta_baseline_M_aprox'].iloc[0]),integer(df.loc[df.primigenia==s,'envios_en_el_maximo'].iloc[0])] for s in S],[85,95,95,115,105]))
 P('* Baseline transcripto de la tabla del compañero, redondeado a 0,1 M. Las diferencias son aproximadas. No se recibieron sus predicciones ni curvas para auditar la equivalencia completa de la métrica. M significa millones de unidades monetarias del criterio de evaluación, no USD ni ingresos comerciales observados.','SmallX')
 page();H('Diseño y definición de la ponderación')
 P('La unidad de réplica es la semilla primigenia: cada una determina partición y undersampling, y genera diez semillas secundarias. Cada resultado corresponde al promedio de probabilidades de esos diez modelos. Las diez primigenias evalúan el mismo mes futuro, no diez muestras temporales independientes.')
 story.append(table(['Componente','Configuración ejecutada'],[['Entrenamiento final','Enero 2019 a abril 2021, 28 meses'],['Validación de optimización','Split aleatorio estratificado 70/30 dentro de los meses de entrenamiento'],['Evaluación fuera de tiempo','Junio 2021'],['Muestreo','10% de CONTINUA; se conservan BAJA+1 y BAJA+2'],['Objetivo / AUC','Binario: BAJA+1 o BAJA+2 frente a CONTINUA'],['Ganancia por contacto','+1.072.500 si BAJA+2; -27.500 en los demás casos'],['Predictores','762 columnas; variables actuales y lags/deltas 1 y 2'],['Producción','10 modelos por primigenia, promedio simple de probabilidades']],[155,340]));story.append(Spacer(1,10))
 P('Sea p la posición del mes de entrenamiento, entre 0 (enero 2019) y 1 (abril 2021). '+('EXP usa w bruto = 5 elevado a p.' if typ=='EXP' else 'LOG usa w bruto = 1 + 4 × log(1 + 9p) / log(10).')+' En ambos casos el peso relativo del último mes es cinco veces el del primero. Se divide por el promedio sobre las filas seleccionadas, por separado en búsqueda y entrenamiento final.')
 story.append(Image(str(fig/'pesos.png'),width=W,height=186))
 P('La normalización conserva el peso medio en 1, pero no el tamaño efectivo de muestra. Con N efectivo = (suma de pesos)² / suma de pesos², el cociente N efectivo/N ronda '+('0,826 en EXP' if typ=='EXP' else '0,927 en LOG')+'. Es una descripción de la concentración de pesos, no un cálculo completo de incertidumbre con clientes repetidos.','SmallX')
 P('Advertencia de implementación: aunque el YAML declara validate = abril 2021, el código ejecutado usa fold == 2 del split 70/30. Además, numero_de_cliente y foto_mes quedaron dentro de los 762 predictores; la lista campos_excluidos se aplicó al armado de lags, no a la selección final.','SmallX')
 page();H('Curvas de ganancia por semilla primigenia')
 P('Gris: ganancia acumulada cruda. Color: promedio móvil centrado de 1001 posiciones. Punto: máximo suavizado. Todas las figuras usan la misma escala. Los CSV anexos conservan los 164.114 contactos, no solo el rango mostrado.','SmallX')
 story.append(Image(str(fig/'curvas_por_semilla.png'),width=W,height=627))
 page();H('Ganancia por cantidad de contactos')
 P('Estos cortes permiten comparar las diez corridas con la misma cantidad de envíos. No equivalen a elegir el máximo específico de cada corrida. La desviación refleja variabilidad entre primigenias sobre el mismo test.')
 rows=[]
 for k in range(9000,15001,500):
  v=df[f'ganancia_{k}_M'];rows.append([integer(k),num(v.mean()),num(v.std()),num(v.min()),num(v.max())])
 story.append(table(['Contactos','Media M','Desvío M','Mínimo M','Máximo M'],rows,[95,100,100,100,100]));story.append(Spacer(1,12))
 story.append(Image(str(fig/'curvas_medias.png'),width=W,height=186))
 P('La figura promedia curvas de los diez ensambles a igual corte. No es una predicción de un nuevo ensamble de cien modelos. El máximo suavizado y su corte se eligieron observando junio: son resultados retrospectivos, no una política de contactos validada previamente.','SmallX')
 page();H('Optimización e hiperparámetros')
 P('<b>Se registraron doce evaluaciones por primigenia, 120 en total.</b> La configuración tiene init = 12 e iteraciones = 0: se evaluó el diseño inicial de tres hiperparámetros; no hubo doce iteraciones adaptativas posteriores. Las recuperaciones reutilizaron pruebas guardadas. Se seleccionó la mayor AUC de validación.')
 rows=[]
 for _,r in df.iterrows():rows.append([int(r.primigenia),int(r.num_iterations),int(r.num_leaves),num(r.min_sum_hessian_in_leaf,6),num(r.auc_validacion_BO,6),num(r.auc_202106,6)])
 story.append(table(['Primigenia','Árboles','Hojas','Hessian mín.','AUC valid.','AUC junio'],rows,[80,65,60,100,95,95]));story.append(Spacer(1,12))
 P('Rangos y parámetros comunes','H2X')
 P('Rangos evaluados: num_iterations 64–4096; num_leaves 16–2048; min_sum_hessian_in_leaf 0,000001–0,1. Parámetros fijos principales: learning_rate 0,005; feature_fraction 0,50; feature_fraction_bynode 0,20; max_bin 31; min_data_in_leaf 0; sin early stopping; objective binary; metric auc; deterministic TRUE; force_row_wise TRUE.')
 P('Las doce combinaciones candidatas coinciden entre EXP y LOG para cada primigenia. También coinciden los hiperparámetros ganadores de ambas variantes en las diez primigenias. Las AUC de evaluación son distintas: esto es compatible con las ponderaciones diferentes, no implica haber copiado las métricas de un experimento al otro.')
 P('Importancia de variables','H2X')
 g=imp.groupby('Feature').Frequency_prom.mean().sort_values(ascending=False).head(10)
 story.append(table(['Variable','Frecuencia relativa media'],[[x,num(v*100,3)+'%'] for x,v in g.items()],[340,155]))
 P('Se usa Frequency_prom, normalizada por corrida, para evitar mezclar Gain con el fallback por frecuencia de splits utilizado en modelos demasiado grandes. Gain/Cover tienen faltantes: no se rellenan con ceros. Estas importancias no prueban causalidad; el ID de cliente aparece entre los predictores.','SmallX')
 page();H('Las cien semillas de producción')
 P('Mismo generador L’Ecuyer-CMRG, primos entre 100.000 y 1.000.000, diez secundarios por primigenia. Se verificó que la secuencia coincide entre EXP y LOG para las diez corridas. Cada columna indica el orden del modelo dentro del ensamble.')
 for start,end in [(1,5),(6,10)]:
  P(f'Modelos {start} a {end}','H2X')
  rows=[]
  for s in S:
   t=times[times.primigenia==s].sort_values('orden');rows.append([s]+[str(int(t.iloc[j-1].semilla)) for j in range(start,end+1)])
  story.append(table(['Primigenia']+[str(j) for j in range(start,end+1)],rows,[85,82,82,82,82,82]));story.append(Spacer(1,16))
 P('El anexo resultados_modelos_individuales_100.csv incorpora tiempos registrados, ganancia a 12.000 contactos y máximo crudo/suavizado de cada modelo. Se reconstruyó el vector de recompensas por fila a partir del ranking del ensamble y se verificó que coincide en las veinte corridas antes de calcular esas métricas.','SmallX')
 page();H('Integración de respaldos y ejecución')
 if typ=='EXP':
  P('Se consolidó la cuenta original nickybaranek@gmail.com (proj-uba-261005155629579) con la recuperación en nickybaraexp@gmail.com (project-556c521b-a9a0-42fd-b0c). El respaldo original conserva seis corridas completas; las cuatro restantes se finalizaron en la cuenta nueva.')
  P('El manifiesto original de 212 archivos y los 283 archivos del respaldo final pasaron SHA256. Comparando todos los archivos de ambas carpetas: 194 son idénticos; 19 cambiaron (incluido el manifiesto); maquinas.json solo estaba en el respaldo viejo; 71 aparecen solo en el final. Se conserva el final como versión canónica y los 20 archivos históricos no idénticos o ausentes en historico_nickybaranek. Los seis resúmenes originales completos permanecen idénticos.')
 else:
  P('Las diez corridas LOG corresponden a nickybaralog@gmail.com, proyecto project-a0cb3a50-d0cb-4bc5-bb9. No se mezclan archivos EXP de nickybaranek en los resultados LOG. El respaldo final contiene y verifica 295 archivos, incluidos los cierres de las cuatro recuperaciones.')
  P('La recuperación finalizó 100613, 102481, 101611 y 849571; el resto de las corridas ya había terminado. Los diez estados de VM del manifiesto final son TERMINATED. Los archivos de errores previos quedan preservados como historia y no invalidan por sí mismos un resultado final que pasó las comprobaciones.')
 P('Incidentes y tratamiento','H2X')
 P('Hubo interrupciones Spot, cortes de tiempo, restricciones de cuota y agotamiento de crédito en la cuenta EXP original. Se incorporaron checkpoints por modelo y recuperación de BO. El chequeo identical del objeto completo falló por atributos internos de data.table; se corrigió normalizando listas. Los errores históricos se conservan. También se desactivó el escritorio remoto que competía por CPU. Estos cambios son operativos; no representan nuevos tratamientos científicos.')
 rows=[]
 for _,r in df.iterrows():
  tm=datetime.datetime.fromisoformat(r.cierre_UTC).astimezone(ZoneInfo('America/Argentina/Buenos_Aires'))
  rows.append([int(r.primigenia),tm.strftime('%d/%m %H:%M'),num(r.minutos_modelos_registrados/60,2),str(int(r.checkpoints))+'/10'])
 story.append(table(['Primigenia','Cierre Argentina','Horas registradas*','Checkpoints'],rows,[100,140,145,110]));story.append(Spacer(1,10))
 P(f'* Suma de tiempos de los diez modelos finales: {num(stat["sum_model_hours_logged"],2)} horas para todo {typ}. No son horas calendario, vCPU-horas ni costo facturado. Pueden incluir cálculo de importancia/predicción y no cubren todos los intentos fallidos, BO, instalación o tiempos detenidos. Las corridas antiguas sin checkpoints conservan sus diez columnas de probabilidades.','SmallX')
 P('No se dispone de un detalle de facturación que permita atribuir un costo real completo al experimento. Los manifiestos constatan VMs apagadas al respaldar; no certifican eliminación de discos/buckets ni cierre de facturación.','SmallX')
 page();H('Interpretación y límites de la evidencia')
 P('La ponderación '+label+' con relación 1 a 5 no mejora, en promedio, la referencia de baseline en este test. LOG es menos perjudicial que EXP: gana en las diez comparaciones pareadas y mejora 3,03 M en promedio. EXP concentra más el peso en los meses recientes; LOG conserva más peso relativo de los meses intermedios. Es una explicación compatible con los resultados, no una identificación causal del mecanismo.')
 P('Contrastes exploratorios','H2X')
 story.append(table(['Comparación','Balance de semillas','Wilcoxon bilateral'],[[typ+' vs baseline*',str(stat['wins_baseline'])+' mejoras / '+str(10-stat['wins_baseline'])+' caídas',num(stat['wilcoxon_baseline_rounded_exploratory_p'],6)],['LOG vs EXP','10 mejoras / 0 caídas','0,001953']],[180,170,145]));story.append(Spacer(1,8))
 P('* Baseline redondeado y sin archivos de origen; contraste orientativo, no una validación independiente del baseline. Valores p exactos sin ajuste por multiplicidad. Diez inicializaciones comparten clientes y mes de test: no demuestran generalización a otros meses. La evidencia práctica principal son las diferencias pareadas, no el umbral de un valor p.','SmallX')
 P('Referencia lineal disponible','H2X')
 partial=df[df.lineal_M_aprox.notna()]
 story.append(table(['Primigenia','Lineal M*',typ+' M','Diferencia M*'],[[int(r.primigenia),num(r.lineal_M_aprox,1),num(r.ganancia_M),num(r.ganancia_M-r.lineal_M_aprox)] for _,r in partial.iterrows()],[110,125,125,135]));story.append(Spacer(1,9))
 P('Solo se informaron seis resultados lineales en la tabla del compañero. Las otras cuatro corridas no se completan por inferencia. Sus cortes de referencia y los diez del baseline están en resumen_consolidado.csv.','SmallX')
 P('Qué no podemos concluir','H2X')
 P('No se probó aquí que los datos viejos sean siempre mejores, que exista una demora psicológica específica ni que los pesos óptimos deban crecer hacia el pasado. No se compararon múltiples tasas de decaimiento ni meses futuros independientes. Las filas históricas repiten clientes, la validación de BO es aleatoria y los máximos se seleccionan sobre el test. La diferencia frente al baseline requiere además confirmar el mismo protocolo con sus archivos originales.')
 P('El experimento de memoria temporal A/B/C/D preparado después es una propuesta separada y todavía no ejecutada en estos respaldos. No se cuentan sus modelos ni se mezclan sus configuraciones con EXP o LOG.','SmallX')
 page();H('Anexo digital y trazabilidad')
 P('El informe y todos los datos disponibles se entregan juntos en el paquete Consolidado_'+typ+'.zip. El PDF resume los resultados; el anexo digital conserva las tablas completas, las predicciones RDS, los checkpoints, los scripts y las bitácoras. No es necesario acceder a las cuentas de Google Cloud para consultar estos archivos.')
 story.append(table(['Ubicación','Contenido'],[['datos_originales/','Respaldo final sin modificar, incluido MANIFIESTO.json'],['analisis/resumen_consolidado.csv','10 corridas, AUC, hiperparámetros, cortes, referencias y cierre'],['analisis/evaluaciones_BO_120.csv','Las 120 evaluaciones y sus parámetros originales'],['analisis/semillas_secundarias_y_tiempos_100.csv','Las 100 semillas secundarias y tiempos registrados'],['analisis/resultados_modelos_individuales_100.csv','Ganancias verificadas de cada modelo individual'],['analisis/curva_verificada_*.csv.gz','Curva completa y suavizado recalculado para cada primigenia'],['analisis/referencia_cortes_fijos.csv','Ensamble y dispersión individual por corte'],['analisis/pesos_por_mes_todas_las_corridas.csv','Pesos, tamaños y etapa de cada corrida'],['analisis/importancias_declaradas.csv','Importancias originales con sus valores faltantes'],['analisis/inventario_archivos.csv','Rutas, tamaños y SHA256 de archivos integrados'],['analisis/verificacion_corridas.csv','Controles ejecutados por corrida'],['historico_nickybaranek/ (solo EXP)','Archivos anteriores que cambiaron e inventario antiguo'],['reproducir_analisis/','Scripts utilizados y auditoría de integración']],[200,295]));story.append(Spacer(1,12))
 P('Verificaciones realizadas','H2X')
 P('SHA256 de los respaldos; veinte cierres/resúmenes; veinte matrices de 164.114 × 10 probabilidades finitas; correspondencia entre media de probabilidades y ranking; suma acumulada de recompensas; máximo suavizado y corte; doce evaluaciones por primigenia; selección por AUC; 28 pesos mensuales y su fórmula; misma secuencia de secundarios EXP/LOG. Los 80 checkpoints finales disponibles se leyeron y coinciden con las columnas de predicciones correspondientes.')
 P('Alcance del respaldo','H2X')
 P('Se excluyeron modelito.txt al descargar ('+str(AUD[typ+'_FINAL']['excluded'])+' objeto(s) en este respaldo). Permanecen referenciados en el manifiesto. Tampoco se incluyó el dataset crudo. Los checkpoints contienen predicciones/contexto y no sustituyen un modelo completo para aplicar a datos nuevos. La reconstrucción de resultados está auditada; volver a entrenar requiere recuperar el dataset y el entorno R/LightGBM correspondiente.')
 P('Fuentes: respaldos finales EXP 20261130T041743Z y LOG 20261130T043210Z; respaldo original EXP 20261129T141941Z; tabla de baseline/lineal remitida por el compañero en la conversación. Fechas del reporte expresadas en Argentina; timestamps originales se conservan en UTC.','SmallX')
 pdf=dst/f'Informe_integral_{typ}.pdf'
 doc=SimpleDocTemplate(str(pdf),pagesize=A4,rightMargin=50,leftMargin=50,topMargin=42,bottomMargin=42,title='Informe integral '+typ,author='Nicky Baranek')
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
 shutil.copy2(pdf,R/pdf.name)
 print(pdf)
