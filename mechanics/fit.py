"""Uniform free expansion of the faceted cover and two internal beams. Units mm."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import gzip
import cadquery as cq

HERE = Path(__file__).resolve().parent
CENTER = cq.Vector(0,45,97)
PPM = 1e-6


def parts():
    with TemporaryDirectory() as folder:
        p=Path(folder)/'interfaces.step'
        p.write_bytes(gzip.decompress((HERE/'interfaces.step.gz').read_bytes()))
        shell, first, second = cq.importers.importStep(str(p)).val().Solids()
    if len(shell.Faces())!=120 or (shell.Center()-CENTER).Length>0.001:
        raise ValueError('Check cover geometry and coordinates')
    return shell,[first,second]


def planes(shell):
    """Inner face half-spaces with normals pointing away from the cavity."""
    faces=[]
    for f in shell.Faces():
        radial = f.Center()-CENTER
        normal=f.normalAt()
        if normal.dot(radial)<0:
            normal=normal.multiply(-1)
        faces.append((normal,normal.dot(radial)))
    faces.sort(key=lambda x:x[1])
    inner=faces[:60]
    if max(abs(d-210.161) for n,d in inner)>0.001:
        raise ValueError('Unexpected facet distances')
    if max(abs(d-215.161) for n,d in faces[60:])>0.001:
        raise ValueError('Unexpected outside surface')
    return inner


def margin(inside, beam, temperature, shell_ppm, beam_ppm, datum):
    """Minimum signed normal margin to the scaled cavity, not axial travel."""
    shell_scale=1+shell_ppm*PPM*(temperature-25)
    beam_scale=1+beam_ppm*PPM*(temperature-25)
    if datum=='local':
        # Each neutral point follows the cover. Relative dimensions expand freely.
        y = round(beam.Center().y/90)*90
        anchor=cq.Vector(0,y,-36)
    elif datum=='common':
        anchor=CENTER
    else:
        raise ValueError(datum)
    points=[(anchor-CENTER).multiply(shell_scale)+(v.Center()-anchor).multiply(beam_scale)
            for v in beam.Vertices()]
    return min(d*shell_scale-n.dot(v) for n,d in inside for v in points)


def boolean_crosscheck(shell, beam, datum):
    """Independent volumetric check in the 465 C, 8.8 vs 17 ppm/K case."""
    a=1+440*8.8*PPM
    b=1+440*17*PPM
    anchor = CENTER if datum=='common' else cq.Vector(0,round(beam.Center().y/90)*90,-36)
    cover=shell.translate(CENTER.multiply(-1)).scale(a)
    member=beam.translate(anchor.multiply(-1)).scale(b).translate((anchor-CENTER).multiply(a))
    return sum(s.Volume() for s in cover.intersect(member).Solids())


def study(shell,beams):
    inside=planes(shell)
    for i,beam in enumerate(beams,1):
        for datum in ('local','common'):
            for alpha,beta in ((8.8,17),(8.8,8.8),(17,8.8)):
                for temp in (25,150,300,465):
                    gap=margin(inside,beam,temp,alpha,beta,datum)
                    yield [i,datum,alpha,beta,temp,round(gap,6)]


if __name__=='__main__':
    shell,beams=parts()
    rows=list(study(shell,beams))
    for i,beam in enumerate(beams,1):
        for datum in ('local','common'):
            clash=boolean_crosscheck(shell,beam,datum)
            print(i,datum,round(clash,4),'mm3 at 465 C')
            if clash <= 0:
                raise ValueError('Expected solid intersection')
    with (HERE/'margin.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['beam','datum','cover_ppm_per_K','beam_ppm_per_K','temperature_C',
                    'minimum_signed_normal_margin_mm'])
        w.writerows(rows)
