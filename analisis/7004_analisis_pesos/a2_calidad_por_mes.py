import pandas as pd, numpy as np
U='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7001_eda_ponderacion/'
tr=pd.read_csv(U+'B14_transferencia.csv',index_col=0)
cl=pd.read_csv(U+'B01_clases_por_mes.csv').set_index('foto_mes')
adv=pd.read_csv(U+'B10_adversarial.csv'); print('B10:',list(adv.columns)); print(adv.head(3).to_string())
q=tr[tr.mes_eval==202106].set_index('mes_train')
TRAIN=[m for m in cl.index if m<=202104]
d=pd.DataFrame(index=TRAIN)
d['gan_202106']=q.gan_norm; d['auc_202106']=q.auc
d['tasa_pos']=(cl['BAJA+1']+cl['BAJA+2'])/cl['total']*100
d['share_B2']=cl['BAJA+2']/(cl['BAJA+1']+cl['BAJA+2'])
d['dist']=np.arange(len(TRAIN))[::-1]+2
print('\n== por mes ==');print(d.round(4).to_string())
print('\ncorr gan vs auc (entre meses): %.3f'%d.gan_202106.corr(d.auc_202106))
for c in ['tasa_pos','share_B2','dist']:
    print('corr gan_202106 vs %-10s Pearson %+.3f  Spearman %+.3f'%(c,d.gan_202106.corr(d[c]),d.gan_202106.corr(d[c],method='spearman')))
print('\nmedia gan por bloque:')
for nom,ms in [('2019',range(201901,201913)),('202001-202003',[202001,202002,202003]),('202004-202007',[202004,202005,202006,202007]),('202008-202011',[202008,202009,202010,202011]),('202012-202104',[202012,202101,202102,202103,202104])]:
    s=d.loc[[m for m in ms if m in d.index]]
    print('  %-14s gan %.4f  auc %.4f  share_B2 %.3f  tasa %.2f'%(nom,s.gan_202106.mean(),s.auc_202106.mean(),s.share_B2.mean(),s.tasa_pos.mean()))
