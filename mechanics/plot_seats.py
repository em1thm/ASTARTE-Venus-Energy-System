"""Show the motion per active support for the positive mismatch case."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

folder=Path(__file__).parent
with (folder/'seats.csv').open() as f:
    rows=[r for r in csv.DictReader(f) if r['beam']=='1' and r['shell_ppm']=='8.8'
          and r['beam_ppm']=='17' and r['axial_limit_mm']=='1.0']
ink,blue,red='#203545','#305eb1','#b84224'
fig,axes=plt.subplots(1,2,figsize=(9,4.4),sharey=True)
fig.subplots_adjust(left=.105,right=.96,bottom=.21,top=.675,wspace=.24)
fig.text(.046,.875,'Sharing the motion halves the travel at each seat',fontsize=18,
         fontfamily='DejaVu Serif',color=ink)
fig.text(.046,.805,'Beam 01    /    8.8 ppm/K cover    /    17 ppm/K beam    /    axial travel in mm',
         color=ink,fontfamily='monospace',fontsize=9)
for ax,datum,title in zip(axes,['local','common'],['Beam midpoint','Cover centre']):
    ax.set_title(title,loc='left',fontsize=11,color=ink)
    ax.axhline(1,color='#656970',ls=':',lw=1)
    for layout,col in [('one',red),('both',blue)]:
        data=[(float(r['temperature_C']),float(r['axial_demand_mm'])) for r in rows
              if r['layout']==layout and r['datum']==datum]
        x,y=zip(*data)
        ax.plot(x,y,'o-',color=col,lw=1.8,ms=4)
        ax.text(475,y[-1]+.08,f'{y[-1]:.4f}',color=col,va='center',fontsize=9)
    ax.set(xlim=(5,585),ylim=(-.08,2.21),xticks=x)
    ax.set_xlabel('Temperature (°C)',fontsize=9)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,colors=ink)
    ax.grid(axis='y',color='#e0e2e6',lw=.6)
    ax.set_axisbelow(True)
fig.text(.046,.038,'One moving seat',color=red)
fig.text(.29,.038,'Two moving seats',color=blue)
fig.text(.56,.038,'Dotted line = 1 mm trial limit',color=ink)
fig.savefig(folder/'seats.png',dpi=165)
