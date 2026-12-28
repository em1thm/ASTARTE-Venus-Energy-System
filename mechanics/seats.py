"""Translate the CAD face-normal mismatch into axial motion of candidate supports."""
from itertools import product
from pathlib import Path
import csv
import fit

BASE = Path(__file__).parent


def axial_factor(beam):
    """Magnitude of each end's unit normal projected onto the beam axis."""
    ends = [f.normalAt().x for f in beam.Faces() if abs(f.normalAt().x)>1e-6]
    if len(ends)!=2 or abs(sum(ends))>1e-6 or min(ends)>=0:
        raise ValueError('Expected two symmetric end faces')
    return max(ends)


def demand(gap_mm, nx, layout):
    """Signed relative displacement at the most mobile seat. Positive = retract."""
    if not 0 < nx <= 1:
        raise ValueError('Invalid direction cosine')
    if layout == 'both':
        return -gap_mm/nx
    if layout == 'one':
        return -2*gap_mm/nx
    raise ValueError('Unknown seat layout')


def residual(gap_mm, nx, layout, travel):
    """Worst signed normal mismatch at the moving end after travel is exhausted."""
    if travel < 0:
        raise ValueError('Nonnegative travel required')
    needed = demand(gap_mm,nx,layout)
    taken = min(travel,max(-travel,needed))
    return (taken-needed)*nx


def study():
    cover, beams = fit.parts()
    faces = fit.planes(cover)
    for index,beam in enumerate(beams,1):
        nx = axial_factor(beam)
        for datum,coefficients,temp in product(('local','common'),
                ((8.8,17),(8.8,8.8),(17,8.8)), (25,150,300,465)):
            shell, member = coefficients
            g = fit.margin(faces,beam,temp,shell,member,datum)
            for layout,travel in product(('one','both'),(0.5,1.0,1.5,2.5)):
                d = demand(g,nx,layout)
                yield dict(beam=index,datum=datum,shell_ppm=shell,beam_ppm=member,
                           temperature_C=temp,layout=layout,axial_limit_mm=travel,
                           normal_margin_mm=g,nx=nx,axial_demand_mm=d,
                           residual_normal_mm=residual(g,nx,layout,travel),
                           accommodated=int(abs(d)<=travel+1e-7))


if __name__=='__main__':
    rows=list(study())
    with (BASE/'seats.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()})
