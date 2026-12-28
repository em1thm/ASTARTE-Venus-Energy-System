"""Draw XZ sections from the archived solids. Requires CadQuery and Matplotlib."""
from pathlib import Path
import cadquery as cq
from OCP.BRepTools import BRepTools_WireExplorer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib import rcParams
rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#1d2835'})
INK='#283846'
RED='#c14226'
BLUE='#2b60af'
GREY='#c5cbd0'
PAPER='#faf9f5'


def section(ax, shape, color, edge=INK):
    cut=cq.Workplane("XZ").newObject([shape]).section(0).val()
    for f in cut.Faces():
        for w in [f.outerWire(),*f.innerWires()]:
            explorer=BRepTools_WireExplorer(w.wrapped)
            points=[]
            while explorer.More():
                p=cq.Vertex(explorer.CurrentVertex()).Center()
                points.append((p.x,p.z))
                explorer.Next()
            ax.add_patch(Polygon(points,facecolor=color if w.isSame(f.outerWire()) else PAPER,
                                 edgecolor=edge,linewidth=.8))
    ax.set_aspect('equal')
    ax.axis('off')


def note(fig,x,y,msg,sz=10,color=INK):
    fig.text(x,y,msg,color=color,fontsize=sz,family='DejaVu Sans Mono')


def finish(fig):
    fig.savefig(Path(__file__).with_name('section.png'),dpi=170,facecolor=PAPER)

from fit import parts, planes, margin
cover,beams=parts()
inside=planes(cover)
fig=plt.figure(figsize=(10.3,5.55))
note(fig,.04,.925,'ASTARTE     /     BEAM 01                              SECTION Y = 0 mm',10,BLUE)
fig.text(.04,.827,'A flush fit changes as the parts heat up',size=20,family='DejaVu Serif')
ax=fig.add_axes([.035,.101,.375,.65])
section(ax,cover,GREY)
section(ax,beams[0],BLUE)
ax.set(xlim=(-240,240),ylim=(-140,332))
ax.plot(0,97,'+',ms=10,color=INK)
ax.plot(0,-36,'+',ms=9,color='white')
ax.annotate('cover centre',(0,97),(23,127),fontsize=9)
ax.annotate('beam datum',(0,-36),(-63,7),fontsize=9)
ax=fig.add_axes([.525,.245,.415,.405],facecolor=PAPER)
for datum,color in [('local',BLUE),('common',RED)]:
    temps=[25,150,300,465]
    ys=[margin(inside,beams[0],t,8.8,17,datum) for t in temps]
    ax.plot(temps,ys,'o-',lw=1.6,ms=4,color=color)
    ax.annotate(f'{ys[-1]:.3f}',(465,ys[-1]),(5,-3),textcoords='offset points',color=color,size=9)
ax.set(xlim=(20,545),ylim=(-.84,.045),xticks=temps,yticks=[0,-.2,-.4,-.6,-.8])
ax.set_xlabel('Temperature (°C)')
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=6)
ax.grid(axis='y',color='#d8d8d8',lw=.65)
note(fig,.518,.716,'Minimum normal margin (mm)',10)
note(fig,.52,.095,'Beam datum',9,BLUE)
note(fig,.72,.095,'Cover centre',9,RED)
note(fig,.044,.044,'Cold geometry at left. Negative values indicate free-expansion interference.',9)
finish(fig)
