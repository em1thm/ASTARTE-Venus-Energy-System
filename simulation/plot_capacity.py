"""Optional figure. Run with matplotlib from any directory after capacity_replay.py."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt

root = Path(__file__).parent
with (root/'capacity_summary.csv').open() as f:
    data = {(int(r['actual_ah']),r['policy']): r for r in csv.DictReader(f)}
keys = ['stop','nominal','larger_reserve','matched_charge','lower_capacity']
names = ['Stop after loss','20 Ah   /   20%','20 Ah   /   30%','20 Ah   /   36%','16 Ah   /   20%']
ink, accent, muted = '#142B3F','#007065','#486071'
fig = plt.figure(figsize=(10,5.1),facecolor='white')
def label(x,y,s,size=11,color=ink,bold=False,ha='left'):
    fig.text(x,y,s,color=color,weight='bold' if bold else 'normal',size=size,ha=ha,va='center')
label(.045,.93,'ASTARTE     /     CAPACITY REPLAY                                          60-DAY MISSION',10,accent,True)
label(.045,.833,'How often do all required services survive?',20,ink,True)
label(.045,.747,'Each column tests the same 60 possible source-loss dates. Each cell counts complete missions.',11,muted)
label(.045,.643,'Plan   /   reserve',10,muted,True)
caps = [14,16,17,18,19,20]
for j,c in enumerate(caps):
    x = .294+j*.093
    label(x,.643,f'{c} Ah',10,muted,True,'center')
    for i,k in enumerate(keys):
        y = .55-i*.089
        n = int(data[c,k]['complete'])
        bg = accent if n==60 else ('#FFE7CF' if n<12 else '#DCE9EC')
        fig.add_artist(plt.Rectangle((x-.044,y-.041),.088,.082,transform=fig.transFigure,color=bg,lw=0))
        label(x,y,str(n),12,'white' if n==60 else ink,True,'center')
label(.885,.662,'Mean drives',10,muted,True,'center')
label(.885,.625,'at 16 Ah',10,muted,True,'center')
for i,(k,n) in enumerate(zip(keys,names)):
    y = .55-i*.089
    label(.045,y,n,11,ink,i==4)
    label(.885,y,f"{float(data[16,k]['mean_drives']):.2f}",12,ink,i==4,'center')
label(.045,.095,'Columns show simulated capacity per cell. Drive averages include incomplete missions.',10,muted)
label(.045,.049,'One permanent source loss, equal weighting by day. Counts describe this grid only.',10,muted)
fig.savefig(root/'capacity.png',dpi=170)
