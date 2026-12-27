# leave-one-age-loo

Tried: the open least-absolute line of MYH7 on 1/age, with MYH1 on the larger side of its largest gap and the other columns at their training medians, refit with every donor of one age removed at once. A donor left out one at a time still leaves the other donors of that age in the fit. Three of the seven training donors are 35, so those two checks differ only at that age. The error is the mean absolute error in percentage points over the four fiber columns, averaged over the donors of the removed age. Held-out donor percentages were not read.

Result (local verdict and score): not submitted as a method, so there is no checker verdict.

| Age removed | Donors | Line | Median of the other ages |
|---|---|---|---|
| 22 | 1 | 4.94 | 8.34 |
| 24 | 1 | 8.08 | 10.77 |
| 35 | 3 | 6.44 | 6.59 |
| 55 | 1 | 1.75 | 1.46 |
| 58 | 1 | 1.66 | 3.61 |
| all seven donors | 7 | 5.11 | 6.28 |

Leaving one donor out, rather than a whole age, the same line scores 4.86.

The slope of MYH7 on 1/age stays negative in every fold, so the slow-fiber share still rises with age after any one age is removed. It is about -680 when an endpoint is removed. Removing all three donors aged 35 flattens it to about -540. On MYH7 alone, the line's absolute error is 0.98 against 13.53 at age 22, and 0.66 against 7.44 at age 58. At age 35 it is 3.94 against 5.09. At age 55 the median is a little closer, 3.06 against 3.75.

Why it did not work, or what to try next: the line's advantage is at the ends, and it is mostly the slow-fiber column. Once the other two donors aged 35 are not allowed to help, the four-column error at that age is 6.44 for the line and 6.59 for the median. Those three donors do not agree with each other, which the same-age check already measured, so a fit that has never seen age 35 cannot separate them. The slope does not change sign. There is no second shape to file: the check that removes a whole age still prefers this line on the seven donors taken together, and the place it looks weakest is the age that is present three times, not a bend the line missed. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
