# repeated-median-loo

Tried: two other robust slopes for MYH7 against 1/age, with MYH1 still taken from the larger side of its largest gap and the other columns at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

Theil–Sen takes the median of the slopes between every pair of training donors, then the median residual as the intercept. Siegel's repeated median first takes, for each donor, the median slope from that donor to the others, and then the median of those donor medians.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute line through two donors | 4.86 |
| Theil–Sen median of pairwise slopes | 4.90 |
| Siegel repeated median | 4.85 |

Why it did not work, or what to try next: all three are a straight line in 1/age. Theil–Sen is a little worse. The repeated median is about one hundredth of a percentage point lower, which is smaller than the change from leaving out a single donor, so it was not filed as another copy of the open least-absolute line. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
