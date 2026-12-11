# myh2-selection-loo

Tried: shapes around the open least-absolute line of MYH7 against 1/age, with MYH1 taken from the larger side of its largest gap and the other columns at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The shapes were: a quadratic in 1/age; a least-absolute line in log age; a least-absolute line for MYH7's share of that donor's row sum, scaled back by the median row sum; one point per distinct age, so the three donors aged 35 count once; pinball lines at 0.25 and 0.75; the same least-absolute line after clipping MYH7 to its 10th and 90th percentiles; a Huber line; the median of the least-absolute lines fit on every leave-one-donor subset; a least-absolute line on MYH2 as well as MYH7; and a rule that, inside each left-out fold, picks the median or the line for each column by a further leave-one-out, with the gap rule as a third choice for MYH1.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| the same, plus a least-absolute line on MYH2 | 4.78 |
| median or line chosen inside the left-out fold | 4.83 |
| median of the leave-one-donor lines | 4.86 |
| MYH7 as a share of the row sum | 4.94 |
| Huber line | 4.96 |
| one point per distinct age | 4.97 |
| pinball line at 0.75 | 5.05 |
| MYH7 clipped, then the least-absolute line | 5.16 |
| quadratic in 1/age | 5.17 |
| pinball line at 0.25 | 5.19 |
| least-absolute line in log age | 5.47 |

Why it did not work, or what to try next: on all seven donors at once, MYH2's own leave-one-out error is 2.73 for a line in 1/age and 3.05 for its median, so the line looks better. After any one donor is removed, the same comparison on the remaining six prefers the median, in every fold. The drop from 4.86 to 4.78 is that full-sample preference, and it does not survive the inner choice, so the two-column line was not filed. The inner rule does sometimes replace the MYH1 gap with the median, and that is the 4.83 row. It moves the error by about three hundredths of a percentage point, less than leaving out a single donor, so it was not filed either. The other shapes are worse than the open line. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
