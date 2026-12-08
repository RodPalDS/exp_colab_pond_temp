# Proxy de la importancia del baseline: mismo FE (DQ, lag1/lag2, delta1/delta2), clase BAJA+1/2 vs CONTINUA,
# undersampling 10% de CONTINUA, LightGBM corto. Importancia (gain) sumada por variable base.
import pandas as pd, numpy as np, lightgbm as lgb
d = pd.read_parquet('/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7002_pesos_similitud/muestra_clientes.parquet')
d = d.sort_values(['numero_de_cliente','foto_mes']).reset_index(drop=True)
excl = ['numero_de_cliente','foto_mes','clase_ternaria']
base = [c for c in d.columns if c not in excl]
d[base] = d[base].astype('float32')
# DQ: variable toda en cero en un mes -> NA (igual que BF_nuevo; con la muestra se aproxima)
for m, idx in d.groupby('foto_mes').groups.items():
    sub = d.loc[idx, base]
    todo0 = (sub.fillna(1) == 0).all() & sub.notna().all()
    for c in todo0[todo0].index: d.loc[idx, c] = np.nan
g = d.groupby('numero_de_cliente')[base]
l1 = g.shift(1).astype('float32'); l2 = g.shift(2).astype('float32')
X = pd.concat([d[base], l1.add_suffix('_lag1'), l2.add_suffix('_lag2'),
               (d[base]-l1).add_suffix('_delta1'), (d[base]-l2).add_suffix('_delta2')], axis=1)
y = d['clase_ternaria'].isin(['BAJA+1','BAJA+2']).astype(int).values
rng = np.random.default_rng(571369)
keep = (y == 1) | (rng.random(len(y)) <= 0.1)
X, y = X[keep], y[keep]
print(X.shape, y.mean())
imps = []
for s in [571369, 849571, 355049]:
    m = lgb.train(dict(objective='binary', learning_rate=0.05, num_leaves=255, min_data_in_leaf=20,
                       feature_fraction=0.5, feature_fraction_bynode=0.2, max_bin=31, verbose=-1, seed=s, num_threads=2),
                  lgb.Dataset(X, y), num_boost_round=400)
    imps.append(pd.Series(m.feature_importance('gain'), index=X.columns))
imp = pd.concat(imps, axis=1).mean(axis=1)
tb = imp.rename('gain').reset_index().rename(columns={'index':'Feature'})
tb['variable'] = tb['Feature'].str.replace(r'_(lag1|lag2|delta1|delta2)$', '', regex=True)
agg = tb.groupby('variable')['gain'].sum().sort_values(ascending=False)
agg = agg / agg.sum()
agg.rename('importancia').to_csv('importancia_proxy_por_variable.csv')
tb.to_csv('importancia_proxy_por_feature.csv', index=False)
print(agg.head(20).round(4).to_string())
