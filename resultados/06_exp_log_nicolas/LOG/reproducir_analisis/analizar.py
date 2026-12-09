from pathlib import Path
import json,hashlib,shutil,warnings,datetime
import numpy as np,pandas as pd,rdata
from scipy.stats import wilcoxon
warnings.filterwarnings('ignore',message='Missing constructor')
R=Path(__file__).resolve().parent
S=[100267,355049,571369,103651,700103,100613,101611,849571,655531,102481]
BASE=dict(zip(S,[504.3,504.2,498.8,495.8,494.4,493.,492.9,486.6,486.3,485.]))
BASECUT=dict(zip(S,[12591,12357,11639,12075,13937,14300,11719,12367,12045,11517]))
LIN={100267:503.3,571369:492.0,700103:492.2,849571:483.8,655531:482.1,102481:480.0}
LINCUT={100267:12604,571369:11630,700103:14327,849571:12444,655531:12070,102481:11539}
AUD=json.loads((R/'auditoria.json').read_text());allresults={};checks=[];allgain=[];common_ids=None
for typ in ['EXP','LOG']:
 src=R/'fuentes'/f'{typ}_FINAL';dst=R/f'Consolidado_{typ}';dst.mkdir(exist_ok=True)
 raw=dst/'datos_originales';shutil.copytree(src,raw,dirs_exist_ok=True)
 analysis=dst/'analisis';analysis.mkdir(exist_ok=True)
 if typ=='EXP':
  old=R/'fuentes/EXP_ORIGINAL';hist=dst/'historico_nickybaranek'
  for rel in AUD['integration']['changed']+AUD['integration']['old_only']:
   dest=hist/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(old/rel,dest)
 rows=[];boall=[];timesall=[];weights=[];refs=[];importance=[];configs=[]
 for sem in S:
  p=src/f'{typ}_{sem}';summ=pd.read_csv(p/'resumen.csv').iloc[0].to_dict()
  cv=pd.read_csv(p/'curva_ganancia.csv');prob=np.asarray(rdata.read_rds(p/'prob_202106_por_semilla.rds'))
  assert prob.shape==(len(cv),10) and np.isfinite(prob).all()
  np.testing.assert_allclose(np.sort(prob.mean(axis=1))[::-1],cv.prob,rtol=0,atol=2e-14)
  assert np.array_equal(cv.pos,np.arange(1,len(cv)+1))
  np.testing.assert_allclose(cv.gan.cumsum(),cv.ganancia_acumulada,rtol=0,atol=1e-6)
  smooth=cv.ganancia_acumulada.rolling(1001,center=True).mean();mx=smooth.max();cut=int(smooth.idxmax()+1)
  assert abs(mx-summ['ganancia_maxima'])<1e-4 and cut==summ['envios_en_el_maximo']
  bo=pd.read_csv(p/'BO_log.txt',sep='\t');assert bo['iter'].nunique()==12
  best=bo.loc[bo.metrica.idxmax()]
  for param in ['num_iterations','num_leaves','min_sum_hessian_in_leaf']:
   assert np.isclose(summ[param],best[param],rtol=1e-12)
  assert np.isclose(summ['auc_validacion_BO'],best.metrica,rtol=1e-12)
  bo.insert(0,'primigenia',sem);boall.append(bo)
  times=pd.read_csv(p/'tiempos_por_semilla.csv');assert len(times)==10 and times.semilla.nunique()==10
  times.insert(0,'primigenia',sem);times.insert(1,'orden',range(1,11));timesall.append(times)
  for ckfile in sorted((p/'checkpoints_final').glob('modelo_*.rds')):
   ck=rdata.read_rds(ckfile);j=int(ck['j'][0]);np.testing.assert_array_equal(ck['pred'],prob[:,j-1]);np.testing.assert_array_equal(ck['context']['seeds'],times.semilla)
   ids=np.asarray(ck['context']['customers'])
   if common_ids is None:common_ids=ids
   else:np.testing.assert_array_equal(common_ids,ids)
  row={'primigenia':sem,**summ,'ganancia_M':mx/1e6,'baseline_M_aprox':BASE[sem],
       'baseline_envios_referencia':BASECUT[sem],'delta_baseline_M_aprox':mx/1e6-BASE[sem],
       'lineal_M_aprox':LIN.get(sem,np.nan),'lineal_envios_referencia':LINCUT.get(sem,np.nan),
       'n_clientes_test':len(cv),'n_modelos':10,'n_BO':12,'maximo_crudo_M':cv.ganancia_acumulada.max()/1e6,
       'minutos_modelos_registrados':times.minutos.sum(),'cierre_UTC':(p/'COMPLETADO.txt').read_text().strip(),
       'checkpoints':len(list((p/'checkpoints_final').glob('modelo_*.rds')))}
  for k in range(9000,15001,500):row[f'ganancia_{k}_M']=float(cv.loc[k-1,'ganancia_acumulada']/1e6)
  rows.append(row)
  # Full, recomputed smoothed curve stays in an analysis CSV alongside original curve.
  cv['ganancia_suavizada_1001']=smooth;cv.to_csv(analysis/f'curva_verificada_{sem}.csv.gz',index=False,compression='gzip')
  # Recover reward per original row using the stable order, and cross-check across all ensembles.
  reward=np.empty(len(cv));reward[np.argsort(-prob.mean(axis=1),kind='stable')]=cv.gan
  allgain.append((typ,sem,reward))
  for filename,stage in [('pesos_por_mes_busqueda.csv','busqueda'),('pesos_por_mes_final.csv','final')]:
   w=pd.read_csv(p/filename);w.insert(0,'primigenia',sem);w.insert(1,'etapa',stage)
   assert len(w)==28 and abs(np.average(w.peso,weights=w.filas)-1)<0.0001
   assert abs(w.peso.iloc[-1]/w.peso.iloc[0]-5)<.002
   pos=np.arange(28)/27;expected=5**pos if typ=='EXP' else 1+4*np.log1p(9*pos)/np.log(10)
   expected/=np.average(expected,weights=w.filas);np.testing.assert_allclose(w.peso,expected,rtol=0,atol=.000051)
   weights.append(w)
  ref=pd.read_csv(p/'tabla_referencia_cortes_fijos.csv');ref.insert(0,'primigenia',sem);refs.append(ref)
  for _,a in ref.iterrows():assert abs(a.ensamble_M-cv.loc[int(a.envios)-1,'ganancia_acumulada']/1e6)<1e-8
  imp=pd.read_csv(p/'feature_importance_promedio.csv');imp.insert(0,'primigenia',sem);importance.append(imp)
  for c in p.glob('*.yaml'):configs.append({'primigenia':sem,'archivo':c.name,'sha256':hashlib.sha256(c.read_bytes()).hexdigest()})
  checks.append({'tipo':typ,'primigenia':sem,'curva_resumen_OK':True,'probabilidades_10_OK':True,'BO_12_OK':True,'pesos_OK':True,'checkpoints_leidos':row['checkpoints']})
 df=pd.DataFrame(rows);df.to_csv(analysis/'resumen_consolidado.csv',index=False)
 pd.concat(boall).to_csv(analysis/'evaluaciones_BO_120.csv',index=False)
 pd.concat(timesall).to_csv(analysis/'semillas_secundarias_y_tiempos_100.csv',index=False)
 pd.concat(weights).to_csv(analysis/'pesos_por_mes_todas_las_corridas.csv',index=False)
 pd.concat(refs).to_csv(analysis/'referencia_cortes_fijos.csv',index=False)
 pd.concat(importance).to_csv(analysis/'importancias_declaradas.csv',index=False)
 pd.DataFrame(configs).to_csv(analysis/'inventario_configuraciones.csv',index=False)
 allresults[typ]=df
# Verify matching per-customer reward ordering recovered from all curves before deriving individual metrics.
for typ,sem,g in allgain:np.testing.assert_array_equal(g,allgain[0][2])
reward=allgain[0][2];np.save(R/'recompensa_por_fila_verificada.npy',reward)
for typ in ['EXP','LOG']:
 dst=R/f'Consolidado_{typ}';src=dst/'datos_originales';modelrows=[]
 for sem in S:
  prob=rdata.read_rds(src/f'{typ}_{sem}'/'prob_202106_por_semilla.rds');times=pd.read_csv(src/f'{typ}_{sem}'/'tiempos_por_semilla.csv')
  for j in range(10):
   gain=np.cumsum(reward[np.argsort(-prob[:,j],kind='stable')]);smooth=pd.Series(gain).rolling(1001,center=True).mean()
   modelrows.append(dict(primigenia=sem,orden=j+1,secundaria=int(times.semilla.iloc[j]),minutos=times.minutos.iloc[j],ganancia_12000_M=gain[11999]/1e6,maximo_crudo_M=gain.max()/1e6,maximo_suave_M=smooth.max()/1e6,corte_suave=int(smooth.idxmax()+1)))
 pd.DataFrame(modelrows).to_csv(dst/'analisis/resultados_modelos_individuales_100.csv',index=False)
 pd.DataFrame([x for x in checks if x['tipo']==typ]).to_csv(dst/'analisis/verificacion_corridas.csv',index=False)
 # provenance for every original artifact
 invent=[]
 for f in sorted(dst.rglob('*')):
  if f.is_file():invent.append({'ruta':f.relative_to(dst).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 pd.DataFrame(invent).to_csv(dst/'analisis/inventario_archivos.csv',index=False)
 exp=allresults['EXP'].set_index('primigenia');lg=allresults['LOG'].set_index('primigenia')
 comparison=pd.DataFrame({'baseline_aprox_M':pd.Series(BASE),'EXP_M':exp.ganancia_M,'LOG_M':lg.ganancia_M})
 comparison['LOG_menos_EXP_M']=comparison.LOG_M-comparison.EXP_M
 comparison.to_csv(dst/'analisis/comparacion_EXP_LOG_baseline.csv',index_label='primigenia')
 df=allresults[typ];delta=df.delta_baseline_M_aprox
 stats={'mean_gain_M':df.ganancia_M.mean(),'sd_gain_M':df.ganancia_M.std(),'median_gain_M':df.ganancia_M.median(),
  'mean_delta_baseline_M':delta.mean(),'delta_pct':delta.mean()/df.baseline_M_aprox.mean()*100,'wins_baseline':int((delta>0).sum()),
  'wilcoxon_baseline_rounded_exploratory_p':float(wilcoxon(delta,method='exact').pvalue),'mean_fixed_12000_M':df.ganancia_12000_M.mean(),
  'mean_auc':df.auc_202106.mean(),'sum_model_hours_logged':df.minutos_modelos_registrados.sum()/60,
  'clients':len(reward),'positive_reward_clients':int((reward>0).sum()),
  'delta_LOG_EXP_M':comparison.LOG_menos_EXP_M.mean(),'wilcoxon_LOG_EXP_p':float(wilcoxon(comparison.LOG_menos_EXP_M,method='exact').pvalue)}
 (dst/'analisis/estadisticas.json').write_text(json.dumps(stats,indent=2));print(typ,json.dumps(stats,indent=2))
# Matched seeds and candidates
for sem in S:
 a=pd.read_csv(R/f'fuentes/EXP_FINAL/EXP_{sem}/tiempos_por_semilla.csv');b=pd.read_csv(R/f'fuentes/LOG_FINAL/LOG_{sem}/tiempos_por_semilla.csv');assert a.semilla.equals(b.semilla)
 a=pd.read_csv(R/f'fuentes/EXP_FINAL/EXP_{sem}/BO_log.txt',sep='\t');b=pd.read_csv(R/f'fuentes/LOG_FINAL/LOG_{sem}/BO_log.txt',sep='\t')
 np.testing.assert_allclose(a[['num_iterations','num_leaves','min_sum_hessian_in_leaf']].values,b[['num_iterations','num_leaves','min_sum_hessian_in_leaf']].values)
print('ALL SCIENTIFIC CHECKS PASSED')
