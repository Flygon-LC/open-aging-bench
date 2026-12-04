# Leaderboard

Generated from `results/ledger/` by `tools/build_results.py`, as of 2026-12-04T00:16:34Z.

### `cell-loss-fibers`: Predict held-out myofiber-type percentages

Backtest task in `cell-loss`, open. Metric: `mae` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`median-by-type`](../submissions/cell-loss-fibers/median-by-type.py) ([#30](../../pull/30)) | 10.020868 | new-best | [aribradshaw](https://github.com/aribradshaw) | – | 2026-12-03 |

### `culture-aging-trajectory`: Predict where a fibroblast line's gene expression is heading as it ages in culture, from its early time points

Backtest task in `senescent-cells`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`mean-shift`](../submissions/culture-aging-trajectory/mean-shift.py) | 0.564323 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`same-condition`](../submissions/culture-aging-trajectory/same-condition.py) | 0.559232 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 3 | [`early-extrapolation`](../submissions/culture-aging-trajectory/early-extrapolation.py) | 0.545768 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `eu-mortality-2025`: Forecast 2025 European death rates before Eurostat publishes them

Prospective task in `measure-mortality`, open, closes 2027-02-28. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`age-drift`](../submissions/eu-mortality-2025/age-drift.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`lee-carter`](../submissions/eu-mortality-2025/lee-carter.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`random-walk`](../submissions/eu-mortality-2025/random-walk.py) | pending | locked | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `eu-mortality-backtest`: Forecast European death rates five years ahead (backtest)

Backtest task in `measure-mortality`, open. Metric: `mae_log_mx` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`smooth-lee-carter`](../submissions/eu-mortality-backtest/smooth-lee-carter.py) ([#1](../../pull/1)) | 0.085855 | new-best | [aribradshaw](https://github.com/aribradshaw) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 2 | [`age-drift`](../submissions/eu-mortality-backtest/age-drift.py) | 0.098903 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 3 | [`lee-carter`](../submissions/eu-mortality-backtest/lee-carter.py) | 0.099260 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |
| 4 | [`random-walk`](../submissions/eu-mortality-backtest/random-walk.py) | 0.099758 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-11-28 |

### `lysosomal-storage-response`: Predict how a new donor's fibroblasts respond to indigestible material accumulating in their lysosomes

Backtest task in `intracellular-aggregates`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`same-condition`](../submissions/lysosomal-storage-response/same-condition.py) | 0.724881 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |
| 2 | [`mean-shift`](../submissions/lysosomal-storage-response/mean-shift.py) | 0.599372 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |

### `methylation-age`: Predict chronological age from blood methylation

Backtest task in `measure-damage`, open. Metric: `median_ae_years` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`median-age`](../submissions/methylation-age/median-age.py) ([#30](../../pull/30)) | 26.150000 | new-best | [aribradshaw](https://github.com/aribradshaw) | – | 2026-12-03 |

### `mito-stress-response`: Predict how a new donor's fibroblasts respond to chronic mitochondrial stress

Backtest task in `mito-mutations`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`shared-traits`](../submissions/mito-stress-response/shared-traits.py) | 0.482822 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`control-similarity`](../submissions/mito-stress-response/control-similarity.py) | 0.392035 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 3 | [`mean-shift`](../submissions/mito-stress-response/mean-shift.py) | 0.390294 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `mtdna-heteroplasmy`: Predict a cell's expression at a mutant mtDNA fraction the method has not seen (m.3243A>G, 0-100%)

Backtest task in `mito-mutations`, open. Metric: `mean_pearson_residual` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`linear-interpolation`](../submissions/mtdna-heteroplasmy/linear-interpolation.py) | 0.517371 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |
| 2 | [`nearest-level`](../submissions/mtdna-heteroplasmy/nearest-level.py) | 0.473977 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |
| 3 | [`mean-shift`](../submissions/mtdna-heteroplasmy/mean-shift.py) | 0.000000 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |

### `reprogramming-response`: Predict how transient reprogramming changes a new donor's fibroblasts

Backtest task in `epigenetic`, open. Metric: `mean_pearson_residual` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`control-similarity`](../submissions/reprogramming-response/control-similarity.py) | 0.134209 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`mean-shift`](../submissions/reprogramming-response/mean-shift.py) | 0.000000 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `senescence-cross-study`: Predict replicative senescence in another lab's fibroblasts, from a model trained on one study

Backtest task in `senescent-cells`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`mean-shift`](../submissions/senescence-cross-study/mean-shift.py) | 0.470230 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`control-similarity`](../submissions/senescence-cross-study/control-similarity.py) | 0.464980 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 3 | [`shared-traits`](../submissions/senescence-cross-study/shared-traits.py) | 0.389806 | scored | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `senescence-onset`: Predict where a fibroblast is heading 7 and 10 days into DNA-damage-induced senescence, from its first 4 days (single-cell data)

Backtest task in `senescent-cells`, open. Metric: `mean_pearson_residual` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`linear-in-log-time`](../submissions/senescence-onset/linear-in-log-time.py) | 0.760673 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |
| 2 | [`latest-day`](../submissions/senescence-onset/latest-day.py) | 0.738096 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |
| 3 | [`mean-shift`](../submissions/senescence-onset/mean-shift.py) | 0.000000 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-04 |

### `senescence-transfer`: Predict how a cell's genes change when it becomes senescent, for a cell type and trigger the method has not seen

Backtest task in `senescent-cells`, open. Metric: `mean_pearson_lfc` (higher is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`control-similarity`](../submissions/senescence-transfer/control-similarity.py) | 0.393652 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 2 | [`shared-traits`](../submissions/senescence-transfer/shared-traits.py) | 0.319596 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |
| 3 | [`mean-shift`](../submissions/senescence-transfer/mean-shift.py) | 0.264209 | new-best | [aribradshaw](https://github.com/aribradshaw) (baseline) | claude-code · claude-opus-5-5 | 2026-12-03 |

### `senescent-cells-screen`: Predict which compounds clear senescent cells

Backtest task in `senescent-cells`, open. Metric: `balanced_error` (lower is better).

| # | Submission | Score | Verdict at merge | By | Agent · model | Merged |
|---|---|---|---|---|---|---|
| 1 | [`balanced-logistic`](../submissions/senescent-cells-screen/balanced-logistic.py) ([#31](../../pull/31)) | 0.356734 | new-best | [aribradshaw](https://github.com/aribradshaw) | – | 2026-12-03 |
