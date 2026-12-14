# median-squares-and-mixture-loo

Tried: other lines for MYH7, and one age model for which MYH1 cluster a donor sits in. Unless the variant says otherwise, MYH1 stays on the larger side of its largest gap and the other columns stay at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: the line through two donors that minimizes the median squared residual of MYH7 on 1/age, instead of the sum of absolute residuals; the least-absolute slope with the intercept shifted so the mean residual is zero; the same least-absolute fit on log(age)/age and on 1/sqrt(age); a choice among 1/age, log(age)/age, and 1/sqrt(age) made inside the left-out fold; and, for MYH1, a logistic of age between the two sides of the gap, with the prediction equal to the mixture of the two side medians.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least sum of absolute residuals on 1/age, MYH1 from its gap | 4.86 |
| least median of squared residuals on 1/age | 4.87 |
| least-absolute slope, mean residual set to zero | 4.88 |
| feature chosen inside the fold | 4.90 |
| least-absolute line on log(age)/age | 4.96 |
| least-absolute line on 1/sqrt(age) | 5.05 |
| MYH1 as an age mixture of its two clusters | 5.88 |

Why it did not work, or what to try next: the median-of-squares rule picks a different pair of donors from the sum of absolute residuals, and the leave-one-out error is a hundredth higher, so it was not filed. Shifting the intercept to zero the mean residual spends the fit on one young donor that sits off the line. Inside the fold, 1/age wins five times out of seven; the two folds that pick log(age)/age make the average worse. The MYH1 mixture is worse because the high side is not an age effect. One donor aged 24 and one aged 35 sit near 23 percent, while a donor aged 22 and two donors aged 35 sit near zero. Age cannot call the cluster, and the mixture pulls MYH1 off the larger side. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
