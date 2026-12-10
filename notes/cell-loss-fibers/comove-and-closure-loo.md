# comove-and-closure-loo

Tried: ways to move a second fiber column, or to force the four percentages to add up, after the open inverse-age fit for MYH7. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: take the change in MYH7 away from MYH2, so the two columns trade one for one; move MYH2 in proportion to that same change, with the proportion equal to the ratio of their covariances with 1/age; rescale a finished prediction so the four columns add to the median training row sum; build the row as the inverse-age MYH7 plus the leftover mass split in the proportions of the other three training medians; and replace age by its rank among the training ages before fitting the MYH7 line. Six of the seven training rows already add to about 100. One young row adds to 97.34. The correlation of the row sum with age on these seven donors is about 0.52, and it is that one row.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| MYH7 linear in 1/age, other columns at the training median | 5.04 |
| move MYH2 with MYH7, in the covariance ratio | 5.14 |
| line of MYH7 on the rank of age | 5.29 |
| inverse-age MYH7, leftover mass split by the other medians | 5.32 |
| rescale the prediction to the median row sum | 5.51 |
| take the MYH7 change out of MYH2 | 6.30 |

Why it did not work, or what to try next: MYH2 and MYH7 rise together on these donors, so taking the slow-fiber change out of MYH2 pushes MYH2 the wrong way and the error jumps. Moving MYH2 along with MYH7, in the ratio their covariances suggest, still adds error: the MYH2 link is too weak to survive a left-out donor. Forcing the row to add to a constant sum spends that same weak link on the other columns. A line on age rank is a coarser version of the age line and does not beat 1/age. The open reciprocal fit already leaves the other columns at the constant that minimizes absolute error. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-reciprocal-age`.
