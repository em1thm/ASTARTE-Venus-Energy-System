"""Draw the service record for 60 different source loss dates."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root/'drive_windows.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['capacity_ah']=='16' and r['limit_a']=='2.0']
ink, rust, paper = '#253c58', '#af411c', '#faf9f4'
fig,ax = plt.subplots(figsize=(10,3.45),facecolor=paper)
fig.subplots_adjust(left=.19,right=.89,bottom=.19,top=.69)
ax.set_facecolor(paper)
fig.text(.045,.86,'Can the rover keep all 60 service days?',size=20,family='serif',color=ink)
fig.text(.045,.755,'16 Ah cells   /   2 A per string   /   each square represents one possible day of source loss',color=ink,size=11)
for y,(key,name) in enumerate([('spread','37.5 W × 10 min'), ('short','75 W × 5 min'), ('full','75 W × 10 min')]):
    series=[r for r in rows if r['mode']==key]
    ok=[int(r['full_days'])==60 for r in series]
    ax.scatter([int(r['loss_day']) for r in series],[y]*len(series),
               marker='s',s=51,color=[ink if x else rust for x in ok],linewidths=0)
    ax.text(-1,y,name,va='center',ha='right',size=11,color=ink)
    ax.text(62,y,f'{sum(ok)} / 60',va='center',weight='bold',size=11,color=ink)
ax.set_xticks([1,10,20,30,40,50,60])
ax.tick_params(axis='x',length=0,colors=ink)
ax.set_yticks([])
ax.set_xlim(.5,60.5)
ax.set_ylim(-.6,2.6)
ax.spines[:].set_visible(False)
fig.text(.19,.042,'■  All required loads served',size=10,color=ink)
fig.text(.47,.042,'■  At least one required load missed',size=10,color=rust)
fig.savefig(root/'drive-windows.png',dpi=150)
