# weighted-and-knot-loo

Tried: other fits for MYH7, with MYH1 kept on the larger side of its largest gap and the other columns at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: the least-absolute line of MYH7 on 1/age with each donor weighted by age, by 1/age, or by one vote per distinct age; the same line with the prediction clipped to the lowest and highest MYH7 still in the fit; an arcsinh link; linear interpolation of the age-wise median of MYH7; a two-slope line with the kink at the median training age, fit by least squares and again by least absolute deviations; and an errors-in-variables line of MYH7 on age, with the age scatter set to half a year and again to one year. For the kink, the single reciprocal line and the two-slope line were also compared inside each left-out fold, and the winner was the one with the smaller error on the donors still in that fold.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| same line, donors weighted by age | 4.86 |
| same line, donors weighted by 1/age | 4.89 |
| prediction clipped to the training MYH7 range | 4.97 |
| arcsinh link | 4.97 |
| one vote per distinct age | 5.00 |
| two slopes, kink at the median age, least squares | 5.02 |
| age-wise median of MYH7, interpolated | 5.04 |
| MYH7 on age, half a year of age scatter | 5.61 |
| MYH7 on age, one year of age scatter | 5.62 |
| two slopes, kink at the median age, least absolute deviations | 7.15 |

Why it did not work, or what to try next: weighting by age does not change the pair of donors that defines the least-absolute line, so the error stays put. Weighting the young donors more, or giving the three donors aged 35 a single shared vote, moves the line the wrong way. Clipping and the arcsinh link round the same curve and add a few hundredths. The kink at the median age is the age where three donors already sit, and the inner comparison picks the single reciprocal line in every fold. Treating age as noisy, on the year scale rather than on 1/age, loses the bend that the reciprocal line is there to capture. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
