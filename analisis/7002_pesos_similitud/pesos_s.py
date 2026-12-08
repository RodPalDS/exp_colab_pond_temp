import pandas as pd, numpy as np
P='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7002_pesos_similitud/perfiles_crudos.csv'
p=pd.read_csv(P)
TRAIN=sorted(p.foto_mes.unique()[p.foto_mes.unique()<=202104])
STATS=['q10','q25','q50','q75','q90','p_cero','p_na']
EXCL=['periodo0','cliente_antiguedad','cliente_edad','Master_fechaalta','Visa_fechaalta',
      'Master_Fvencimiento','Visa_Fvencimiento','Master_fultimo_cierre','Visa_fultimo_cierre']
# 1) DQ como BF_nuevo: variable toda en cero en un mes -> NA
roto=(p.p_cero==1)&(p.p_na==0)
p.loc[roto,['p_na','p_cero']]=[1.0,0.0]; p.loc[roto,['q10','q25','q50','q75','q90']]=np.nan
# 2) deflactar montos con un indice comun (mediana de las razones del p75 de los montos siempre positivos)
mont=[v for v in p.variable.unique() if (v.startswith('m') or v.startswith('Master_m') or v.startswith('Visa_m')) and 'dolares' not in v]
t=p[p.variable.isin(mont)].pivot(index='foto_mes',columns='variable',values='q75')
t=t.loc[:,(t>0).all()]
indice=(t/t.loc[202104]).median(axis=1)
m=p.variable.isin(mont)
for q in ['q10','q25','q50','q75','q90']:
    p.loc[m,q]=p.loc[m,q]/p.loc[m,'foto_mes'].map(indice)
def pesos(imp, ref, cap=5.0):
    vars_=[v for v in imp.index if v in set(p.variable) and v not in EXCL and imp[v]>0]
    w=imp[vars_]/imp[vars_].sum()
    q=p[p.variable.isin(vars_)].set_index(['variable','foto_mes'])[STATS]
    sd=q[q.index.get_level_values(1).isin(TRAIN)].groupby(level=0).std()
    if isinstance(ref,list): r=q[q.index.get_level_values(1).isin(ref)].groupby(level=0).mean()
    else: r=q.xs(ref,level=1)
    filas=[]
    for mes in TRAIN:
        x=q.xs(mes,level=1)
        d=((x-r).abs()/sd.replace(0,np.nan)).clip(upper=cap)
        dv=d.mean(axis=1,skipna=True)
        ok=dv.notna()
        filas.append(dict(foto_mes=mes, distancia=(dv[ok]*w[ok]).sum()/w[ok].sum(),
                          contrib=(dv[ok]*w[ok]/w[ok].sum())))
    tb=pd.DataFrame([{k:v for k,v in f.items() if k!='contrib'} for f in filas])
    rk=tb.distancia.rank(method='average')   # 1 = mas parecido
    n=len(tb); tb['peso_1a5']=1+4*(n-rk)/(n-1)
    contrib=pd.DataFrame({f['foto_mes']:f['contrib'] for f in filas}).T.fillna(0)
    return tb, contrib, w
if __name__=='__main__':
    imp=pd.read_csv('importancia_proxy_por_variable.csv',index_col=0)['importancia']
    imp_unif=pd.Series(1.0,index=imp.index)
    res={}
    for nombre,ref,ii in [('S_ref202106_imp',202106,imp),('S_ref3m_imp',[202102,202103,202104],imp),('S_ref202106_sinimp',202106,imp_unif)]:
        tb,contrib,w=pesos(ii,ref); res[nombre]=(tb,contrib,w)
        orden=np.arange(len(tb))
        rho=pd.Series(tb.peso_1a5.values).corr(pd.Series(orden),method='spearman')
        print(nombre,'Spearman peso vs fecha =',round(rho,2))
    import pickle; pickle.dump((res,indice),open('res.pkl','wb'))
    a=res['S_ref202106_imp'][0].set_index('foto_mes'); b=res['S_ref3m_imp'][0].set_index('foto_mes'); c=res['S_ref202106_sinimp'][0].set_index('foto_mes')
    out=pd.DataFrame({'dist':a.distancia.round(3),'peso':a.peso_1a5.round(2),'peso_ref3m':b.peso_1a5.round(2),'peso_sinimp':c.peso_1a5.round(2)})
    print(out.to_string())
