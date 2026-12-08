import pandas as pd, pyarrow.parquet as pq

BASE = ['numero_de_cliente','foto_mes','clase_ternaria']
VARS = ['ctrx_quarter','cproductos','mcomisiones','mrentabilidad','mpayroll',
        'mcuentas_saldo','mtarjeta_visa_consumo','chomebanking_transacciones',
        'ctarjeta_debito_transacciones','mactivos_margen','mpasivos_margen',
        'ccomisiones_otras','mautoservicio','ctransferencias_emitidas']

df = pq.read_table('datasets/competencia_02_ternaria.parquet', columns=BASE+VARS).to_pandas()
print('shape', df.shape)
print(df['clase_ternaria'].value_counts(dropna=False))
print('meses', df.foto_mes.min(), df.foto_mes.max(), df.foto_mes.nunique())
tb = df.groupby('foto_mes')['clase_ternaria'].agg(
    n='size', nulos=lambda s: s.isna().sum(),
    b1=lambda s: (s=='BAJA+1').sum(), b2=lambda s: (s=='BAJA+2').sum())
print(tb.to_string())
for c in VARS:
    df[c] = pd.to_numeric(df[c], errors='coerce').astype('float32')
df['foto_mes'] = df['foto_mes'].astype('int32')
df.to_parquet('exp/7007_ventana_decision/cache.parquet', index=False)
print('cache ok')
