import numpy as np, pandas as pd

RNG = np.random.default_rng(304819)
LAGS = list(range(-8, 1))          # t = -8 .. 0  (0 = mes BAJA+1, ultimo mes del cliente)
N_CTRL = 20000                     # control sampleado por mes ancla

VARS = ['ctrx_quarter','cproductos','mcomisiones','mrentabilidad','mpayroll',
        'mcuentas_saldo','mtarjeta_visa_consumo','chomebanking_transacciones',
        'ctarjeta_debito_transacciones','mactivos_margen','mpasivos_margen',
        'ccomisiones_otras','mautoservicio','ctransferencias_emitidas']

def madd(ym, k):
    y, m = divmod(int(ym), 100)
    i = y * 12 + (m - 1) + k
    return (i // 12) * 100 + (i % 12 + 1)

df = pd.read_parquet('cache.parquet')
meses = sorted(df.foto_mes.unique())
print('meses', meses[0], meses[-1])

# un dict mes -> frame indexado por cliente (solo las VARS)
por_mes = {m: g.set_index('numero_de_cliente')[VARS] for m, g in df.groupby('foto_mes')}
clase   = {m: g.set_index('numero_de_cliente')['clase_ternaria'] for m, g in df.groupby('foto_mes')}

anclas = [m for m in meses if madd(m, LAGS[0]) >= meses[0] and (clase[m] == 'BAJA+1').sum() > 0]
print('meses ancla', len(anclas), anclas[0], anclas[-1])

filas, nivel = [], []
for M in anclas:
    cl = clase[M]
    ids_b = cl.index[cl == 'BAJA+1']
    ids_c = cl.index[cl == 'CONTINUA']
    mm = [madd(M, t) for t in LAGS]
    if any(m not in por_mes for m in mm):
        continue
    # panel balanceado: presentes en los 9 meses
    for m in mm:
        idx = por_mes[m].index
        ids_b = ids_b.intersection(idx)
        ids_c = ids_c.intersection(idx)
    if len(ids_b) < 50:
        continue
    if len(ids_c) > N_CTRL:
        ids_c = pd.Index(RNG.choice(ids_c.values, N_CTRL, replace=False))
    for t, m in zip(LAGS, mm):
        B = por_mes[m].loc[ids_b]
        C = por_mes[m].loc[ids_c]
        med = C.median()
        for v in VARS:
            b, c = B[v].to_numpy(), C[v].to_numpy()
            ok = ~np.isnan(b)
            if ok.sum() < 50 or not np.isfinite(med[v]):
                continue
            filas.append(dict(mes_ancla=M, t=t, var=v, n_bajas=int(ok.sum()),
                              share_debajo=float((b[ok] < med[v]).mean())))
            nivel.append(dict(mes_ancla=M, t=t, var=v,
                              med_baja=float(np.nanmedian(b)), med_ctrl=float(med[v])))

R = pd.DataFrame(filas); N = pd.DataFrame(nivel)
R.to_csv('evento_share.csv', index=False); N.to_csv('evento_nivel.csv', index=False)
print('filas', len(R), 'bajas por ancla (mediana)', int(R.groupby('mes_ancla').n_bajas.first().median()))

# pooling: promedio ponderado por cantidad de bajas
def pool(g):
    w = g.n_bajas.to_numpy()
    return float(np.average(g.share_debajo.to_numpy(), weights=w))
P = R.groupby(['var','t']).apply(pool, include_groups=False).rename('share').reset_index()
W = P.pivot(index='t', columns='var', values='share').sort_index()
pd.set_option('display.width', 250)
print('\n== % de bajas por debajo de la mediana de los que se quedan ==')
print((W * 100).round(1).to_string())

# ventana: primer t (de atras hacia adelante) donde se despega y ya no vuelve
def ventana(s, umbral):
    s = s.sort_index()
    ts = [t for t in s.index if t <= 0]
    primero = None
    for t in ts:
        if s[t] >= umbral:
            if primero is None:
                primero = t
        else:
            primero = None
    return primero
res = []
for v in W.columns:
    res.append(dict(var=v, base_t8=W[v].iloc[0] * 100,
                    t0=W[v].loc[0] * 100,
                    salto=(W[v].loc[0] - W[v].iloc[0]) * 100,
                    v55=ventana(W[v], .55), v60=ventana(W[v], .60), v65=ventana(W[v], .65)))
RES = pd.DataFrame(res).sort_values('salto', ascending=False)
print('\n== ventana por variable (t donde se despega y no vuelve) ==')
print(RES.round(1).to_string(index=False))
RES.to_csv('ventana_por_variable.csv', index=False)
W.to_csv('evento_pooled.csv')
