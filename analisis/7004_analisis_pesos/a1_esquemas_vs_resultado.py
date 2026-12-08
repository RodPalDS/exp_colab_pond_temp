import pandas as pd, numpy as np
U='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7001_eda_ponderacion/'
tr=pd.read_csv(U+'B14_transferencia.csv',index_col=0)
cl=pd.read_csv(U+'B01_clases_por_mes.csv').set_index('foto_mes')
TRAIN=[m for m in cl.index if m<=202104]
# calidad de cada mes como entrenador de 202106 (modelo de un solo mes)
q=tr[tr.mes_eval==202106].set_index('mes_train')[['gan_norm','auc']]
q104=tr[tr.mes_eval==202104].set_index('mes_train')['gan_norm']
n=cl.loc[TRAIN,'total']
tasa=(cl.loc[TRAIN,'BAJA+1']+cl.loc[TRAIN,'BAJA+2'])/n
k=np.arange(len(TRAIN))
esq={
 'baseline (uniforme)':   pd.Series(1.0,index=TRAIN),
 'lineal (1 a 5)':        pd.Series(1+4*k/(len(k)-1),index=TRAIN),
 'tasa de bajas':         tasa.copy(),
 'Droga B (exp. invertida)': pd.Series(0.5**(k/6),index=TRAIN),
 'escalon 202010 (0,16)': pd.Series(np.where(np.array(TRAIN)<202010,1.0,0.16),index=TRAIN),
 'ventana 201901-202009': pd.Series(np.where(np.array(TRAIN)<202010,1.0,0.0),index=TRAIN),
 'escalon 202008 (0,16)': pd.Series(np.where(np.array(TRAIN)<202008,1.0,0.16),index=TRAIN),
}
rng=np.random.default_rng(7)
pl=np.array([rng.permutation((0.5**(k/6))) for _ in range(400)])
obs={'baseline (uniforme)':0.0,'lineal (1 a 5)':-3.5,'tasa de bajas':-2.9,'Droga B (exp. invertida)':7.17}
def ess(w): ww=np.repeat(w.values,n.values); return ww.sum()**2/(ww**2).sum()/len(ww)
rows=[]
for nom,w in esq.items():
    f=w*n; f=f/f.sum()
    rows.append(dict(esquema=nom, ESS=round(100*ess(w)),
        calidad_202106=round((f*q.gan_norm.reindex(TRAIN)).sum(),4),
        auc_202106=round((f*q.auc.reindex(TRAIN)).sum(),4),
        calidad_202104=round((f*q104.reindex(TRAIN)).sum(skipna=True),4),
        peso_post202010=round(f[np.array(TRAIN)>=202010].sum()*100),
        observado=obs.get(nom,np.nan)))
pl_f=pl*n.values; pl_f=pl_f/pl_f.sum(1,keepdims=True)
rows.insert(4,dict(esquema='placebo (azar, Grupo B)',ESS=57,
   calidad_202106=round((pl_f*q.gan_norm.reindex(TRAIN).values).sum(1).mean(),4),
   auc_202106=round((pl_f*q.auc.reindex(TRAIN).values).sum(1).mean(),4),
   calidad_202104=np.nan,
   peso_post202010=round(pl_f[:,np.array(TRAIN)>=202010].sum(1).mean()*100), observado=1.14))
t=pd.DataFrame(rows)
print(t.to_string(index=False))
d=t.dropna(subset=['observado'])
print('\ncorr(calidad_202106, delta observado) Pearson=%.3f Spearman=%.3f'%(
  d.calidad_202106.corr(d.observado), d.calidad_202106.corr(d.observado,method='spearman')))
print('corr(peso_post202010, delta) Pearson=%.3f'%d.peso_post202010.corr(d.observado))
print('corr(ESS, delta) Pearson=%.3f'%d.ESS.corr(d.observado))
