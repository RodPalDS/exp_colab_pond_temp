import pandas as pd, numpy as np
from scipy.stats import spearmanr
U='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7001_eda_ponderacion/'
tr=pd.read_csv(U+'B14_transferencia.csv',index_col=0)
q6=tr[tr.mes_eval==202106].set_index('mes_train')
q4=tr[tr.mes_eval==202104].set_index('mes_train')
com=sorted(set(q6.index)&set(q4.index))
print('meses comunes:',len(com))
print('Spearman perfil 202104 vs 202106 (gan):  %+.3f'%spearmanr(q4.loc[com,'gan_norm'],q6.loc[com,'gan_norm']).statistic)
print('Spearman perfil 202104 vs 202106 (auc):  %+.3f'%spearmanr(q4.loc[com,'auc'],q6.loc[com,'auc']).statistic)
print('\n== por mes evaluado: corr(gan_norm, distancia) -> positivo = los meses VIEJOS rinden mas ==')
out=[]
for me in sorted(tr.mes_eval.unique()):
    s=tr[tr.mes_eval==me]
    if len(s)<10: continue
    r=spearmanr(s.gan_norm,s.distancia).statistic
    ra=spearmanr(s.auc,s.distancia).statistic
    out.append((me,len(s),r,ra))
o=pd.DataFrame(out,columns=['mes_eval','n','gan_vs_dist','auc_vs_dist'])
print(o.round(3).to_string(index=False))
print('\nmediana gan_vs_dist = %+.3f ; meses con signo positivo: %d/%d'%(o.gan_vs_dist.median(),(o.gan_vs_dist>0).sum(),len(o)))
print('mediana auc_vs_dist = %+.3f ; meses con signo positivo: %d/%d'%(o.auc_vs_dist.median(),(o.auc_vs_dist>0).sum(),len(o)))
print('\ncorr(gan,auc) dentro de cada mes evaluado: mediana %+.3f'%np.median([spearmanr(tr[tr.mes_eval==m].gan_norm,tr[tr.mes_eval==m].auc).statistic for m in o.mes_eval]))
