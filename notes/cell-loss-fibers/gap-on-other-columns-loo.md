# gap-on-other-columns-loo

Tried: the same gap rule already used for MYH1, applied to the hybrid column and to MYH2, on top of the least-absolute-deviations line of MYH7 against 1/age. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

On all seven training donors the ordinary median and the median of the larger side of the largest gap are:

| Column | Median | Larger side of the largest gap |
|---|---|---|
| MYH1 | 0.94 | 0.53 |
| hybrid | 35.92 | 36.22 |
| MYH2 | 8.10 | 8.86 |

The MYH1 gap is the one that matters: two donors sit near 23 and the other five sit near zero. The hybrid gap and the MYH2 gap are each a single low donor against the other six, so the larger side is almost the ordinary median.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 line, MYH1 from its gap, other columns at the median | 4.86 |
| same, and the hybrid column from its gap | 4.88 |
| same, and MYH2 from its gap | 4.91 |
| same, and both the hybrid column and MYH2 from their gaps | 4.92 |

Why it did not work, or what to try next: the gap rule helps MYH1 because that column really is two groups. On the hybrid column and on MYH2 it only steps past one low donor, and leaving that donor out of the median was already the right constant for absolute error. Adding those steps raises the leave-one-out error, so they were not filed on top of the open method. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
