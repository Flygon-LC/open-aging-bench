# outlier-refit-loo

Tried: robust and local variants of an age fit for the slow-fiber column, on the seven training donors only. The comparison is leave-one-out mean absolute error in percentage points over the four fiber columns. One training donor is held out, the fit is redone on the other six, and that donor is scored. Held-out donor percentages were not read.

The variants were: refit the inverse-age line for MYH7 after setting aside the training donor with the largest absolute residual from a first fit; a local linear fit in inverse age (tricube weights, several bandwidths); a piecewise-constant MYH7 level whose age cut is re-chosen inside each left-out fold; a line for the gap MYH7 minus MYH2 against inverse age; and one principal component of the four columns against inverse age. In every case the columns that the fit does not move stay at their training median.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| MYH7 linear in 1/age, all six remaining donors | 5.04 |
| same line, largest residual donor removed, then refit | 4.89 |
| local linear in 1/age, bandwidth 10 years | 5.17 |
| local linear in 1/age, bandwidth 40 years | 5.12 |
| local linear in 1/age, bandwidth 80 years | 5.04 |
| piecewise-constant MYH7, cut re-chosen inside the fold | 5.83 |
| MYH7 minus MYH2 linear in 1/age | 5.27 |
| first principal component linear in 1/age | 7.05 |

On the full training table the donor set aside by the residual rule is M5 (residual about 4.4 percentage points). The refit is still an intercept plus a coefficient over age.

Why it did not work, or what to try next: the residual refit is the same inverse-age curve as the open reciprocal method, with one training donor removed. At the ages in the public test table the slow-fiber prediction moves by less than one percentage point, so it was not filed as a second copy of that curve. The local, piecewise, gap, and principal-component fits do not beat the reciprocal line under the same leave-one-out. The principal-component fit is worse because it also moves columns that have no stable age line on these donors. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-reciprocal-age`.
