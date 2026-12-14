# local-weight-and-group-loo

Tried: four ways to use age that are not a single ordinary-least-squares line of MYH7 on age or on 1/age. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The four ways were: the median MYH7 among training donors inside a window of log age, with several window widths; the same inverse-age line for MYH7 with weights proportional to a power of age; predicting the non-slow mass from inverse age and splitting that mass across MYH1, the hybrid column, and MYH2 in the proportions of their training medians; and an inverse-age line fit only on the donors in the same `age_group` as the row being scored (a group median when that group has fewer than three donors).

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| MYH7 linear in 1/age, every remaining donor, equal weight | 5.04 |
| same line, weight proportional to 1/age | 4.99 |
| local median of MYH7, log-age window of 15% to 40% | 5.17 |
| local median of MYH7, log-age window of 60% | 5.71 |
| non-slow mass linear in 1/age, then split by training medians | 5.31 |
| inverse-age line inside the same age group | 5.22 |

Why it did not work, or what to try next: the weighted line is the same inverse-age curve as the open reciprocal method, and the weights change the leave-one-out error by about 0.05, so it was not filed as a second copy. A local median does not beat that line: the window is either too narrow to find two similar donors or so wide that it collapses toward the global median. Splitting the non-slow mass by the training medians is worse because MYH1 is near zero for most training donors and near 23 for two of them, and age does not say which. Fitting a separate line inside `age_group` is worse as well: the aged group has only two training donors, so the held-out aged donor is scored from a single remaining donor. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-reciprocal-age`.
