import numpy as np, pandas as pd

RNG = np.random.default_rng(304819)
LAGS = list(range(-8, 1))
BASE_T = [-8, -7, -6]      # base propia de cada cliente
N_CTRL = 20000

VARS = ['ctrx_quarter','cproductos','mcomisiones','mrentabilidad','mpayroll',
        'mcuentas_saldo','mtarjeta_visa_consumo','chomebanking_transacciones',
        'ctarjeta_debito_transacciones','mactivos_margen','mpasivos_margen',
        'ccomisiones_otras','mautoservicio','ctransferencias_emitidas']

def madd(ym, k):
    y, m = divmod(int(ym), 100); i = y*12 + (m-1) + k
    return (i//12)*100 + (i%12+1)

df = pd.read_parquet('cache.parquet')
meses = sorted(df.foto_mes.unique())
por_mes = {m: g.set_index('numero_de_cliente')[VARS] for m, g in df.groupby('foto_mes')}
clase   = {m: g.set_index('numero_de_cliente')['clase_ternaria'] for m, g in df.groupby('foto_mes')}
anclas = [m for m in meses if madd(m, LAGS[0]) >= meses[0] and (clase[m]=='BAJA+1').sum() > 0]

out = []
for M in anclas:
    cl = clase[M]
    ids = {'baja': cl.index[cl=='BAJA+1'], 'queda': cl.index[cl=='CONTINUA']}
    mm = [madd(M, t) for t in LAGS]
    if any(m not in por_mes for m in mm): continue
    for k in ids:
        for m in mm: ids[k] = ids[k].intersection(por_mes[m].index)
    if len(ids['baja']) < 50: continue
    if len(ids['queda']) > N_CTRL:
        ids['queda'] = pd.Index(RNG.choice(ids['queda'].values, N_CTRL, replace=False))
    for k, idx in ids.items():
        # cubo (t, cliente, var)
        cubo = np.stack([por_mes[m].loc[idx].to_numpy(dtype='float64') for m in mm])  # (T, n, V)
        pos_base = [LAGS.index(t) for t in BASE_T]
        base = np.nanmedian(cubo[pos_base], axis=0)                                   # (n, V)
        val = np.where(base > 0, 1.0, np.nan)                                          # mascara base>0
        for vi, v in enumerate(VARS):
            b = base[:, vi]; ok = np.isfinite(b) & (b > 0)
            if ok.sum() < 50: continue
            for ti, t in enumerate(LAGS):
                r = cubo[ti, ok, vi] / b[ok]
                r = r[np.isfinite(r)]
                if r.size < 50: continue
                out.append(dict(mes_ancla=M, grupo=k, t=t, var=v, n=int(r.size),
                                ratio=float(np.median(r))))
D = pd.DataFrame(out); D.to_csv('evento_intracliente.csv', index=False)

def pool(g):
    return float(np.average(g.ratio.to_numpy(), weights=g.n.to_numpy()))
P = D.groupby(['var','grupo','t']).apply(pool, include_groups=False).rename('ratio').reset_index()
W = P.pivot_table(index='t', columns=['var','grupo'], values='ratio').sort_index()
pd.set_option('display.width', 300)

rows = []
for v in sorted(D['var'].unique()):
    try:
        b = W[(v,'baja')]; q = W[(v,'queda')]
    except KeyError: continue
    rel = (b / q)                      # baja relativo a los que se quedan, base 1 en t=-8..-6
    rows.append(pd.Series(rel, name=v))
REL = pd.concat(rows, axis=1)
print('== ratio intra-cliente de las bajas, relativo a los que se quedan (base propia t=-8..-6 = 1) ==')
print((REL*100).round(1).to_string())

def primer_corte(s, umbral):
    s = s.sort_index(); prim = None
    for t in s.index:
        if t > 0: break
        if s[t] <= umbral:
            if prim is None: prim = t
        else: prim = None
    return prim
res = []
for v in REL.columns:
    s = REL[v]
    res.append(dict(var=v, t0_pct=s.loc[0]*100, caida_pp=(1-s.loc[0])*100,
                    c95=primer_corte(s,.95), c90=primer_corte(s,.90), c80=primer_corte(s,.80)))
RES = pd.DataFrame(res).sort_values('caida_pp', ascending=False)
print('\n== caida intra-cliente y primer mes en que cruza el umbral y no vuelve ==')
print(RES.round(1).to_string(index=False))
REL.to_csv('evento_intracliente_pooled.csv'); RES.to_csv('ventana_intracliente.csv', index=False)
