# Perfil de cada mes (201901-202106): percentiles 10/25/50/75/90 de los valores no nulos,
# proporcion de ceros y de faltantes, por variable. Montos sin deflactar (se deflacta despues).
import duckdb, sys
P = '../../datasets/competencia_02_ternaria.parquet'
c = duckdb.connect(); c.execute("SET memory_limit='2GB'; SET threads=2; SET preserve_insertion_order=false")
cols = [r[0] for r in c.execute(f"DESCRIBE SELECT * FROM '{P}'").fetchall()]
excl = {'numero_de_cliente','foto_mes','clase_ternaria'}
cols = [x for x in cols if x not in excl]
out = []
B = 8
for i in range(0, len(cols), B):
    lote = cols[i:i+B]
    for v in lote:
        q = f'''SELECT foto_mes, '{v}' AS variable, count(*) AS n,
          avg(CASE WHEN "{v}" IS NULL THEN 1 ELSE 0 END) AS p_na,
          avg(CASE WHEN "{v}" = 0 THEN 1 ELSE 0 END) AS p_cero,
          quantile_cont("{v}", [0.1,0.25,0.5,0.75,0.9]) AS q
          FROM '{P}' WHERE foto_mes <= 202106 GROUP BY foto_mes'''
        for r in c.execute(q).fetchall():
            qq = r[5] if r[5] is not None else [None]*5
            out.append([r[0], r[1], r[2], r[3], r[4]] + list(qq))
    print(i+B, len(cols), flush=True)
import csv
with open('perfiles_crudos.csv','w',newline='') as f:
    w = csv.writer(f); w.writerow(['foto_mes','variable','n','p_na','p_cero','q10','q25','q50','q75','q90']); w.writerows(out)
print('ok', len(out))
