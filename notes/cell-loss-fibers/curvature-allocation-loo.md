# curvature-allocation-loo

Tried: other ways to use age on the seven training donors, after the training-median baseline and the two open MYH7 methods (an ordinary-least-squares line in age, and an ordinary-least-squares line in 1/age). Each fit was redone with one training donor left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The shapes were: MYH7 against log age, square-root age, and age squared; a Theil–Sen line of MYH7 on age; a Gaussian kernel on age for MYH7; linear interpolation of the age-wise median of MYH7; an isotonic fit of MYH7; an inverse-age line on MYH7 together with MYH2, or with MYH2 and the hybrid column; moving the other columns by the MYH7 change (equal shares, shares proportional to the training median, or the whole change taken from the hybrid column); and an inverse-age line on MYH2 shrunk toward its training median, with the shrink chosen inside the left-out fold.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| training median of each column | 6.03 |
| MYH7 linear in age | 5.55 |
| MYH7 linear in 1/age | 5.04 |
| MYH7 linear in log age | 5.29 |
| MYH7 linear in square-root age | 5.44 |
| MYH7 quadratic in age | 5.71 |
| Theil–Sen line of MYH7 on age | 6.13 |
| age kernel for MYH7, bandwidth 8 years | 5.52 |
| age kernel for MYH7, bandwidth 12 years | 5.69 |
| interpolate the median MYH7 at each training age | 5.12 |
| isotonic MYH7 | 5.13 |
| inverse-age lines on MYH7 and MYH2 | 5.19 |
| inverse-age lines on MYH7, MYH2, and the hybrid column | 6.13 |
| give the MYH7 change in equal parts to the other three columns | 5.48 |
| take the MYH7 change out of the hybrid column | 5.18 |
| shrink an inverse-age line on MYH2, shrink re-chosen in each left-out fold | 5.07 |

Why it did not work, or what to try next: on these seven donors the inverse-age line for MYH7 is the best of the shapes above, and it is already the open method that keeps the other columns at their training medians. Adding a second column, or spending the MYH7 change on the other columns, raises the leave-one-out error. A shrink of the MYH2 line looks a little better when the shrink is chosen on all seven donors at once, and a little worse when the choice is repeated inside each left-out fold, so that gain does not survive. Least absolute deviations on the same 1/age line is only a tenth lower and is the same curve, so it was not filed as another method. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open methods `myh7-age-slope` and `myh7-reciprocal-age`.
