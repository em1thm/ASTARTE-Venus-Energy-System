# What happens when the support beam heats up?

Two beams in the November CAD assembly end flush against the inner faces of a faceted cover. The fit is exact at the reference temperature. If the beams expand faster than the cover, the first design question is where the joint allows them to move.

![Cross-section of the cover and one beam, with normal margin versus temperature](section.png)

The plus signs locate two alternative expansion origins. The CAD cut shows one beam and the cover. The graph uses the full three-dimensional geometry of their contact surfaces.

## What the STEP file contains

The complete assembly has 303 solids. The [reduced STEP file](interfaces.step.gz) preserves the cover and the two beams in millimetres at their original coordinates. Decompress it before opening it in CAD. The Python script reads the compressed file directly.

| Quantity measured in CAD | Value |
|---|---:|
| Cover centre, mm | (0, 45, 97) |
| Inner and outer faces | 60 triangular faces each |
| Centre to inner plane | 210.161 mm |
| Centre to outer plane | 215.161 mm |
| Face-normal thickness | 5.000 mm |
| Beam section before end cuts | 16 × 10 mm |
| Beam centre lines | y = 0 and 90 mm, z = −36 mm |

The [earlier pressure calculation](../engineering/04-mechanical-analysis.md) uses an equivalent sphere with an outer radius of 502.22 mm derived from the historical volume. The 5 mm faceted cover here serves a different purpose. The spherical buckling result cannot rate this cover or establish that a sealed inner vessel fits. Pressure loading remains outside this experiment.

## One geometry, two mounting assumptions

Use uniform temperatures of 25, 150, 300 and 465 °C. At 25 °C both beams touch the cover with zero common volume. The trial expansion coefficients are 8.8 and 17 micrometres per metre per kelvin, as in the [earlier materials screening](../engineering/04-mechanical-analysis.md). These constant values illustrate a mismatch. Actual properties over the temperature range are unknown.

**Local datum.** The midpoint of each nominal beam follows the expanding cover. The rest of the beam expands freely about that moving point.

**Common centre.** Both solids expand about the same cover centre. This changes the motion normal to the sloping faces. It represents an alternative mounting assumption, not a measured restraint.

For each inner plane use a unit normal $n_i$ pointing out of the cavity and a distance $d_i$ from the cover centre. Let $v$ be a beam vertex and $a$ its expansion origin, both relative to that centre. With cover and beam scale factors $s_c$ and $s_b$, each given by $1+\alpha\Delta T$, the closest signed plane margin is

$$
g=\min_{i,v}\left[s_c d_i - n_i\cdot\left(s_c a+s_b(v-a)\right)\right].
$$

The faceted cavity is convex and the beams have planar faces, so checking the vertices against the 60 half-spaces is sufficient here. A negative value means the freely expanded shapes would intersect. It measures penetration normal to a facet. Actual contact stresses require stiffness, loads and a joint model.

## Results at 465 °C

| Cover / beam coefficients in ppm/K | Local margin | Common-centre margin |
|---|---:|---:|
| 8.8 / 17 | −0.428 mm | −0.758 mm |
| 8.8 / 8.8 | 0.000 mm | 0.000 mm |
| 17 / 8.8 | +0.428 mm | +0.758 mm |

Both beams give the same result. For the first row a separate solid intersection in Open CASCADE gives 183.47 mm³ per beam for the local datum and 324.88 mm³ for the common centre. Both checks share the same CAD geometry. The 48 rows in [margin.csv](margin.csv) span two beams, two mounting assumptions, three material pairings and four temperatures.

**Design decision.** Keep the cover geometry as a reference. Before specifying a clearance, compare a guided sliding seat with a fixed seat using the actual load path from module carrier to beam to cover. A free gap would interrupt support, and a rigid joint could develop reaction loads. The next useful inputs are the attachment drawing, temperature-dependent material curves and differential temperatures. The full battery and carrier are absent from this reduced model.

## Reproduce

From the repository root, using Python 3.12 in an isolated environment. The last command uses Matplotlib to regenerate the section.

~~~sh
python -m pip install cadquery==2.7.0 matplotlib==3.10.8
python mechanics/fit.py
python -m unittest discover -s mechanics
python mechanics/section.py
~~~

[Calculation](fit.py) · [Tests](test_fit.py) · [Thermal strain reference, University of Illinois](https://mechref.engr.illinois.edu/sol/axial.html)

**Hand check.** For the common centre, the initial contact point lies on a plane 210.161 mm from the centre. Calculate the free margin as $210.161(8.8-17)\times10^{-6}(465-25)$ mm. Explain why the local case uses a different distance projected on the same normal.

Source assembly: `ASTARTE_V2_COMPLETE_SHELL_SUPPORTS.step`. SHA-256: `d887fa83eca6f8e57ae677ca9b72b7838e3c9c377fc6b6523f34853f8cb7c25e`. The subset was re-exported with CadQuery. Its checksum differs from the source.
