import pandas as pd, numpy as np, matplotlib.pyplot as plt, io, runpy
exec(open('r.py').read().split("print('== Ganancia")[0])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,axes=plt.subplots(1,3,figsize=(14,5.2),dpi=150,sharey=True); fig.patch.set_facecolor('white')
NOM={'d_drogaB':'Droga B\n(Grupo B)','d_escalon':'Escalón 202010\n(propuesta)','d_control':'Control\n(escalón en 2019)'}
ORD=['d_control','d_drogaB','d_escalon']
for ax,mes in zip(axes,[202104,202105,202106]):
    s=p.loc[mes]
    for i,b in enumerate(ORD):
        v=s[b].values; med=np.median(v); gana=(v>0).sum()
        col='#257de0' if (gana==5) else ('#f47230' if gana<=2 else '#9aa0a6')
        ax.scatter(v,[i]*len(v),s=60,color=col,zorder=3,alpha=.85)
        ax.plot([med,med],[i-.22,i+.22],color=col,lw=3,zorder=4)
        ax.text(29,i+.30,'%d/5'%gana,ha='right',va='center',fontsize=9.5,color=col)
    ax.axvline(0,color='#191919',lw=1.2,zorder=2)
    ax.set_yticks(range(3)); ax.set_ylim(-.6,2.7); ax.set_xlim(-30,30)
    for sp in ['top','right','left']: ax.spines[sp].set_visible(False)
    ax.spines['bottom'].set_color('#cccccc'); ax.tick_params(colors='#666666',length=0)
    ax.xaxis.grid(True,color='#f2f2f2',zorder=0)
    ax.set_title('Se mide en %s'%mes,fontsize=12,color='#191919',pad=8,
                 fontweight='bold' if mes==202106 else 'normal')
axes[0].set_yticklabels([NOM[b] for b in ORD],fontsize=10.5)
axes[1].set_xlabel('Diferencia de ganancia contra el baseline, por semilla (millones)',color='#666666')
axes[2].text(28,2.0,'',ha='right')
fig.suptitle('El escalón en 202010 gana, pero solo en 202106',x=0.045,ha='left',fontsize=16,fontweight='bold',color='#191919')
fig.text(0.045,0.90,'Experimento corto: 5 semillas pareadas, hiperparámetros fijos. Cada punto es una semilla; la barra es la mediana.',
         fontsize=10,color='#666666')
plt.tight_layout(rect=(0,0,1,.88)); plt.savefig('/mnt/user-data/outputs/ablacion_3meses.png',bbox_inches='tight')
