# How to evaluate the bench runs

The tolerances and repeat counts in this folder are proposed screening choices. Record the version, instrument budget and acceptance limits before collecting readings. Keep raw files, dates, operator, apparatus IDs, ambient conditions, photos, exclusions and calibration records together. Archive a filled sheet separately. The supplied CSV contains only the schedule.

## One uncertainty budget per reported residual

1. Write the residual as measured output minus prediction. For each input, record its unit, estimate and standard uncertainty in [budget.csv](budget.csv). Use calibration certificates and relevant instrument specifications. Divide a quoted expanded uncertainty by its stated coverage factor. For an interval of ±a with a defensible uniform distribution, use a/√3. For a digital step d, the rounding half-width is d/2.
2. Determine sensitivity by changing one input at a time by plus and minus its standard uncertainty and recalculating the residual. Half the difference gives its signed contribution in the output unit. Keep the other independent inputs fixed. A zero reading reused in two quantities is one shared input.
3. Combine independent contributions in quadrature. Include covariance for correlated inputs. If correlation is unknown, sum the absolute contributions within that group before combining independent groups. Retain the largest combined non-repeatability standard uncertainty for each result. Do not divide this shared component by the number of readings. Avoid counting a component twice if the repeats already capture it.
4. The analyser uses five independent setup blocks. For each residual it calculates mean error e and the sample standard deviation s. The screening half-width is `U = 2 × sqrt(s²/5 + u_sys²)`. The factor two is an engineering convention here. Five repeats alone do not justify a specific coverage probability. If the linear approximation is inadequate, report the result as unresolved pending a revised budget.

| Decision | Condition for tolerance T |
|---|---|
| Within | Absolute mean error plus U is at most T |
| Outside | Absolute mean error minus U exceeds T |
| Unresolved | The uncertainty interval crosses the limit |

The script checks the required schedule, missing and nonfinite readings, selected setup limits and residuals. Instrument calibration, independence and the uncertainty budget require separate review. Keep every failed attempt. Repeat after resolving a setup issue, without changing acceptance limits to fit the data.

## Inputs specific to this setup

For each terminal voltage and current residual include meter calibration, open-circuit voltage, path resistance, electronic load setting, lead drop and synchronisation. Use the two separate output units in `u_sys_V` and `u_sys_A`. For the seat check include axial scale, normal adjustment, angle, alignment and common zero.

[Measurement uncertainty guidance from NIST](https://physics.nist.gov/cuu/Uncertainty/combination.html) · [Coverage factor](https://physics.nist.gov/cuu/Uncertainty/coverage.html)
