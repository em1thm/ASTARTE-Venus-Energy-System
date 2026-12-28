# How much motion must a beam seat allow?

The [CAD fit study](README.md) measured interference perpendicular to a sloping face. A guide travelling along the beam axis has to cover a different distance. The distinction matters when the available travel is close to 1 mm.

![Motion per seat for one and two moving ends](seats.png)

[Projection code](seats.py) · [384 combinations](seats.csv) · [Tests](test_seats.py)

## Convert a normal margin to axial travel

The two sloping end faces of each beam have equal and opposite axial components of their unit normals. From the STEP file the magnitude is $c=0.758095$. Moving one seat a distance $u$ along the beam changes its normal clearance by $cu$.

Let $g$ denote the signed free-expansion margin at **each** end of the initially centred beam. A negative margin means interference. If both seats retract equally, each has to move $-g/c$. If one end stays in contact and the whole beam can translate axially, the moving seat must take up both ends' mismatch, $-2g/c$. The second calculation assumes the midpoint can move. If the carrier locks the midpoint, this alternative requires a different restraint model.

| Assumed expansion reference | Normal interference per end | Travel per seat, two moving | Travel at one moving seat |
|---|---:|---:|---:|
| Beam midpoint | 0.4282 mm | 0.5649 mm | 1.1297 mm |
| Cover centre | 0.7583 mm | 1.0002 mm | 2.0004 mm |

The table uses a uniform change from 25 to 465 °C and constant trial coefficients of 8.8 ppm/K for the cover and 17 ppm/K for the beam. Digits are shown to illustrate a rounding problem. A 1 mm limit in the cover-centre case is only about 0.0002 mm below the two-seat calculation. Unmeasured expansion curves and tolerances dominate that difference. Treat the case as borderline.

## Which design should progress?

| Candidate | What the model says | Missing evidence |
|---|---|---|
| Fixed ends | The original free mismatch must be taken up by deformation or contact | Restraint stiffness, reaction loads, creep |
| One moving seat | One interface accommodates the combined mismatch if the beam can translate | Freedom at the carrier, friction, retention |
| Two moving seats | Symmetric motion halves the required stroke at each seat | Centring, differential heating, load transfer |
| Flexure | The same travel demand can serve as a displacement target for a compliant mount | Geometry, strain, stress relaxation and fatigue at temperature |

**Decision.** Compare the two moving-seat concept and a compliant support with the same displacement target. The fixed and flexure rows describe design questions. Only the two sliding layouts have calculated stroke values. NASA's [flexure support example](https://ntrs.nasa.gov/citations/19650000042) illustrates differential expansion in a separate application.

The model tests two beams, two reference points, three coefficient pairs, four temperatures, two layouts and four symmetric stroke limits (±0.5, ±1.0, ±1.5 and ±2.5 mm). A positive travel demand means retraction. A negative demand means extension to maintain contact. The CSV field `accommodated` checks stroke only. The idealised guides have no backlash, friction or spring force. The calculation assumes planar interfaces and symmetric end geometry. A physical support must also carry loads and maintain alignment.

## Reproduce

With the [CAD environment](README.md) active, run from the repository root.

~~~sh
python mechanics/seats.py
python -m unittest discover -s mechanics -p "test_seats.py"
python mechanics/plot_seats.py
~~~

**Hand check.** For the beam-centred case, give each end 0.5 mm of axial motion. The normal correction is $0.5\times0.758095=0.37905$ mm, leaving about 0.0492 mm of interference per end. Changing the direction of travel changes the answer.
