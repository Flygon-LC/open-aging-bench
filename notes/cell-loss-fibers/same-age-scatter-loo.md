# same-age-scatter-loo

Tried: whether another curve in age can be told apart from the donors who already share an age, and whether the share left over from 100 should be written into one column. The age fit, where it is used, is the open least-absolute line of MYH7 on 1/age, with MYH1 on the larger side of its largest gap and the other columns at their training medians. Each full-table fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

Three of the seven training donors are 35 years old. For each of them the prediction was the median of the other two, using no other donor and no age slope. Separately, the open line was kept and the hybrid column, or MYH2, was set so the four shares add to 100.

Result (local verdict and score): not submitted as a method, so there is no checker verdict.

| Comparison | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| hybrid column set so the row adds to 100 | 4.99 |
| MYH2 set so the row adds to 100 | 6.06 |
| median of the other two donors aged 35 | 9.77 |

Around their own median, those three donors scatter by 5.22 points on average over the four columns. By column the scatter is 1.59 for MYH7, 1.44 for MYH2, 7.42 for MYH1, and 10.45 for the hybrid column.

Why it did not work, or what to try next: the three donors of one age do not agree. The disagreement is in MYH1 and the hybrid column, not in the slow-fiber share. Copying the other two is a worse four-column error than the open line because the open line's MYH1 rule uses the larger side of the whole training table, and one of the three aged-35 donors sits on the high side of that gap. Writing the leftover from 100 into the hybrid column or into MYH2 pushes a column whose same-age scatter is already several points, and both versions lose. MYH7 itself only scatters by about 1.6 points among donors of the same age, and the open line already sits inside that. A new function of age on seven donors would have to move MYH7 by more than that scatter before it could be separated from noise. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
