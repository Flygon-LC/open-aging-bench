# offset-trim-and-composition-loo

Tried: changes to the open least-absolute line of MYH7 against 1/age. MYH1 stays on the larger side of its largest gap, and the other columns stay at their training medians, except in the composition fits, which rebuild the whole row. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: the same line with age shifted by a constant, the constant chosen inside the left-out fold from 0, 5, 10, 20, and 40 years; an ordinary-least-squares line in 1/age after the two largest residuals are dropped and the line is fit again; a median of the pairwise slopes of MYH7 on 1/age, using only pairs whose ages differ by at least 10 years, and again by at least 15; a least-absolute line in 1/log(age); an ordinary-least-squares line for the square root of MYH7, squared back to a percentage; and a log-ratio regression of the four shares on 1/age, both for all three coordinates and for the coordinate that contrasts MYH7 with the other three.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| age shifted by 5 years, shift fixed in advance | 4.84 |
| age shift chosen inside the left-out fold | 4.88 |
| two largest residuals dropped, line refit | 4.88 |
| square root of MYH7, then squared | 4.97 |
| pairwise slopes, ages at least 10 years apart | 4.97 |
| least-absolute line in 1/log(age) | 5.00 |
| age shifted by 10 years | 5.00 |
| age shifted by 20 years | 5.24 |
| pairwise slopes, ages at least 15 years apart | 5.34 |
| age shifted by 40 years | 5.52 |
| only the MYH7 log-ratio coordinate moves with age | 11.52 |
| all three log-ratio coordinates move with age | 14.88 |

Why it did not work, or what to try next: a five-year shift is about two hundredths of a percentage point better when it is fixed in advance, and the fold chooses 0 years in five of the seven left-out fits. The two fits that choose 5 years do not pay for the choice, so the shifted line was not filed. Dropping the two worst residuals and refitting lands on the same side of the open line. Keeping only long age pairs throws away the young donors that pin the steep part of 1/age. The log-ratio fits are much worse: they force the four shares to add to 100, and they spread MYH1's two clusters, which are not an age effect, into the slow-fiber share. One training row already adds to 97.34, so the forced total is a change in the data rather than a correction. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
