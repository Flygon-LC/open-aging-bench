# training-loo-age-models

Tried: age-group medians, age nearest neighbors, an ordinary-least-squares line in age for every fiber column, and the same line on each subset of columns. After a slope, shares were scored both raw and after clipping at zero and rescaling to 100. Each fit used only the seven training donors. The comparison is leave-one-out: one training donor held out, the fit redone on the other six, mean absolute error in percentage points.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| training median of each column | 6.03 |
| median inside `age_group` | 7.95 |
| age line on all four columns, then rescaled | 7.11 |
| one nearest training age | 9.97 |
| two nearest training ages | 8.12 |
| age line on MYH7 only, not rescaled | 5.60 |
| age line on MYH7 only, then rescaled | 5.69 |
| age lines on MYH2 and MYH7, then rescaled | 5.69 |

The MYH7 column is the only one with a strong age correlation on these seven donors (about 0.85). MYH1, MYH2, and the hybrid column are weak. Adding any of them to the MYH7 line does not lower the leave-one-out error.

Why it did not work, or what to try next: the age slope on MYH7 is already the open method in pull request 32 (`submissions/cell-loss-fibers/myh7-age-slope.py`). A second file that moves only that column would repeat it. The other shapes are worse on the training donors, including the group medians, which look plausible and then lose because each age group has too few donors. Held-out percentages were not read and were not used to pick a fit. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`.
