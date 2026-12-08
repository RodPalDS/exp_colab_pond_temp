import pandas as pd, numpy as np
U='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7001_eda_ponderacion/'
tr=pd.read_csv(U+'B14_transferencia.csv',index_col=0); cl=pd.read_csv(U+'B01_clases_por_mes.csv').set_index('foto_mes')
TRAIN=[m for m in cl.index if m<=202104]; n=cl.loc[TRAIN,'total']; k=np.arange(len(TRAIN))
q=tr[tr.mes_eval==202106].set_index('mes_train').gan_norm.reindex(TRAIN)
tasa=(cl.loc[TRAIN,'BAJA+1']+cl.loc[TRAIN,'BAJA+2'])/n
esq={'baseline':pd.Series(1.0,index=TRAIN),'lineal':pd.Series(1+4*k/27,index=TRAIN),'tasa':tasa.copy(),
     'DrogaB':pd.Series(0.5**(k/6),index=TRAIN),
     'escalon_202010_016':pd.Series(np.where(np.array(TRAIN)<202010,1.,.16),index=TRAIN),
     'ventana_hasta_202009':pd.Series(np.where(np.array(TRAIN)<202010,1.,0.),index=TRAIN)}
cal={kk:float((( w*n)/(w*n).sum()*q).sum()) for kk,w in esq.items()}
obs={'baseline':0.0,'lineal':-3.5,'tasa':-2.9,'DrogaB':7.17}
x=np.array([cal[k_] for k_ in obs]); y=np.array(list(obs.values()))
b,a=np.polyfit(x,y,1); r=np.corrcoef(x,y)[0,1]
print('ajuste delta_M = %.1f * calidad %+.1f   (R2 = %.2f)'%(b,a,r**2))
for kk in esq: print('  %-22s calidad %.4f  -> delta estimado %+5.1f M %s'%(kk,cal[kk],b*cal[kk]+a,'(observado %+.1f)'%obs[kk] if kk in obs else ''))
