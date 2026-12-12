# isotonic-kernel-and-anchor-loo

Tried: other ways to set MYH7 from age, with MYH1 kept on the larger side of its largest gap and the other columns at their training medians. Each fit was redone with one of the seven training donors left out. The error is the mean absolute error in percentage points over the four fiber columns. Held-out donor percentages were not read.

The variants were: an increasing step in age (pool adjacent violators); a Gaussian kernel average of MYH7 on the 1/age scale, at a few bandwidths and with the bandwidth chosen inside the left-out fold; the median MYH7 of the same age group; the open least-absolute line with whatever is missing from 100 added onto MYH7; the median slope of the lines that pass through the youngest donor; and the median MYH7 of the donors at least as old as the one being predicted.

Result (local verdict and score): not submitted as a method, so there is no checker verdict. Leave-one-out error on the training donors:

| Fit | Error |
|---|---|
| least-absolute MYH7 on 1/age, MYH1 from its gap | 4.86 |
| median slope of the lines through the youngest donor | 4.89 |
| increasing step in age | 4.99 |
| kernel on 1/age, narrowest bandwidth | 5.01 |
| kernel bandwidth chosen inside the fold | 5.43 |
| median of the donors at least as old | 6.01 |
| leftover from 100 added onto MYH7 | 6.01 |
| young median or aged median of MYH7 | 6.22 |

Wider kernels were worse than the narrow one, from 5.30 up to 6.01.

Why it did not work, or what to try next: forcing every slope through the youngest donor drops the pairs among the older donors, and the error rises by a few hundredths, so it was not filed. The increasing step flattens a donor aged 35 whose slow-fiber share sits above a donor aged 55, and it loses the bend of 1/age. A kernel is a local average of the same six donors; the fold usually picks the narrowest bandwidth, and that average still loses to the two-point absolute line. Adding the gap from 100 onto MYH7 spends the slow-fiber column on noise in the other shares. One training row adds to 97.34, so 100 is not the constant these rows share. The age-group step has only two aged donors to stand on. This is a composition readout from a published table, not a measurement of any person and not medical advice.

References: human skeletal muscle aging atlas, Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3. Merged baseline `median-by-type`. Open method `myh7-lad-myh1-gap`.
