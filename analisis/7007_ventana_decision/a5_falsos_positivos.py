import numpy as np, pandas as pd

KEY = ['mcuentas_saldo','mautoservicio','ctarjeta_debito_transacciones',
       'mtarjeta_visa_consumo','ctrx_quarter']
CORTE = 11000

def im(ym):
    y,m = divmod(int(ym),100); return y*12+(m-1)

df = pd.read_parquet('cache.parquet')
ev = df.loc[df.clase_ternaria=='BAJA+1', ['numero_de_cliente','foto_mes']].copy()
ev['i'] = ev.foto_mes.map(im)
print('eventos BAJA+1', len(ev), 'clientes distintos', ev.numero_de_cliente.nunique())

out = []
for M in [202005, 202008, 202011]:
    g = df[df.foto_mes==M].drop_duplicates('numero_de_cliente').set_index('numero_de_cliente')
    fut = ev[ev.i >= im(M)].groupby('numero_de_cliente').i.min()      # proxima salida
    k = (fut.reindex(g.index) - im(M))
    grupo = pd.Series('se queda', index=g.index)
    grupo[(k>=3)&(k<=8)] = 'se va en 3-8 meses'
    grupo[k==2] = 'BAJA+2 (el objetivo)'
    grupo[k<=1] = 'ya se esta yendo'
    sc = np.zeros(len(g))
    for v in KEY:
        sc += (1 - g[v].rank(pct=True, na_option='bottom').to_numpy())
    g = g.assign(grupo=grupo.values, score=sc/len(KEY))
    g = g[g.grupo != 'ya se esta yendo']
    top = g.nlargest(CORTE,'score')
    tot, sel = g.grupo.value_counts(), top.grupo.value_counts()
    for gr in ['BAJA+2 (el objetivo)','se va en 3-8 meses','se queda']:
        out.append(dict(mes=M, grupo=gr, en_el_mes=int(tot.get(gr,0)), en_el_top=int(sel.get(gr,0)),
                        pct_del_top=100*sel.get(gr,0)/CORTE,
                        captura_pct=100*sel.get(gr,0)/max(tot.get(gr,1),1),
                        score_mediano=float(g.loc[g.grupo==gr,'score'].median())))
O = pd.DataFrame(out); pd.set_option('display.width',200)
print(f'\n== quien ocupa el top {CORTE} de un ranking de deterioro (sin modelo, 5 variables) ==')
print(O.round(1).to_string(index=False))
O.to_csv('composicion_top.csv', index=False)
print('\n== lectura ==')
for M in [202005,202008,202011]:
    s = O[O.mes==M].set_index('grupo')
    obj, dur = s.loc['BAJA+2 (el objetivo)','en_el_top'], s.loc['se va en 3-8 meses','en_el_top']
    print(f'{M}: top {CORTE} = {obj} objetivos + {dur} que se van mas tarde + {s.loc["se queda","en_el_top"]} que se quedan'
          f'  ->  {dur/max(obj,1):.2f} "casi" por cada objetivo')
