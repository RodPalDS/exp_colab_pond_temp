"""Desde la carpeta descomprimida: python3 Anexos/recalcular_cuadros.py"""
from pathlib import Path
import pandas as pd
from scipy.stats import wilcoxon
ROOT=Path(__file__).resolve().parent.parent
out=ROOT/'recalculado';out.mkdir(exist_ok=True)
frames={}
for tipo in ['EXP','LOG']:
 src=ROOT/f'Consolidado_{tipo}'/'datos_originales'
 if not src.is_dir():raise SystemExit(f'Descomprimir primero Consolidado_{tipo}.zip en {ROOT}')
 rows=[]
 for p in sorted(src.glob(f'{tipo}_*')):
  if not (p/'resumen.csv').exists():continue
  c=pd.read_csv(p/'curva_ganancia.csv');s=pd.read_csv(p/'resumen.csv').iloc[0]
  assert c.pos.tolist()==list(range(1,len(c)+1))
  assert (c.gan.cumsum()-c.ganancia_acumulada).abs().max()<1e-5
  smooth=c.ganancia_acumulada.rolling(1001,center=True).mean()
  gain=float(smooth.max());cut=int(smooth.idxmax()+1)
  assert abs(gain-s.ganancia_maxima)<1e-4 and cut==int(s.envios_en_el_maximo)
  rows.append({'semilla':int(p.name.split('_')[-1]),'ganancia_M':gain/1e6,'envios':cut,'ganancia_12000_M':c.ganancia_acumulada.iloc[11999]/1e6})
 d=pd.DataFrame(rows).set_index('semilla');assert len(d)==10
 d.to_csv(out/f'{tipo}_resumen.csv');frames[tipo]=d
 print(tipo,'10/10 curvas verificadas; media M:',d.ganancia_M.mean())
delta=frames['LOG'].ganancia_M-frames['EXP'].ganancia_M
delta.to_csv(out/'LOG_menos_EXP.csv')
print('LOG-EXP media M:',delta.mean(),'victorias:',int((delta>0).sum()),'p bilateral exacto:',wilcoxon(delta,method='exact').pvalue)
print('Baseline: no recalculable sin sus curvas originales; referencias redondeadas en Anexos/cuadros.')
