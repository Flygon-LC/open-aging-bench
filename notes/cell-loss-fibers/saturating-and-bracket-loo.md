# saturating-and-bracket-loo

Tried: shapes for the slow-fiber column that are not a straight line in age or in 1/age, and one interpolation of the whole fiber row. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The shapes were: an exponential, MYH7 written as a constant times an exponential of age, fit by least squares on the log of MYH7; a logistic curve between the lowest and highest training MYH7, with the midpoint and the width chosen on the donors in the fit; linear interpolation of the median row at each distinct training age, including past the ends; the same interpolation for MYH7 only, with the other columns at their training median; and a line MYH7 = a + b times age to a power, with the power re-chosen inside each left-out fold from a small grid.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| MYH7 linear in 1/age | 5.04 |
| exponential in age | 5.68 |
| logistic between the training minimum and maximum | 5.30 |
| interpolate the whole median row between bracketing ages | 8.36 |
| interpolate MYH7 only, other columns at the training median | 5.09 |
| power of age re-chosen inside the fold | 5.09 |

Why it did not work, or what to try next: none of these beats the open reciprocal fit. The exponential bends the wrong way for these donors: the slow-fiber share rises quickly at young ages and then flattens, which is what 1/age already does, and an exponential keeps accelerating. The logistic has a midpoint and a width to choose and, with only six donors in each fit, that choice does not pay for itself. Interpolating the whole row copies donor-to-donor noise in MYH1 and the hybrid column, which age does not organize. Choosing the power inside the fold lands next to the reciprocal and does not improve on it, so it was not filed as another copy of that curve. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-reciprocal-age`.
