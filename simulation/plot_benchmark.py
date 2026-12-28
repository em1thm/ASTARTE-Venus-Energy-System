"""Optional plot. Regenerate load_benchmark.csv first."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root/'load_benchmark.csv').open() as f:
    amps = {(r['phase'], int(r['sources'])): 1000*float(r['cell_a'])
            for r in csv.DictReader(f) if float(r['soc']) == .5}
from load_benchmark import protocol
pulse = 1000*protocol()[1]
phases = ['standby', 'science', 'radio', 'drive']
ink, red, blue = '#172D37', '#A94322', '#176D78'
fig, ax = plt.subplots(figsize=(9,3.8))
fig.subplots_adjust(left=.15, right=.96, top=.73, bottom=.20)
fig.text(.035,.9,'Current per cell at half charge',color=ink,size=17,weight='bold')
fig.text(.035,.815,'Two sources',color=blue,size=11)
fig.text(.205,.815,'One source',color=red,size=11)
ax.set_xscale('log')
ax.set_xlim(.9,4300)
ax.set_ylim(-.55,3.55)
ax.axvline(pulse,ls='--',lw=1,color=ink)
ax.text(pulse,3.7,f'{pulse:.2f} mA   /   estimated test pulse',color=ink,ha='left',size=10)
for y,phase in enumerate(phases[::-1]):
    a,b = amps[phase,2],amps[phase,1]
    ax.plot([a,b],[y,y],color='#8B949A',lw=1.5)
    for v,c,h,d in [(a,blue,'right',-9),(b,red,'left',17 if phase=='science' else 9)]:
        ax.plot(v,y,'o',color=c,ms=7)
        ax.annotate(f'{v:.3g}' if v<100 else f'{v:.0f}',(v,y),(d,0),
                    textcoords='offset points',ha=h,va='center',color=c,size=11)
ax.set_yticks(range(4),[s.capitalize() for s in phases[::-1]])
ax.set_xticks([1,10,100,1000],['1','10','100','1,000'])
ax.tick_params(which='both',length=0,colors=ink,labelsize=11)
ax.spines[:].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis='x',color='#E2E6E7')
ax.set_xlabel('mA per cell  /  logarithmic scale',color=ink,labelpad=7)
fig.savefig(root/'load-benchmark.png',dpi=165)
