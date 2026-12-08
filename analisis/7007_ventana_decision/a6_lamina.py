import pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

AZUL,NAR,GRIS,TINTA,SEC,REJ = '#257de0','#f47230','#9aa0a6','#191919','#666666','#f2f2f2'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})

b8  = pd.read_csv('evento_intracliente_pooled.csv',     index_col=0) * 100
b14 = pd.read_csv('evento_intracliente_pooled_b14.csv', index_col=0) * 100
comp = pd.read_csv('composicion_top.csv')
V = 'ctarjeta_debito_transacciones'

def marco(ax, titulo, bajada):
    for sp in ['top','right']: ax.spines[sp].set_visible(False)
    for sp in ['bottom','left']: ax.spines[sp].set_color('#cccccc')
    ax.tick_params(colors=SEC, length=0); ax.yaxis.grid(True, color=REJ, zorder=0)
    ax.set_axisbelow(True)
    ax.text(0, 1.165, titulo, transform=ax.transAxes, fontsize=12.5, fontweight='bold', color=TINTA)
    ax.text(0, 1.015, bajada, transform=ax.transAxes, fontsize=9, color=SEC, va='bottom')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f'{v:.0f}%' if v >= 0 else ''))

fig, (a1,a2,a3) = plt.subplots(1,3, figsize=(16,5.8), dpi=150)
fig.patch.set_facecolor('white')

# 1 --- el quiebre se mueve con la base: no hay ventana
for df, col, lab, base in [(b14, AZUL, 'Base: 14 a 12 meses antes', (-14,-12)),
                           (b8,  NAR,  'Base: 8 a 6 meses antes',   (-8,-6))]:
    s = df[V].dropna()
    a1.axvspan(base[0]-.35, base[1]+.35, color=col, alpha=.10, zorder=0)
    a1.plot(s.index, s.values, color=col, lw=2.4, marker='o', ms=5, zorder=3, label=lab)
a1.axhline(100, color=TINTA, lw=1.1, zorder=2)
a1.text(.985,.985,'Cada curva es plana sobre su propia base y cae\ndesde el primer mes que queda afuera.\nMovés la base y se mueve el "quiebre".',
        transform=a1.transAxes, ha='right', va='top', fontsize=9.5, color=TINTA, linespacing=1.45)
a1.set_xlim(-14.7,.7); a1.set_ylim(-6,136); a1.set_xticks(range(-14,1,2))
marco(a1, '1. No hay un mes en que empiece',
      'Transacciones con tarjeta de débito de los que se van, contra\nsu propio nivel de base y contra los que se quedan.')
a1.set_xlabel('Meses antes del último mes del cliente', color=SEC, fontsize=10)
a1.legend(frameon=False, fontsize=9.5, loc='lower left', labelcolor=SEC)

# 2 --- no dan de baja productos, dejan de usarlos
for v, col, lab in [('cproductos', GRIS, 'Productos contratados'),
                    ('mautoservicio', AZUL, 'Plata que sacan por autoservicio'),
                    (V, NAR, 'Transacciones con tarjeta de débito')]:
    s = b14[v].dropna()
    a2.plot(s.index, s.values, color=col, lw=2.4, marker='o', ms=4.5, zorder=3, label=lab)
a2.text(.38, b14['cproductos'].dropna().iloc[-1], '97%', color=GRIS, fontsize=11, va='center', fontweight='bold')
a2.text(.38, 3, 'casi 0%', color=TINTA, fontsize=10.5, va='center', fontweight='bold')
a2.axhline(100, color=TINTA, lw=1.1, zorder=2)
a2.set_xlim(-14.7,2.6); a2.set_ylim(-6,136); a2.set_xticks(range(-14,1,2))
marco(a2, '2. No se dan de baja: dejan de usar',
      'Mismo cálculo, tres variables. El cliente conserva los productos\nhasta el final; lo que se apaga es el uso.')
a2.set_xlabel('Meses antes del último mes del cliente', color=SEC, fontsize=10)
a2.legend(frameon=False, fontsize=9.5, loc='lower left', labelcolor=SEC)

# 3 --- el deterioro no dice cuando
g = comp.groupby('grupo')[['captura_pct','en_el_mes']].mean()
ORD = ['BAJA+2 (el objetivo)','se va en 3-8 meses','se queda']
NOM = ['BAJA+2\nel objetivo','Se va, pero\nen 3 a 8 meses','Se queda']
COL = [NAR, AZUL, GRIS]
vals = [g.loc[k,'captura_pct'] for k in ORD]
a3.bar(range(3), vals, color=COL, width=.6, zorder=3)
for i,k in enumerate(ORD):
    a3.text(i, vals[i]+2.2, f'{vals[i]:.0f}%', ha='center', fontsize=15, fontweight='bold', color=COL[i])
    a3.text(i, -6.5, f'{g.loc[k,"en_el_mes"]:,.0f} clientes'.replace(',','.'), ha='center', fontsize=9, color=SEC)
a3.plot([0,0,1,1],[66,70,70,66], color=TINTA, lw=1)
a3.text(.5, 72.5, 'casi no se distinguen', ha='center', fontsize=10, color=TINTA, fontweight='bold')
a3.set_xticks(range(3)); a3.set_xticklabels(NOM, fontsize=10.5, color=TINTA)
a3.set_ylim(-13,86); a3.set_yticks(range(0,61,20))
marco(a3, '3. Separa deterioro, no fecha de salida',
      'Qué parte de cada grupo entra en los 11.000 clientes más\ndeteriorados del mes. Promedio de 202005, 202008 y 202011.')
a3.spines['bottom'].set_visible(False); a3.tick_params(axis='x', pad=8)

fig.suptitle('El deterioro no arranca cinco meses antes: viene de mucho más atrás y nunca marca una fecha',
             x=.032, ha='left', fontsize=17, fontweight='bold', color=TINTA)
fig.text(.032,.915,'Estudio de evento sobre competencia_02: 23 meses ancla, 20.692 bajas alineadas por su último mes, '
         'contra clientes que siguen en los mismos meses calendario.', fontsize=10, color=SEC)
plt.tight_layout(rect=(0,0,1,.845), w_pad=3.2)
plt.savefig('ventana_decision.png', bbox_inches='tight', facecolor='white')
print('ok')
