# age-scramble-loo

Tried: whether the open least-absolute line of MYH7 on 1/age is using the real ages, or would score about as well if the ages were scrambled. MYH1 stays on the larger side of its largest gap and the other columns stay at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. The scramble keeps the seven ages, three of which are 35, and reassigns them to the seven donors. There are 840 distinct assignments. Held-out donor percentages were not read.

Result (local verdict and score): not submitted as a method, so there is no checker verdict.

| Assignment | Error |
|---|---|
| real ages | 4.86 |
| the one scrambled assignment that scores lower | 4.79 |
| middle scrambled assignment | 6.37 |

One of the 840 assignments scores lower than the real ages. It swaps the donor aged 55 with one donor aged 35. Those two slow-fiber shares are 53.37 and 54.44. Every other scramble scores higher. The middle scramble scores 6.37.

By column, the real leave-one-out error is 7.01 for MYH1, 7.50 for the hybrid column, 3.05 for MYH2, and 1.88 for MYH7. The training median, with no age line and no gap rule, is 7.35, 7.50, 3.05, and 6.22 on those same columns. Age moves MYH7 from 6.22 to 1.88. The gap rule moves MYH1 from 7.35 to 7.01. The hybrid column and MYH2 do not change.

Why it did not work, or what to try next: the age pairing is already about as tight as these seven donors allow. The only scramble that beats it exchanges two donors whose slow-fiber shares differ by about one point. The four-column error that remains is MYH1 and the hybrid column, and those two do not follow age. A different curve for MYH7 would be competing with an error of 1.88 on that column, which is the same size as the scatter among the three donors who are already 35. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
