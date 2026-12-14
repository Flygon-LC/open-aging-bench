# ratio-group-and-shrink-loo

Tried: ways to change the open least-absolute line of MYH7 against 1/age, which keeps MYH1 on the larger side of its largest gap and the other columns at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: set MYH2 to the MYH7 prediction divided by a least-absolute line for the MYH7/MYH2 ratio; fit MYH7 on the logit scale and map it back to a percentage; shrink the MYH7 line toward its training median, with the weight chosen inside the left-out fold from 0, 1/2, and 1; add an aged/young indicator beside 1/age; replace the non-MYH7 columns by the median of the same age group; take the median of the nearest training ages, with the neighbor count chosen inside the fold; and a hinge in age, with the kink at the midpoint of the largest gap among the training ages.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| MYH2 set from the MYH7/MYH2 ratio | 4.77 |
| MYH7 fit on the logit scale | 4.85 |
| shrink of the MYH7 line, weight chosen inside the fold | 4.86 |
| 1/age plus an aged/young indicator | 5.09 |
| age-group medians for the hybrid column and MYH2 | 5.37 |
| nearest training ages, count chosen inside the fold | 5.96 |
| age-group medians for every column except MYH7 | 6.59 |
| hinge at the largest gap in the training ages | 6.61 |

Why it did not work, or what to try next: the ratio row is lower only when the line is fit on six donors and scored on the seventh. Inside each of those folds, a further leave-one-out prefers MYH2 at its median, every time. One of those inner fits is also unstable, because one young donor's MYH2 share is under one percent and the ratio blows up. The logit change is about a hundredth of a percentage point. The shrink picks full weight in every fold, so it is the open line. The age-group medians, the neighbor median, and the hinge are all worse: the two aged donors are not enough to carry a separate level, and the age gap between 35 and 55 is too wide for a kink or a neighbor rule. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
