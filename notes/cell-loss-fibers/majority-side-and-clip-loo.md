# majority-side-and-clip-loo

Tried: two changes to the open least-absolute line of MYH7 against 1/age. MYH1 still comes from the larger side of its largest gap, and the other columns stay at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The first change fits that line only on the donors on the larger side of the MYH1 gap, the cluster near zero, and leaves the two high-MYH1 donors out of the slope. The second change does not extrapolate: an age outside the training ages is pulled back to the nearest training age before the line is evaluated.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute line on every remaining donor | 4.86 |
| same line, fit only on the larger MYH1 side | 4.85 |
| same line, age clipped to the training range | 4.91 |

Why it did not work, or what to try next: dropping the high-MYH1 donors changes the leave-one-out error by about one hundredth of a percentage point, which is smaller than the change from leaving out a single donor, so it was not filed as another copy of the open line. Clipping the age makes the error worse: the line is already flat enough at the older ages that holding it at the last training age does not help. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
